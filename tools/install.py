"""Load the reference solution into a Fuuz application through its GraphQL API.

Reads the application's API URL and an API key from the environment, never from a file in this repo:

  export FUUZ_API_URL=https://api.<environment>.fuuz.app
  export FUUZ_API_TOKEN=<API key of a user with a developer or administrator role>
  python tools/install.py                    # setup records, course models, flows and screens
  python tools/install.py --control-panel    # only the restyled control panel copy (learner setup)
  python tools/install.py --core-extension   # also the andon and scrap Pareto add-on (needs MES Core)
  python tools/install.py --only core-extension
  python tools/install.py --only ignition    # optional: Line 1 through Ignition (solution/ignition)
  python tools/install.py --seed             # also the starter plant model and master data
  python tools/install.py --plant-only       # learner setup: MES Core plant data and the control panel copy
  python tools/install.py --plant-only       # learner setup: only the MES Core plant data, nothing else
  python tools/install.py --seed-only        # learners, Lab 1: load the seed records onto the models you built
  python tools/install.py --seed-only --traceability  # learners, Lab 12c: also the traced order
  python tools/install.py --gateway          # also bind the Edge flows to sims-gateway's subscriptions

Loads in dependency order (setup records, topic, models, flows, screens), creates each artifact's
header and version with the ids in the files, and deploys the version. Run it again after a change:
headers are upserted, and a version that already exists is deployed again rather than duplicated.
"""
import argparse, copy, glob, hashlib, json, os, re, sys, urllib.error, urllib.request, uuid

import line1_mes_screens, line1_screens

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE_FLOW = "solution/flows/document/mesDevCourseDocLiveScreens.json"
# Keeps an order's produced quantity right when it is loaded more than once, and completes finished work orders.
TOTALS_FLOW = "solution/flows/document/mesDevCourseDocOrderTotals.json"
# What LIVE_FLOW publishes. The control panel and Production Home need them, so they ship with those screens.
LIVE_TOPICS = [{"id": "mes.productionCount.dataChange", "name": "mes.productionCount.dataChange",
                "description": "A loaded order's good, scrap or order quantity changed (Document 02). Screens reload their counts."},
               {"id": "mes.andon.dataChange", "name": "mes.andon.dataChange",
                "description": "An andon request or andon call was raised, changed or cleared (Document 02). Screens reload their open calls."},
               {"id": "mes.shift.dataChange", "name": "mes.shift.dataChange",
                "description": "A workunit's shift ended, or MES Core stamped the shift under way on a record (Document 02). Control panels update their shift label."},
               {"id": "mes.lineSetupTag", "name": "mes.lineSetupTag",
                "description": "A tag wired on the Line Setup page changed (Edge 05 and Document 02). The page listens for its live view."}]
TOPICS = [{"id": "mes.standardSignal", "name": "mes.standardSignal",
           "description": "Golden standard machine signals, published by Edge 01, 02 and 03 and handled by System 02."}] + LIVE_TOPICS
PARTS = {
    "course": ["solution/data-models", "solution/flows/*", "solution/screens"],
    "core-extension": ["solution/core-extension/data-models", "solution/core-extension/flows",
                       "solution/core-extension/screens"],
    "traceability": ["solution/traceability/data-models"],
    "test-data": ["solution/test-data/flows"],
    "course-data": ["solution/course-data/flows", "solution/course-data/screens"],
    "reports": ["solution/reports/screens"],
    "ignition": ["solution/ignition/flows", "solution/ignition/screens"],
}
SCREEN_MODULES = {"solution/screens": "mesDevCourse", "solution/core-extension/screens": "mesDevCourseAndon",
                  "solution/course-data/screens": "mesCourseData", "solution/reports/screens": "mesCourseReports",
                  "solution/ignition/screens": "ignitionTrainingMes"}
WIDGETS = {"AndonCallButton"}
# Screens that stand in for another one: the screen it substitutes, and its own name (names are unique; the tab title is
# the original's). Fuuz takes the link only when the screen is created.
SUBSTITUTES = {"MesCourseControlPanelAndon": ("mesCourseControlPanel", "Machine Control Panel - Andon")}


class Api:
    def __init__(self, url, token):
        self.url, self.token = url.rstrip("/"), token

    def gql(self, query, variables=None):
        req = urllib.request.Request(f"{self.url}/application",
                                     data=json.dumps({"query": query, "variables": variables or {}}).encode(),
                                     headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"})
        try:
            body = json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            body = {"errors": [{"message": f"HTTP {e.code}: {e.read().decode()[:500]}"}]}
        return body.get("data"), [e.get("message", str(e)) for e in body.get("errors") or []]

    def input_fields(self, type_name):
        """Fields an input type accepts: some create fields can't be updated."""
        if not hasattr(self, "_fields"):
            self._fields = {}
        if type_name not in self._fields:
            data, _ = self.gql("query ($n: String!) { __type(name: $n) { inputFields { name } } }", {"n": type_name})
            self._fields[type_name] = {f["name"] for f in ((data or {}).get("__type") or {}).get("inputFields") or []}
        return self._fields[type_name]

    def upsert(self, model, record, label):
        allowed = self.input_fields(f"{model}UpdateInput")
        update = {k: v for k, v in record.items() if k in allowed and k != "id"}
        return self.mutate(f"upsert{model}", [{"where": {"id": record["id"]}, "create": record, "update": update}], label)

    def mutate(self, name, payload, label):
        verbs = {"upsert": "Upsert", "create": "Create", "deploy": "Deploy", "delete": "Delete"}
        verb = next(v for v in verbs if name.startswith(v))
        model = name[len(verb):]
        ptype = f"Deploy{model}PayloadInput" if verb == "deploy" else f"{model}{verbs[verb]}PayloadInput"
        data, errors = self.gql(f"mutation ($p: [{ptype}!]!) {{ {name}(payload: $p) {{ id }} }}", {"p": payload})
        status = "ok" if not errors else "; ".join(errors)
        print(f"  {label}: {status}")
        return not errors, errors


def exists_error(errors):
    return any(w in " ".join(errors).lower() for w in ("already exists", "already has a draft", "unique", "duplicate"))


def load(path):
    with open(path) as fh:
        return json.load(fh)


def files(part, kind):
    out = []
    for pattern in PARTS[part]:
        if kind in pattern:
            for d in sorted(glob.glob(os.path.join(ROOT, pattern))):  # same order on every computer
                out += sorted(glob.glob(os.path.join(d, "*.json")))
    return out


def install_setup(api):
    print("Setup records")
    for model in ("ModuleGroup", "Module", "Sequence", "NotificationChannel"):
        rows = load(os.path.join(ROOT, "solution/setup", f"{model}.json"))["payload"]
        for r in rows:
            api.upsert(model, {k: v for k, v in r.items() if k != "_customFields"}, f"{model} {r['id']}")
    for t in TOPICS:
        api.upsert("Topic", t, f"Topic {t['id']}")


CONTENT = {"DataFlow": ("dataFlowId", ["flow", "diagram"]), "Screen": ("screenId", ["design"])}


def version_then_deploy(api, kind, version, deploy_field, label):
    """Create the version and deploy it. A version id that already exists with other content (the files
    changed since the last install) gets a new version, numbered after the newest one, so a rerun picks
    up every change and never edits a deployed version."""
    parent, fields = CONTENT[kind]
    model = kind[0].lower() + kind[1:] + "Version"
    data, _ = api.gql(f"query ($p: String!) {{ {model}(where: {{ {parent}: {{ _eq: $p }} }}, first: 500) "
                      f"{{ edges {{ node {{ id number {' '.join(fields)} }} }} }} }}", {"p": version[parent]})
    existing = [e["node"] for e in ((data or {}).get(model) or {}).get("edges", [])]
    same = [v for v in existing if all(v.get(f) == version.get(f) for f in fields)]
    if same:
        version = dict(version, id=same[0]["id"], number=same[0]["number"])
        print(f"  {label} version {version['number']}: unchanged")
    else:
        # Bump when the id or the number is taken (a package install names its versions its own way).
        if any(v["id"] == version["id"] or v["number"] == version["number"] for v in existing):
            digest = hashlib.sha1(json.dumps([version.get(f) for f in fields], sort_keys=True).encode()).hexdigest()[:8]
            nums = [tuple(int(x) for x in v["number"].split(".")) for v in existing if v["number"].replace(".", "").isdigit()]
            top = max(nums) if nums else (1,)
            number = ".".join(str(x) for x in top[:-1] + (top[-1] + 1,))
            version = dict(version, id=f"{version['id']}-{digest}", number=number)
        ok, errors = api.mutate(f"create{kind}Version", [{"create": version}], f"{label} version {version['number']}")
        if not ok and not exists_error(errors):
            return False
    # Already the deployed version: deploying again would stop and restart it (an Edge flow restarts on its
    # gateway, which then can lose its device subscriptions), so leave it running.
    q = kind[0].lower() + kind[1:]
    cur, _ = api.gql(f"query ($p: String!) {{ {q}(where: {{ id: {{ _eq: $p }} }}) "
                     f"{{ edges {{ node {{ currentDeployment {{ {deploy_field} }} }} }} }} }}", {"p": version[parent]})
    node = next(iter(((cur or {}).get(q) or {}).get("edges", [])), {}).get("node") or {}
    if (node.get("currentDeployment") or {}).get(deploy_field) == version["id"]:
        print(f"  {label}: already deployed")
        return True
    payload = {deploy_field: version["id"]}
    if kind == "DataFlow":
        payload["forceStopPreviousVersions"] = True
    return api.mutate(f"deploy{kind}Version", [payload], f"{label} deploy")[0]


def install_models(api, part):
    """Models that relate to each other deploy together, so create every version first, then deploy them in one call."""
    paths = files(part, "data-models")
    if not paths:
        return
    print(f"Data models ({part})")
    ids = []
    for path in paths:
        doc = load(path)
        header, version = doc["header"], doc["version"]
        api.upsert("DataModel", header, header["name"])
        ok, errors = api.mutate("createDataModelVersion", [{"create": version}], f"{header['name']} version {version['number']}")
        if ok or exists_error(errors):
            ids.append(version["id"])
    data, _ = api.gql("query ($ids: [String!]!) { dataModelVersion(where: { id: { _in: $ids } }, first: 500) "
                      "{ edges { node { id deployed } } } }", {"ids": ids})
    deployed = {e["node"]["id"] for e in ((data or {}).get("dataModelVersion") or {}).get("edges", []) if e["node"]["deployed"]}
    todo = [i for i in ids if i not in deployed]
    if todo:
        api.mutate("deployDataModelVersion", [{"dataModelVersionId": i} for i in todo], f"deploy {len(todo)} models")
    else:
        print("  all models already deployed")


# The simulators' shared gateway. It always pairs under this id, and every simulator package binds its
# device to it (DeviceGatewayDevice id sims-gateway.<device>), so the course binds its Edge flows to the same id.
SIMS_GATEWAY = "sims-gateway"

# Which gateway subscriptions feed each Edge flow. An Edge flow's Device Subscription node listens on one
# subscription's exact topic, so each matching subscription gets its own node, all wired to the same next node.
EDGE_FEEDS = {
    "mesDevCourseEdgeStandardNormalizer":  # M1 and M2: subscriptions named with the standard path
        lambda s: s["id"].startswith(("demo.plant1.line1.m1.", "demo.plant1.line1.m2.")),
    "mesDevCourseEdgeBrownfieldMapper":    # M3: every tag on the ControlLogix simulator
        lambda s: s["deviceGatewayDevice"]["device"]["id"] == "simsLogixL83e",
    "mesDevCourseEdgeCheckweigherMapper":  # M4: the checkweigher's tags on the food plant, named cw01.<tag>
        lambda s: s["id"].startswith("cw01."),
    "mesDevCourseEdgeLineSetupRouter":     # Line Setup: the ready tag pool, wired to machines on the Line Setup page
        lambda s: s["id"].startswith("ls-"),
}

# The Line Setup tag pool: subscriptions the gateway already has, so a supervisor can wire a new line's tags
# without waiting for the gateway to pick up a new subscription. Line 2 is Kojo's Siemens S7-1516
# packaging line, read through the CPU's OPC UA server (device simsS7Opcua from the Plant Sim Siemens S7 package).
LINE_SETUP_POOL = {"simsS7Opcua": [f'ns=3;s="Line"."{t}"' for t in
                                   ("State", "LastStopReason", "GoodCount", "RejectCount", "Running", "Speed")]}


def pool_id(device, address):
    """Subscription id for a pool tag; System 03 computes the same id."""
    return "ls-" + re.sub(r"-+", "-", re.sub(r"[^a-z0-9]", "-", f"{device}-{address}".lower())).strip("-")


def install_line_setup_pool(api, gateway):
    """Create the pool subscriptions that are missing. Use create, not upsert: only create fills in
    fullyQualifiedTopicName, and an Edge flow node bound to a subscription without one crashes the gateway."""
    have = {s["id"]: s for s in gateway_subscriptions(api, gateway)}
    for device, addresses in LINE_SETUP_POOL.items():
        for address in addresses:
            opcua = address.startswith("ns=")
            sid = pool_id(device, address)
            if sid in have and have[sid].get("fullyQualifiedTopicName"):
                continue
            if sid in have:  # made by an older install with upsert: no topic name, so make it again
                api.mutate("deleteDeviceSubscription", [{"where": {"id": sid}}], f"Line Setup pool {sid} (old)")
            api.mutate("createDeviceSubscription", [{"create": {
                "id": sid, "name": sid, "description": "Line Setup tag pool",
                "deviceGatewayDeviceId": f"{gateway}.{device}",  # the id the simulator packages give this link
                "deviceSubscriptionTypeId": "nodeValues" if opcua else "tagValues", "updateFrequencySeconds": 1,
                "configuration": {"nodes": [address], "storeAndForward": False, "continuousValues": True} if opcua
                else {"tags": [address]}}}], f"Line Setup pool {sid}")


def gateway_subscriptions(api, gateway):
    data, _ = api.gql("query ($g: String!) { deviceSubscription(where: { deviceGatewayDevice: { deviceGatewayId: { _eq: $g } } }, "
                      "first: 500) { edges { node { id name fullyQualifiedTopicName configuration "
                      "deviceSubscriptionType { id } deviceGatewayDevice { device { id name "
                      "deviceDriver { id name deviceDriverType { id name } } } deviceGateway { id name } } } } } }",
                      {"g": gateway})
    return [e["node"] for e in ((data or {}).get("deviceSubscription") or {}).get("edges", [])]


def selection(s):
    """The Device Subscription node's data for one subscription, in the shape the designer stores.
    fullyQualifiedTopicName is what an Edge gateway listens on."""
    gd = s["deviceGatewayDevice"]
    dev, gw, drv = gd["device"], gd["deviceGateway"], gd["device"]["deviceDriver"]
    pick = lambda r: {"id": r["id"], "name": r.get("name") or r["id"], "label": r.get("name") or r["id"]}
    return {"deviceDriverType": pick(drv["deviceDriverType"]), "driver": pick(drv), "device": pick(dev),
            "deviceGateway": pick(gw),
            "deviceSubscriptionType": {"id": s["deviceSubscriptionType"]["id"], "label": s["deviceSubscriptionType"]["id"]},
            "deviceSubscription": dict(pick(s), fullyQualifiedTopicName=s["fullyQualifiedTopicName"])}


def bind_edge(version, subs):
    """Point the flow's Device Subscription node at the first subscription and add a copy of it, wired to
    the same next node, for each other one. Updates the flow, the editor layout and the designer diagram."""
    flow, dgm = copy.deepcopy(version["flow"]), copy.deepcopy(version["diagram"])
    src = next(n for n in flow["nodes"] if n["type"] == "deviceSubscription")
    links = next(l for l in dgm["layers"] if l["type"] == "diagram-links")["models"]
    dnodes = next(l for l in dgm["layers"] if l["type"] == "diagram-nodes")["models"]
    base = dnodes[src["id"]]
    nexts = src["data"]["nextNodes"]
    for i, s in enumerate(subs):
        data = dict(selection(s), nextNodes=nexts)
        if i == 0:
            src["data"], base["data"] = data, data
            continue
        nid = str(uuid.uuid5(uuid.UUID(src["id"]), s["id"]))
        node = dict(copy.deepcopy(src), id=nid, name=f"{s['name']} Events", note="", data=data)
        flow["nodes"].append(node)
        x, y = base["x"], base["y"] - 140 * i
        flow["editor"]["layout"][nid] = {"x": x, "y": y}
        dn = dict(copy.deepcopy(base), id=nid, name=node["name"], x=x, y=y, data=data)
        dn.pop("note", None)
        for p in dn["ports"]:
            p["id"], p["name"], p["parentNode"], p["links"] = str(uuid.uuid5(uuid.UUID(nid), p["id"])), \
                str(uuid.uuid5(uuid.UUID(nid), p["name"])), nid, []
            p["y"] += y - base["y"]
            for t in nexts:
                tport = next(q for q in dnodes[t]["ports"] if q.get("in"))
                lid = str(uuid.uuid5(uuid.UUID(nid), t))
                links[lid] = {"id": lid, "type": "default", "selected": False, "source": nid, "sourcePort": p["id"],
                              "target": t, "targetPort": tport["id"], "labels": [], "width": 3, "curvyness": 50,
                              "points": [{"id": str(uuid.uuid5(uuid.UUID(lid), "a")), "type": "point", "x": p["x"], "y": p["y"]},
                                         {"id": str(uuid.uuid5(uuid.UUID(lid), "b")), "type": "point", "x": tport["x"], "y": tport["y"]}]}
                p["links"].append(lid)
                tport["links"].append(lid)
        dnodes[nid] = dn
    return dict(version, flow=flow, diagram=dgm)


def assign_to_gateway(api, flow_id, gateway):
    """An Edge flow runs on a gateway only once it is assigned to it."""
    data, _ = api.gql("query ($g: String!, $f: String!) { deviceGatewayDataFlow(where: { deviceGatewayId: { _eq: $g }, "
                      "dataFlowId: { _eq: $f } }) { edges { node { id } } } }", {"g": gateway, "f": flow_id})
    if ((data or {}).get("deviceGatewayDataFlow") or {}).get("edges"):
        return
    api.mutate("createDeviceGatewayDataFlow", [{"create": {"id": f"{gateway}-{flow_id}", "deviceGatewayId": gateway,
                                                          "dataFlowId": flow_id}}], f"{flow_id} assigned to {gateway}")


def flow_deployed(api, flow_id):
    data, _ = api.gql("query ($p: String!) { dataFlow(where: { id: { _eq: $p } }) "
                      "{ edges { node { currentDeploymentId } } } }", {"p": flow_id})
    edges = ((data or {}).get("dataFlow") or {}).get("edges") or []
    return bool(edges and edges[0]["node"].get("currentDeploymentId"))


def install_flows(api, part, gateway=None):
    paths = files(part, "flows")
    if paths:
        print(f"Data flows ({part})")
    subs = gateway_subscriptions(api, gateway) if gateway else []
    for path in paths:
        doc = load(path)
        header = doc["header"]
        mine = []
        if not gateway and header["id"] in EDGE_FEEDS and flow_deployed(api, header["id"]):
            # Its deployed version is bound to a gateway's subscriptions; an unbound copy would replace it.
            print(f"  {header['name']}: kept as deployed (pass --gateway to bind and redeploy it)")
            continue
        if gateway and header["id"] in EDGE_FEEDS:
            # A node bound to a subscription without a topic name crashes the gateway, so leave those out.
            mine = sorted((s for s in subs if s.get("fullyQualifiedTopicName") and EDGE_FEEDS[header["id"]](s)),
                          key=lambda s: s["id"])
            print(f"  {header['name']}: {len(mine)} subscriptions on {gateway}")
            if mine:
                doc["version"] = bind_edge(doc["version"], mine)
        api.upsert("DataFlow", header, header["name"])
        if mine:
            assign_to_gateway(api, header["id"], gateway)  # after the upsert: a new flow must exist first
        version_then_deploy(api, "DataFlow", doc["version"], "dataFlowVersionId", header["name"])


def install_screens(api, part):
    paths = files(part, "screens")
    if paths:
        print(f"Screens ({part})")
    for path in paths:
        doc = load(path)
        comp = doc["components"][0]
        if comp["name"] == PANEL:
            continue  # install_control_panel installs it
        if comp["name"] in SUBSTITUTES:
            install_substitute(api, path)
            continue
        sid = comp["name"][0].lower() + comp["name"][1:]
        folder = os.path.relpath(os.path.dirname(path), ROOT)
        header = {"id": sid, "name": comp["tabTitle"], "active": True, "moduleId": SCREEN_MODULES[folder],
                  "isWidget": comp["name"] in WIDGETS}
        api.upsert("Screen", header, comp["name"])
        version = {"id": f"{sid}-1", "number": "1", "screenId": sid, "design": doc}
        version_then_deploy(api, "Screen", version, "screenVersionId", comp["name"])


def install_substitute(api, path):
    """A screen that substitutes another, once the original is deployed. Saving the original's header points its links
    back at the original, and saving the substitute's header points them at the substitute, so this runs after it."""
    doc = load(path)
    comp = doc["components"][0]
    original, name = SUBSTITUTES[comp["name"]]
    if not deployed(api, "Screen", original):
        print(f"  {comp['name']}: waits for {original}")
        return
    sid = comp["name"][0].lower() + comp["name"][1:]
    header = {"id": sid, "name": name, "active": True, "isWidget": False, "substitutesScreenId": original,
              "moduleId": SCREEN_MODULES[os.path.relpath(os.path.dirname(path), ROOT).replace(os.sep, "/")]}
    api.upsert("Screen", header, comp["name"])
    version_then_deploy(api, "Screen", {"id": f"{sid}-1", "number": "1", "screenId": sid, "design": doc},
                        "screenVersionId", comp["name"])


# Menu routes for the course screens: /<module group>/<module>/<screen>, or a path with a parameter (:id).
ROUTES = {
    "course": [
        ("mesDevCourseWorkOrdersRoute", "Work Orders", "/mesDevCourse/workOrders", "workOrderList", "mesDevCourse", True),
        ("mesDevCourseWorkOrderRoute", "Work Order", "/mesDevCourse/workOrders/:id", "workOrderDetail", "mesDevCourse", False),
        ("mesDevCourseLineBoardRoute", "Line Board", "/mesDevCourse/line/:line", "lineBoard", "mesDevCourse", False),
        ("mesDevCourseOeeRoute", "OEE", "/mesDevCourse/oee", "oeeDashboard", "mesDevCourse", True),
        ("mesDevCourseProductionHomeRoute", "Production Home", "/mesDevCourse/productionHome", "productionHome",
         "mesDevCourse", True),
        ("mesDevCourseWorkUnitsRoute", "Work Units", "/mesDevCourse/workUnits", "workUnits", "mesDevCourse", True),
        ("mesDevCourseWorkUnitRoute", "Work Unit", "/mesDevCourse/workUnits/:id", "workUnits", "mesDevCourse", False),
        ("mesDevCourseLineSetupRoute", "Line Setup", "/mesDevCourse/lineSetup", "lineSetup", "mesDevCourse", True),
        ("mesDevCourseLineSetupLineRoute", "Line Setup", "/mesDevCourse/lineSetup/:id", "lineSetup", "mesDevCourse", False),
    ],
    "core-extension": [
        ("mesDevCourseAndonBoardRoute", "Andon", "/mesDevCourseAndon/andonBoard", "andonBoard", "mesDevCourseAndon", True),
        ("mesDevCourseScrapParetoRoute", "Scrap Pareto", "/mesDevCourseAndon/scrapPareto", "scrapPareto",
         "mesDevCourseAndon", True),
    ],
    "course-data": [
        ("mesCourseDataRoute", "Course Data", "/mesCourseData/courseData", "courseData", "mesCourseData", True),
    ],
    # High-volume history and reporting screens on MES Core's data. MES Core's own Production History, Work Unit
    # Device Map and Scrap & Defect mapping routes open the course screens too, off the menu (REPLACES below).
    # Line 1's screens for the Ignition add-on.
    "ignition": [(rid, title, path, screen, "ignitionTrainingMes", menu)
                 for rid, title, path, screen, menu in line1_screens.ROUTES + line1_mes_screens.ROUTES],
    "reports": [
        ("mesCourseReportsProductionHistoryRoute", "Production History", "/mesCourseReports/productionHistory",
         "productionHistoryReport", "mesCourseReports", True),
        ("mesCourseReportsWorkUnitHistoryRoute", "Work Unit History", "/mesCourseReports/workUnitHistory",
         "workUnitHistory", "mesCourseReports", True),
        ("mesCourseReportsDowntimeRoute", "Downtime", "/mesCourseReports/downtime", "downtimeReport",
         "mesCourseReports", True),
        ("mesCourseReportsProductionRunsRoute", "Production Runs", "/mesCourseReports/productionRuns",
         "productionRunReport", "mesCourseReports", True),
        ("mesCourseReportsDeviceMapRoute", "Equipment Devices", "/mesCourseReports/equipmentDevices",
         "equipmentDeviceMap", "mesCourseReports", True),
        ("mesCourseReportsScrapDefectRoute", "Scrap and Defect Codes", "/mesCourseReports/scrapDefectCodes",
         "scrapDefectCodes", "mesCourseReports", True),
        ("mesCourseReportsScrapDefectEquipRoute", "Scrap and Defect Codes", "/mesCourseReports/scrapDefectCodes/:id",
         "scrapDefectCodes", "mesCourseReports", False),
        ("mesCourseReportsProductionHomeRoute", "Production Home", "/mesCourseReports/productionHome",
         "mesCourseProductionHome", "mesCourseReports", False),
    ],
}

# MES Core screens the course replaces: Core's route (every link to it) opens the course screen, and leaves the menu
# so only the Reports entry shows.
REPLACES = {"productionHistory": "productionHistoryReport", "workunitDeviceMap": "equipmentDeviceMap",
            "scrapDefectWorkunitsMapping": "scrapDefectCodes", "productionHomepage": "mesCourseProductionHome"}


def install_routes(api, part):
    for rid, title, path, screen, module, menu in ROUTES.get(part, []):
        api.upsert("Route", {"id": rid, "title": title, "path": path, "screenId": screen, "moduleId": module,
                             "isMenuAccessible": menu}, f"Route {path}")


COURSE_MODELS = {"EdgeMachine", "EdgeTagMap", "OeeShiftResult"}


def install_seed(api, core_only=False, name="seed-data.json"):
    """The line's plant model and master data on MES Core, from starter/seed-data.json (keys in load order),
    upserted by id so a second run changes nothing. core_only skips the rows of the course's own models,
    for learners who build those models themselves in Lab 1."""
    seed = load(os.path.join(ROOT, "starter", name))
    print(f"Seed data {name}" + (" (MES Core records only)" if core_only else ""))
    for model, rows in seed.items():
        if core_only and model in COURSE_MODELS:
            continue
        for row in rows:
            api.upsert(model, row, f"{model} {row['id']}")


PANEL = "MesCourseControlPanel"
PANEL_ROUTE = {"id": "mesDevCourseControlPanelRoute", "title": "Control Panel", "path": "/mesDevCourse/controlPanel/:id",
               "screenId": "mesCourseControlPanel", "moduleId": "mesDevCourse", "isMenuAccessible": False}


def deployed(api, kind, rid):
    q = kind[0].lower() + kind[1:]
    got, _ = api.gql(f"query ($id: String) {{ {q}(where: {{ id: {{ _eq: $id }} }}) {{ edges {{ node {{ currentDeploymentId }} }} }} }}",
                     {"id": rid})
    return any(e["node"].get("currentDeploymentId") for e in ((got or {}).get(q) or {}).get("edges", []))


def install_control_panel(api):
    """The Machine Control Panel (solution/screens/MesCourseControlPanel.json, built by tools/screens.py on MES Core's
    flows), its route, the flow its Sign Out button calls, and the flow and topics that keep it live. The panel finds Lab 1's EdgeMachine model by
    itself once it exists; with the Andon add-on deployed, Lab 12's substitute panel follows it."""
    print("Machine Control Panel")
    for model in ("ModuleGroup", "Module"):
        for r in load(os.path.join(ROOT, "solution/setup", f"{model}.json"))["payload"]:
            if r["id"] == "mesDevCourse":
                api.upsert(model, {k: v for k, v in r.items() if k != "_customFields"}, f"{model} {r['id']}")
    for t in LIVE_TOPICS:
        api.upsert("Topic", t, f"Topic {t['id']}")
    for path in ("solution/flows/screen/mesDevCourseScreenBadgeOut.json", LIVE_FLOW, TOTALS_FLOW):
        doc = load(os.path.join(ROOT, path))
        api.upsert("DataFlow", doc["header"], doc["header"]["name"])
        version_then_deploy(api, "DataFlow", doc["version"], "dataFlowVersionId", doc["header"]["name"])

    doc = load(os.path.join(ROOT, "solution/screens", PANEL + ".json"))
    comp = doc["components"][0]
    sid = "mesCourseControlPanel"
    api.upsert("Screen", {"id": sid, "name": comp["tabTitle"], "active": True, "moduleId": "mesDevCourse",
                          "isWidget": False}, comp["name"])
    version_then_deploy(api, "Screen", {"id": f"{sid}-1", "number": "1", "screenId": sid, "design": doc},
                        "screenVersionId", comp["name"])
    if deployed(api, "Screen", "andonCallButton"):
        print("  with Lab 12's panel standing in for it")
        install_substitute(api, os.path.join(ROOT, "solution/core-extension/screens", PANEL + "Andon.json"))
    api.upsert("Route", PANEL_ROUTE, f"Route {PANEL_ROUTE['path']}")
    # MES Core's own pages (Production Homepage, Control Panel Access, Workunit Management) open its control panels
    # by route. Pointing those routes at the course panel means every link in the application opens the same panel.
    data, errors = api.gql("query { route(where: { moduleId: { _eq: \"controlPanels\" } }, first: 200) { edges { node { id path screenId } } } }")
    core = [e["node"] for e in (data or {}).get("route", {}).get("edges", [])
            if e["node"]["path"].endswith("/:id") and "/controlPanels/controlPanel" in e["node"]["path"]]
    if core:
        _, errors = api.gql("mutation ($p: [RouteUpdatePayloadInput!]!) { updateRoute(payload: $p) { id } }",
                            {"p": [{"where": {"id": r["id"]}, "update": {"screenId": sid, "title": "Control Panel"}} for r in core]})
        print(f"  MES Core control panel routes now open the course panel ({len(core)}): {'ok' if not errors else errors}")
    # MES Core's Work Unit form requires a Control Panel Screen; fill it on work units that have none.
    data, errors = api.gql("query { workunit(first: 500) { edges { node { id controlPanelScreenId } } } }")
    empty = [e["node"]["id"] for e in (data or {}).get("workunit", {}).get("edges", []) if not e["node"]["controlPanelScreenId"]]
    if empty:
        _, errors = api.gql("mutation ($p: [WorkunitUpdatePayloadInput!]!) { updateWorkunit(payload: $p) { id } }",
                            {"p": [{"where": {"id": i}, "update": {"controlPanelScreenId": sid}} for i in empty]})
        print(f"  Control Panel Screen set on {len(empty)} work units: {'ok' if not errors else errors}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--core-extension", action="store_true", help="also install the MES Core add-on")
    ap.add_argument("--traceability", action="store_true", help="also install the Lab 12c models")
    ap.add_argument("--seed", action="store_true", help="also load starter/seed-data.json")
    ap.add_argument("--only", choices=sorted(PARTS), help="install one part only")
    ap.add_argument("--plant-only", action="store_true",
                    help="load the MES Core plant data from the seed and the Machine Control Panel (no course models, flows or other screens): "
                         "the learner setup before Lab 1")
    ap.add_argument("--control-panel", action="store_true",
                    help="install only the Machine Control Panel "
                         "(learners run this after the starter package, and again after Lab 1)")
    ap.add_argument("--seed-only", action="store_true",
                    help="load starter/seed-data.json (and, with --traceability, the Lab 12c traced order) onto the "
                         "models already in the application, without installing any course model, flow or screen")
    ap.add_argument("--gateway", metavar="GATEWAY_ID", nargs="?", const=SIMS_GATEWAY,
                    help="bind each Edge flow's Device Subscription node to the matching subscriptions on this gateway "
                         f"(default {SIMS_GATEWAY}, the simulators' gateway, which their packages bind their devices to)")
    a = ap.parse_args()
    url, token = os.environ.get("FUUZ_API_URL"), os.environ.get("FUUZ_API_TOKEN")
    if not url or not token:
        sys.exit("Set FUUZ_API_URL and FUUZ_API_TOKEN first.")
    api = Api(url, token)
    if a.plant_only:
        install_seed(api, core_only=True)
        install_control_panel(api)
        return
    if a.control_panel:
        install_control_panel(api)
        return
    if a.seed_only:
        install_seed(api)
        if a.traceability:
            install_seed(api, name="traceability-seed.json")
        return
    parts = [a.only] if a.only else ["course"] + (["core-extension"] if a.core_extension else []) + \
        (["traceability"] if a.traceability else [])
    install_setup(api)
    for part in parts:
        install_models(api, part)
    if a.gateway:
        data, _ = api.gql("query ($g: String!) { deviceGateway(where: { id: { _eq: $g } }) { edges { node { id } } } }",
                          {"g": a.gateway})
        if not (data and data["deviceGateway"]["edges"]):
            sys.exit(f"No gateway {a.gateway!r} in this application. Pair the simulators' gateway at "
                     f"http://localhost:5990 (it pairs as {SIMS_GATEWAY}), then run this again.")
    if a.gateway and "course" in parts:
        install_line_setup_pool(api, a.gateway)  # before the flows, so Edge 05 is bound to the pool
    for part in parts:
        install_flows(api, part, a.gateway)
    for part in parts:
        install_screens(api, part)
        install_routes(api, part)
    if not a.only:
        # After the add-on's screens, so the panel picks up the andon call button when it is installed.
        install_control_panel(api)
    if a.seed:
        install_seed(api)
        if "traceability" in parts:
            install_seed(api, name="traceability-seed.json")


if __name__ == "__main__":
    main()
