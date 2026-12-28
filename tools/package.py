"""Build the course's Fuuz packages from solution/ and starter/.

  python tools/package.py            writes packages/<slug>/ and packages/dist/<Name>@<version>.fuuz

Each package has the layout of a real Fuuz package export (the MES Core accelerator): manifest.json,
definition.json (the Package Builder definition: one selection per model), package-data.json (models,
flows, screens with their routes, and data records in load order), and, for reading and diffs, the same
entries one file each under dataModels/, dataFlows/, screens/ and data/<Model>/. The .fuuz file is a gzip
tar of the three package files, the form Platform > Packages imports.

Packages, installed in this order on an application that already has MES Core:

  mes-dev-course-starter    Line 1's plant data on MES Core: what a learner needs before Lab 1
  mes-dev-course-solution   the reference build: module, topic, models, flows, screens, routes, schedules
  mes-dev-course-andon      the andon call and scrap Pareto add-on on MES Core (Lab 12 and 12b)
  mes-dev-course-ignition   optional: Line 1 connected through Ignition instead of the course's Edge flows
  mes-dev-course-test-data  test and demo data on top of all three: operators, orders and a rolling Line 1 history

Ids are stable (derived from the files), so a rebuild of unchanged content gives the same package.
"""
import copy, gzip, zipfile, hashlib, io, json, os, re, shutil, sys, tarfile, uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from install import ROOT, ROUTES, SCREEN_MODULES, SUBSTITUTES, TOPICS, WIDGETS, files, load  # noqa: E402

OUT = os.path.join(ROOT, "packages")
PLATFORM = "2026.12.0"
NS = uuid.UUID("6f1f8a52-3c1e-4b9e-9d0a-6d6573446576")
COURSE_MODELS = {"EdgeMachine", "EdgeTagMap", "OeeShiftResult"}
LINE1_MODULES = {"mesDevCourse", "mesDevCourseTrace"}


def cid(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


def content_id(kind, item, *content):
    digest = hashlib.sha1(json.dumps(content, sort_keys=True).encode()).hexdigest()
    return cid(kind, item, digest)


def ext(row):
    """Every exported record carries _customFields._externalId."""
    return dict(row, _customFields=row.get("_customFields") or {"_externalId": None})


def setup_rows(model, keep):
    return [ext(r) for r in load(os.path.join(ROOT, "solution/setup", f"{model}.json"))["payload"] if r["id"] in keep]


def ordered(row, keys, defaults):
    """The row's fields in the export's key order, with the export's defaults for fields the source leaves out."""
    out = {k: row.get(k, defaults.get(k)) for k in keys if k in row or k in defaults}
    out.update({k: v for k, v in row.items() if k not in out})
    return out


def model_entry(path):
    doc = copy.deepcopy(load(path))
    doc["header"] = ext(doc["header"])
    doc["version"] = ordered(doc["version"], ["id", "number", "dataModelId", "modelDefinition", "dataModelTypeId"], {})
    return doc


def flow_entry(path):
    doc = copy.deepcopy(load(path))
    doc["header"] = ext(ordered(doc["header"], ["id", "name", "description", "active", "substitutesDataFlowId",
                                                "dataFlowTypeId", "logLevelId", "mcpToolConfiguration", "moduleId"],
                                {"substitutesDataFlowId": None, "mcpToolConfiguration": None}))
    # The version gets an id of its own, from its content: the installer refuses a version whose id an application
    # already holds with other content (for example one that tools/install.py created from the same file).
    vid = content_id("flow", doc["header"]["id"], doc["version"]["flow"]["nodes"], doc["version"].get("diagram"))
    doc["version"]["id"] = doc["version"]["flow"]["id"] = vid
    if doc["version"].get("diagram"):
        doc["version"]["diagram"]["id"] = vid
    return doc


def screen_entry(path, part):
    design = load(path)
    comp = design["components"][0]
    sid = comp["name"][0].lower() + comp["name"][1:]
    module = SCREEN_MODULES[os.path.relpath(os.path.dirname(path), ROOT).replace(os.sep, "/")]
    original, name = SUBSTITUTES.get(comp["name"], (None, comp["tabTitle"]))
    header = ext({"id": sid, "name": name, "description": "", "active": True, "edgeScreen": False,
                  "forceFullscreen": False, "moduleId": module, "substitutesScreenId": original,
                  "isWidget": comp["name"] in WIDGETS})
    version = {"id": content_id("screen", sid, design), "number": "1.0.0", "description": "Course reference solution.",
               "screenId": sid, "design": design}
    routes = [{"id": rid, "title": title, "path": rpath, "moduleId": mod, "screenId": screen,
               "isMenuAccessible": menu, "submenu": ""}
              for rid, title, rpath, screen, mod, menu in ROUTES.get(part, []) if screen == sid]
    return {"header": header, "version": version, "routes": routes}


def schedule(flow_id, name, cron, active):
    """A cron schedule for a flow's Schedule node, as MES Core ships its own (DataFlowSchedule + frequency)."""
    sched = ext({"id": cid("schedule", flow_id), "name": name, "description": None, "active": active,
                 "inputSchema": {}, "dataFlowId": flow_id})
    freq = ext({"id": cid("frequency", flow_id), "name": cron, "active": active, "valid": True, "payload": {},
                "config": {"cronString": cron}, "dataFlowScheduleId": sched["id"], "scheduleTypeId": "cron"})
    return sched, freq


# Fields each selection exports: the same lists as MES Core's definition.json.
FIELDS = {
    "ModuleGroup": ["id", "name", "icon", "description"],
    "Module": ["id", "name", "description", "moduleGroupId"],
    "Sequence": ["id", "name", "type", "increment", "prefix", "suffix", "zeroPadding"],
    "DataModel": ["id", "name", "description", "dataModelKindId"],
    "DataFlow": ["id", "name", "description", "active", "substitutesDataFlowId", "dataFlowTypeId", "logLevelId", "mcpToolConfiguration.enabled",
                 "mcpToolConfiguration.inputSchema", "mcpToolConfiguration.outputSchema", "mcpToolConfiguration.readOnly",
                 "mcpToolConfiguration.destructive", "mcpToolConfiguration.idempotent", "moduleId"],
    "Screen": ["id", "name", "description", "active", "edgeScreen", "forceFullscreen", "moduleId",
               "substitutesScreenId", "isWidget"],
    "DataFlowSchedule": ["id", "name", "description", "active", "inputSchema", "dataFlowId"],
    "DataFlowScheduleFrequency": ["id", "name", "active", "valid", "lastExecution", "payload", "status", "config",
                                  "dataFlowScheduleId", "scheduleTypeId"],
}
FIELDS.update({
    "AccessControlPolicy": ["id", "name", "policy", "description"],
    "AccessControlPolicyGroup": ["id", "name", "description"],
    "AccessControlPolicyGroupAccessControlPolicy": ["id", "accessControlPolicyGroupId", "accessControlPolicyId"],
    "Role": ["id", "name", "description", "menu", "homeScreenId"],
    "RoleAccessControlPolicyGroup": ["id", "accessControlPolicyGroupId", "roleId"],
})
EARLY = {"ModuleGroup", "Module", "Sequence", "Topic"}


def definition_id(name):
    """The Package Builder definition id Fuuz derives from a package name: "Plant Sim ControlLogix EtherNet-IP" is
    plantSimControlLogixEtherNetIp, and the installer creates "MES Developer Course Starter" as
    mesDeveloperCourseStarter."""
    words = [w for w in re.split(r"[^A-Za-z0-9]+", name) if w]
    cap = lambda w: w[0].upper() + (w[1:].lower() if w.isupper() else w[1:])
    return words[0].lower() + "".join(cap(w) for w in words[1:])


def label_field(model, rows):
    for f in ("name", "title", "code", "label"):
        if rows and all(f in r for r in rows):
            return f
    return "id"


class Package:
    def __init__(self, slug, name, version, description):
        self.slug, self.name, self.version, self.description = slug, name, version, description
        self.key = definition_id(name)
        self.version_id = f"{self.key}_pdv_{version.replace('.', '_')}"
        self.models, self.flows, self.screens, self.data = [], [], [], []

    def add_data(self, model, rows):
        if rows:
            self.data.append({"api": "application", "modelName": model, "payload": [ext(r) for r in rows],
                              "metadata": {"insertEarly": True} if model in EARLY else {}})

    def selection(self, model, rows, before):
        lf = label_field(model, rows)
        fields = FIELDS.get(model) or sorted({k for r in rows for k in r if k != "_customFields"},
                                             key=lambda k: (k != "id", k))
        meta = {"dataTransform": "$", "viewFields": [{"id": "id", "label": "id"}] +
                ([{"id": lf, "label": lf}] if lf != "id" else []), "labelField": lf}
        if before:
            meta["insertBefore"] = [{"modelName": before}]
        return {"id": f"{self.version_id}_{model}", "api": "application", "modelName": model,
                "selected": [{"id": r["id"], "label": str(r.get(lf) or r["id"])} for r in rows],
                "fields": [{"name": f} for f in fields] + [{"name": "_customFields._externalId"}],
                "metadata": meta, "packageDefinitionVersionId": self.version_id}

    def definition(self):
        # Every selection names the next one in insertBefore, as Fuuz exports chain them: setup records first,
        # then models, flows and screens, then the data that needs the models.
        early = [(d["modelName"], d["payload"]) for d in self.data if d["modelName"] in EARLY]
        late = [(d["modelName"], d["payload"]) for d in self.data if d["modelName"] not in EARLY]
        parts = [(m, [e["header"] for e in entries]) for m, entries in
                 (("DataModel", self.models), ("DataFlow", self.flows), ("Screen", self.screens)) if entries]
        chain = early + parts + late
        sels = [self.selection(m, rows, chain[i + 1][0] if i + 1 < len(chain) else None) for i, (m, rows) in enumerate(chain)]
        return {"packageDefinition": {"name": self.name},
                "packageDefinitionVersion": {"id": self.version_id, "version": self.version,
                                             "packageDefinitionId": self.key, "exportedFileId": None},
                "packageDefinitionSelections": sels}

    def manifest(self):
        return {"name": self.name, "version": self.version, "applicationPublisherId": None, "enterpriseId": "local",
                "environmentId": "build", "dependencies": {}, "specVersion": "2.0.0", "platformVersion": PLATFORM}

    def numbered(self):
        """Flow and screen versions carry the package's version number: the installer refuses a version number a flow
        or screen already has, so an updated package needs new numbers for what it changed."""
        for e in self.flows + self.screens:
            e["version"]["number"] = self.version
            if "flow" in e["version"]:
                e["version"]["flow"]["version"] = self.version
            if e["version"].get("diagram"):
                e["version"]["diagram"]["version"] = self.version

    def versioned(self, entries, kind):
        """The course's flows and screens numbered with this package's version, under version ids made from their
        content and that number. An update from an earlier version of this package then brings new version ids and
        numbers: the installer refuses a version number that a flow or screen already has (12-14: 1.0.0 to 1.1.0 failed
        with "ScreenVersion already exists ... number 1.0.0"). MES Core's own flows and screens keep Core's ids and
        numbers, so an update leaves them alone."""
        out = []
        for e in entries:
            e = copy.deepcopy(e)
            v = e["version"]
            vid = content_id(kind, e["header"]["id"], v["id"], self.version)
            v["id"], v["number"] = vid, self.version
            if "flow" in v:
                v["flow"]["id"], v["flow"]["version"] = vid, self.version
            if v.get("diagram"):
                v["diagram"]["id"], v["diagram"]["version"] = vid, self.version
            out.append(e)
        return out

    def package_data(self):
        self.numbered()
        return {"dataModels": self.models, "dataFlows": self.flows, "dataMappings": [], "documentDesigns": [],
                "screens": self.screens, "savedTransforms": [], "data": self.data}

    def files(self):
        """(path, bytes) for every file of the package folder, in a stable order."""
        self.numbered()
        dump = lambda o: (json.dumps(o, indent=2, ensure_ascii=False) + "\n").encode()
        out = [("manifest.json", dump(self.manifest())), ("definition.json", dump(self.definition())),
               ("package-data.json", dump(self.package_data()))]
        for folder, entries in (("dataModels", self.models), ("dataFlows", self.flows), ("screens", self.screens)):
            out += [(f"{folder}/component-{i}.json", dump(e)) for i, e in enumerate(entries)]
        for d in self.data:
            out.append((f"data/{d['modelName']}/component-0.json", dump(d)))
        return out

    def write(self):
        folder = os.path.join(OUT, self.slug)
        shutil.rmtree(folder, ignore_errors=True)
        content = self.files()
        for rel, data in content:
            path = os.path.join(folder, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
        with open(os.path.join(folder, "README.md"), "w") as fh:
            fh.write(self.readme())
        os.makedirs(os.path.join(OUT, "dist"), exist_ok=True)
        archive = os.path.join(OUT, "dist", self.archive_name())
        # A .fuuz file is a gzip tar, laid out as Fuuz exports it: a "." directory entry, then definition.json,
        # manifest.json and package-data.json at the root, files mode 0600.
        raw = io.BytesIO()
        with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            root = tarfile.TarInfo(".")
            root.type, root.mode, root.mtime = tarfile.DIRTYPE, 0o700, 0
            tar.addfile(root)
            for rel, data in sorted(content[:3]):
                info = tarfile.TarInfo(rel)
                info.size, info.mtime, info.mode = len(data), 0, 0o600
                tar.addfile(info, io.BytesIO(data))
        packed = io.BytesIO()
        with gzip.GzipFile(fileobj=packed, mode="wb", mtime=0, filename="", compresslevel=6) as gz:
            gz.write(raw.getvalue())
        data = bytearray(packed.getvalue())
        data[8], data[9] = 0, 3  # gzip header XFL 0 and OS 3 (Unix), as in Fuuz's own exports
        with open(archive, "wb") as fh:
            fh.write(bytes(data))
        return archive

    def archive_name(self):
        return f"{self.name}@{self.version}.fuuz"

    def readme(self):
        rows = [("Data models", [e["header"]["name"] for e in self.models]),
                ("Data flows", [e["header"]["name"] for e in self.flows]),
                ("Screens", [e["header"]["name"] for e in self.screens])] + \
               [(d["modelName"], [str(r.get(label_field(d["modelName"], d["payload"])) or r["id"]) for r in d["payload"]])
                for d in self.data]
        table = "\n".join(f"| {k} | {len(v)} | {', '.join(v[:8])}{', ...' if len(v) > 8 else ''} |" for k, v in rows if v)
        return (f"# {self.name} {self.version}\n\n{self.description}\n\n"
                f"Install `../dist/{self.archive_name()}` from **Platform > Packages** in your "
                f"application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.\n\n"
                f"| What | Count | Items |\n| --- | --- | --- |\n{table}\n\n"
                f"Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.\n")


COURSE_HOME = "mesCourseProductionHome"


def add_access(p, path, home=None):
    """Training roles from starter/access.json, as the five records a Fuuz export carries for them: policy, policy
    group, group-policy link (id "<group>.<policy>"), role and role-group link (id "<role>.<group>"). home replaces the
    course's Production Home, for a package that doesn't hold that screen: a role can't open on a missing one."""
    acl = load(path)
    p.add_data("AccessControlPolicy", [{"id": x["id"], "name": x["name"], "policy": {"statements": x["statements"]},
                                        "description": x["description"]} for x in acl["policies"]])
    p.add_data("AccessControlPolicyGroup", [{k: g[k] for k in ("id", "name", "description")} for g in acl["groups"]])
    p.add_data("AccessControlPolicyGroupAccessControlPolicy",
               [{"id": f"{g['id']}.{pid}", "accessControlPolicyGroupId": g["id"], "accessControlPolicyId": pid}
                for g in acl["groups"] for pid in g["policies"]])
    p.add_data("Role", [{"id": r["id"], "name": r["name"], "description": r["description"], "menu": r["menu"],
                         "homeScreenId": home if home and r.get("homeScreenId") == COURSE_HOME else r.get("homeScreenId")}
                        for r in acl["roles"]])
    p.add_data("RoleAccessControlPolicyGroup",
               [{"id": f"{r['id']}.{gid}", "accessControlPolicyGroupId": gid, "roleId": r["id"]}
                for r in acl["roles"] for gid in r["groups"]])


def starter(home="productionHomepage"):
    """home: the operator and supervisor roles' home screen, MES Core's own when the package stands alone."""
    p = Package("mes-dev-course-starter", "MES Developer Course Starter", "1.5.0",
                "Line 1's plant data on MES Core, everything a learner needs before Lab 1: the Plant 1 shifts, "
                "Line 1's machine states and state lists, area PACK, line LINE1, machines M1 to M4, three products, "
                "the Default process, scrap reasons and andon reasons, badge-in employees (operators 1001 and 1002, "
                "supervisor 2001), and the training roles (MES Course Developer, Operator and Supervisor) with their "
                "policy groups and policies. It also loads 7 days of sample history for Line 1 (machine states, good "
                "counts and scrap, ids TEST-) a few minutes after it installs, and adds the Course Data screen "
                "(/mesCourseData/courseData) to load, reset or remove that sample history, and to add the rows Labs 1 and 12c "
                "ask for once their models are deployed. It holds no course models, "
                "and no flows or screens the labs build. Requires MES Core.")
    for model, rows in load(os.path.join(ROOT, "starter", "seed-data.json")).items():
        if model not in COURSE_MODELS:
            p.add_data(model, rows)
    add_access(p, os.path.join(ROOT, "starter", "access.json"), home)
    p.add_data("Employee", load(os.path.join(ROOT, "solution", "test-data", "records.json"))["Employee"])
    # Course Data: its own module group, so the learner's Lab 1 module group and module stay theirs to create.
    p.add_data("ModuleGroup", setup_rows("ModuleGroup", {"mesCourseData"}))
    p.add_data("Module", setup_rows("Module", {"mesCourseData"}))
    p.flows += [flow_entry(f) for f in files("course-data", "flows")]
    p.screens += [screen_entry(f, "course-data") for f in files("course-data", "screens")]
    s, f = schedule("mesCourseDataFirstLoad", "Course Data 02 - First Load every 5 minutes until done", "*/5 * * * *", True)
    # MES Core installs its flow that gives an ended machine state its end time, but no schedule for it, so no state is
    # ever closed. Labs 2 and 7 list the open ones.
    e, g = schedule("backFillEndDatesOfWorkunitHistory", "Course Data 04 - End Machine States every minute", "* * * * *", True)
    p.add_data("DataFlowSchedule", [s, e])
    p.add_data("DataFlowScheduleFrequency", [f, g])
    return p


def solution():
    p = Package("mes-dev-course-solution", "MES Developer Course Solution", "1.23.0",
                "The course's reference build on MES Core: the MES Developer Course module group and modules, the "
                "mes.standardSignal topic, the EdgeMachine and OeeShiftResult models and the Lab 12c lot models, "
                "every course flow (Edge 01 to 03, System 01 and 02, Document 01, Integration 01 and 02, Screen 01 "
                "and 02), the work order, Line Board and OEE screens with their menu routes, the OEE rollup "
                "schedule, Line 1's EdgeMachine rows and the Lab 12c traced order. Requires MES Core and the "
                "starter package. Edge flows still need binding to your gateway's subscriptions.")
    p.add_data("ModuleGroup", setup_rows("ModuleGroup", {"mesDevCourse"}))
    p.add_data("Module", setup_rows("Module", LINE1_MODULES))
    p.add_data("Topic", TOPICS)
    for part in ("course", "traceability"):
        p.models += [model_entry(f) for f in files(part, "data-models")]
        p.flows += [flow_entry(f) for f in files(part, "flows")]
        p.screens += [screen_entry(f, part) for f in files(part, "screens")]
    # New version ids for every release: with the ids of unchanged flows kept, as in 1.0.1, the installer refuses an
    # update over 1.0.0 ("flow has a deployed version newer than ...").
    p.flows, p.screens = p.versioned(p.flows, "flow"), p.versioned(p.screens, "screen")
    s1, f1 = schedule("mesDevCourseSysOeeShiftRollup", "System 01 - OEE Shift Rollup hourly", "5 * * * *", True)
    s2, f2 = schedule("mesDevCourseIntErpPullOrders", "Integration 01 - ERP Pull every 5 minutes (turn on in Lab 9)",
                      "*/5 * * * *", False)
    p.add_data("DataFlowSchedule", [s1, s2])
    p.add_data("DataFlowScheduleFrequency", [f1, f2])
    p.add_data("EdgeMachine", load(os.path.join(ROOT, "starter", "seed-data.json"))["EdgeMachine"])
    for model, rows in load(os.path.join(ROOT, "starter", "traceability-seed.json")).items():
        p.add_data(model, rows)
    return p


def andon():
    p = Package("mes-dev-course-andon", "MES Developer Course Andon Add-on", "1.5.0",
                "An andon call add-on for MES Core (Lab 12) and the scrap reason Pareto (Lab 12b): the AndonCall "
                "model and andonCallNumber sequence, the Andon Calls notification channel, Core Ext 01 to 03, the Andon Call button widget for the "
                "operator station, a Machine Control Panel with that button in its Andon sheet, and the Andon board "
                "and Scrap Pareto screens with their menu routes. The panel is a substitute: every link to the "
                "course's Machine Control Panel opens it, and the original stays as it is. Requires the course package "
                "(MES Core, the Machine Control Panel, andon and scrap reasons) and the EdgeMachine model from Lab 1 "
                "or the solution package, which the andon light flow reads. To get the emails, add yourself as a recipient of "
                "the Andon Calls channel after you install it.")
    p.add_data("ModuleGroup", setup_rows("ModuleGroup", {"mesDevCourse"}))
    p.add_data("Module", setup_rows("Module", {"mesDevCourseAndon"}))
    p.add_data("Sequence", setup_rows("Sequence", {"andonCallNumber"}))
    p.add_data("NotificationChannel", setup_rows("NotificationChannel", {"andonCalls"}))
    p.models += [model_entry(f) for f in files("core-extension", "data-models")]
    p.flows += [flow_entry(f) for f in files("core-extension", "flows")]
    p.screens += [screen_entry(f, "core-extension") for f in files("core-extension", "screens")]
    p.flows, p.screens = p.versioned(p.flows, "flow"), p.versioned(p.screens, "screen")
    return p


CORE_URL = "https://mfgx-public.s3.amazonaws.com/packages/MES%20Accelerator%20Package@1.0.12.fuuz"
CORE_CACHE = os.path.join(ROOT, "tools", ".cache", "MES Accelerator Package@1.0.12.fuuz")


def load_core():
    """MES Core 1.0.12 as Fuuz publishes it: (definition, package-data). Downloaded once into tools/.cache/."""
    if not os.path.exists(CORE_CACHE):
        import urllib.request
        os.makedirs(os.path.dirname(CORE_CACHE), exist_ok=True)
        urllib.request.urlretrieve(CORE_URL, CORE_CACHE)
    with tarfile.open(CORE_CACHE, "r:gz") as tar:
        read = lambda n: json.load(tar.extractfile(n))
        return read("definition.json"), read("package-data.json")


def without_people(value):
    """Core's flows ship with the test payloads their authors last ran, and some of them name people, two with an
    email address. Test data only: nothing reads it at run time, so each one becomes a made-up user."""
    if isinstance(value, dict):
        out = {k: without_people(v) for k, v in value.items()}
        if isinstance(out.get("email"), str) and "@" in out["email"] and "lastName" in out:
            out.update(id="test-user", email="test.user@example.com", firstName="Test", lastName="User")
            if "middleName" in out:
                out["middleName"] = None
        if isinstance(out.get("employeeFullName"), str) and isinstance(out.get("userId"), str):
            out.update(userId="test-user", employeeFullName="Test User")
        return out
    return [without_people(v) for v in value] if isinstance(value, list) else value


class Bundle(Package):
    """One package that holds MES Core and a course package: Core's models, flows, screens, documents and records
    first, then the course's, merged per model so each model keeps one selection. The installer then needs nothing
    installed beforehand. Core's own selections (fields, transforms) are kept and widened to the course's rows."""

    def __init__(self, slug, name, version, description, course):
        super().__init__(slug, name, version, description)
        self.core_def, core = load_core()
        self.course = course
        self.documents = core["documentDesigns"]
        self.transforms, self.mappings = core["savedTransforms"], core["dataMappings"]
        self.models = core["dataModels"] + course.models
        self.flows = without_people(core["dataFlows"]) + self.versioned(course.flows, "flow")
        self.screens = core["screens"] + self.versioned(course.screens, "screen")
        merged = {d["modelName"]: copy.deepcopy(d) for d in core["data"]}
        order = [d["modelName"] for d in core["data"]]
        for d in course.data:
            if d["modelName"] in merged:
                have = {r["id"] for r in merged[d["modelName"]]["payload"]}
                clash = [r["id"] for r in d["payload"] if r["id"] in have]
                if clash:
                    raise SystemExit(f"{d['modelName']} ids in both MES Core and {course.name}: {clash}")
                merged[d["modelName"]]["payload"] += d["payload"]
            else:
                merged[d["modelName"]] = d
                order.append(d["modelName"])
        self.data = [merged[m] for m in order]

    def package_data(self):
        return {"dataModels": self.models, "dataFlows": self.flows, "dataMappings": self.mappings,
                "documentDesigns": self.documents, "screens": self.screens, "savedTransforms": self.transforms,
                "data": self.data}

    def definition(self):
        core_sel = {s["modelName"]: s for s in self.core_def["packageDefinitionSelections"]}
        parts = [("DocumentDesign", self.documents), ("DataModel", self.models), ("DataFlow", self.flows),
                 ("Screen", self.screens)]
        early = [d for d in self.data if d["modelName"] in EARLY or (d.get("metadata") or {}).get("insertEarly")]
        late = [d for d in self.data if d not in early]
        chain = [(d["modelName"], d["payload"]) for d in early] + \
                [(m, [e["header"] for e in entries]) for m, entries in parts if entries] + \
                [(d["modelName"], d["payload"]) for d in late]
        sels = []
        for i, (model, rows) in enumerate(chain):
            before = chain[i + 1][0] if i + 1 < len(chain) else None
            mine = self.selection(model, rows, before)
            if model in core_sel:
                sel = copy.deepcopy(core_sel[model])
                sel["id"], sel["packageDefinitionVersionId"] = mine["id"], self.version_id
                sel["selected"] = mine["selected"]
                names = [f["name"] for f in sel["fields"]]
                sel["fields"] += [f for f in mine["fields"] if f["name"] not in names]
                meta = sel.setdefault("metadata", {})
                meta.pop("insertBefore", None)
                if before:
                    meta["insertBefore"] = [{"modelName": before}]
                mine = sel
            sels.append(mine)
        return {"packageDefinition": {"name": self.name},
                "packageDefinitionVersion": {"id": self.version_id, "version": self.version,
                                             "packageDefinitionId": self.key, "exportedFileId": None},
                "packageDefinitionSelections": sels}

    def files(self):
        # Only the three package files: MES Core's 15 MB of JSON stays out of the repository unpacked.
        dump = lambda o: (json.dumps(o, indent=2, ensure_ascii=False) + "\n").encode()
        return [("manifest.json", dump(self.manifest())), ("definition.json", dump(self.definition())),
                ("package-data.json", json.dumps(self.package_data(), ensure_ascii=False).encode())]

    def write(self):
        archive = super().write()
        folder = os.path.join(OUT, self.slug)
        for rel in ("manifest.json", "definition.json", "package-data.json"):
            os.remove(os.path.join(folder, rel))
        return archive

    def readme(self):
        core_models = len(self.models) - len(self.course.models)
        return (f"# {self.name} {self.version}\n\n{self.description}\n\n"
                f"Install `../dist/{self.archive_name()}` from **Installed Packages** in a new application. "
                f"See [GETTING-STARTED.md](../../GETTING-STARTED.md).\n\n"
                f"| Part | Models | Flows | Screens | Records |\n| --- | --- | --- | --- | --- |\n"
                f"| MES Core 1.0.12 | {core_models} | {len(self.flows) - len(self.course.flows)} | "
                f"{len(self.screens) - len(self.course.screens)} | "
                f"{sum(len(d['payload']) for d in self.data) - sum(len(d['payload']) for d in self.course.data)} |\n"
                f"| {self.course.name} {self.course.version} | {len(self.course.models)} | {len(self.course.flows)} | "
                f"{len(self.course.screens)} | {sum(len(d['payload']) for d in self.course.data)} |\n\n"
                f"The course part is the same content as [{self.course.slug}](../{self.course.slug}/README.md). "
                f"Built by `python tools/package.py`, which downloads MES Core from Fuuz's public package store; "
                f"do not edit these files by hand.\n\n"
                "## Bundling MES Core: what to know\n\n"
                "- **Ownership and license.** MES Core is Fuuz's own accelerator, published by Fuuz as a public package "
                "and a public repository (Fuuz-Platform/application-mes-core-accelerator) with no license file. "
                "Bundling it unchanged in a Fuuz course is Fuuz redistributing its own work; anyone else forking this "
                "repository should check with Fuuz before republishing it.\n"
                "- **One install, one name.** The application lists one installed package, MES Developer Course. MES "
                "Core does not appear as Accelerator Package 1.0.12, so checks that look for that name must look for "
                "this one instead.\n"
                "- **Pinned to Core 1.0.12.** A new MES Core release means rebuilding this package with a new version "
                "number. Installing a later MES Core on top of it is an update of records this package created, so "
                "test it first in a copy of the application.\n"
                "- **New applications only.** An application that already has MES Core, or the separate course "
                "packages, should not install this package: the same records would come from two packages.\n"
                "- **Changes to Core.** The only changes to Core's content are routes: its three control panel routes "
                "open the course's Machine Control Panel, as `install.py --control-panel` does, and its Production "
                "History, Work Unit Device Map and Scrap & Defect mapping routes open the course's Production "
                "History, Equipment Devices and Scrap and Defect Codes screens. Core's own screens stay installed, "
                "unchanged.\n")


def ignition():
    p = Package("mes-dev-course-ignition", "MES Developer Course Ignition Add-on", "1.2.0",
                "Optional: connects Line 1 to the course's MES through Ignition and the Fuuz module for Ignition. "
                "Ignition 01 turns tag values into the course's standard signals, Ignition 02 writes a loaded order to "
                "the machine, and Ignition 03 sets its stack light. Seven screens show Line 1 live from Ignition, and send a "
                "speed target and a message back. The MES itself does not change. Ignition 01 "
                "installs switched off, so nothing is counted twice: follow "
                "[solution/ignition](../../solution/ignition/README.md) to switch Line 1 over. Requires MES Core and "
                "the starter, solution and andon packages.")
    p.add_data("ModuleGroup", setup_rows("ModuleGroup", {"mesDevCourse"}))
    p.add_data("Module", setup_rows("Module", {"ignitionTrainingMes"}))
    p.flows = p.versioned([flow_entry(f) for f in files("ignition", "flows")], "flow")
    p.screens = p.versioned([screen_entry(f, "ignition") for f in files("ignition", "screens")], "screen")
    return p


def test_data():
    p = Package("mes-dev-course-test-data", "MES Developer Course Test Data", "1.4.0",
                "Test and demo data for an application with MES Core and the starter, solution and andon packages: "
                "test work orders in every status "
                "(two released to M2, two planned for the release screen, one on hold, one complete), and flow "
                "Test 01 - Rolling Test History, which runs every 10 minutes and keeps Line 1's last 7 days of "
                "machine states, good counts, scrap with reasons and andon calls, and 14 days of shift OEE, current. "
                "Its first run loads the whole history. Every test record's id starts with TEST-. Never install it "
                "in a learner's application: the labs build the orders, OEE results and andon calls.")
    p.add_data("ModuleGroup", setup_rows("ModuleGroup", {"mesDevCourse"}))
    p.add_data("Module", setup_rows("Module", {"mesDevCourseTest"}))
    p.flows += [flow_entry(f) for f in files("test-data", "flows")]
    s, f = schedule("mesDevCourseTestRollingHistory", "Test 01 - Rolling Test History every 10 minutes",
                    "*/10 * * * *", True)
    p.add_data("DataFlowSchedule", [s])
    p.add_data("DataFlowScheduleFrequency", [f])
    for model, rows in load(os.path.join(ROOT, "solution", "test-data", "records.json")).items():
        if model != "Employee":  # the starter package carries the employees
            p.add_data(model, rows)
    return p



def learner():
    """The starter plus what a learner's application needs from the course before Lab 1 and the labs don't build:
    the Machine Control Panel (it finds Lab 1's EdgeMachine model by itself once the learner builds it), its route and Sign Out flow, and Line 1's work units pointing at it."""
    from install import LIVE_FLOW, LIVE_TOPICS, PANEL, PANEL_ROUTE, TOTALS_FLOW
    p = starter(COURSE_HOME)
    p.add_data("ModuleGroup", setup_rows("ModuleGroup", {"mesDevCourse"}))
    p.add_data("Module", setup_rows("Module", {"mesDevCourse"}))
    p.flows.append(flow_entry(os.path.join(ROOT, "solution/flows/screen/mesDevCourseScreenBadgeOut.json")))
    # The panel and Production Home reload on data changes: the flow that publishes them, and its topics.
    p.flows.append(flow_entry(os.path.join(ROOT, LIVE_FLOW)))
    # KEEP REST FOR LATER loads an order more than once: the flow that keeps its total over all its runs.
    p.flows.append(flow_entry(os.path.join(ROOT, TOTALS_FLOW)))
    p.add_data("Topic", LIVE_TOPICS)
    panel = screen_entry(os.path.join(ROOT, "solution/screens", PANEL + ".json"), "course")
    doc = panel["version"]["design"]
    panel["version"]["id"] = content_id("screen", panel["header"]["id"], doc)
    panel["routes"] = [dict(PANEL_ROUTE, submenu="")]
    p.screens.append(panel)
    # The supervisor's reports and setup pages (tools/report_screens.py), in their own module under Course Data.
    p.add_data("Module", setup_rows("Module", {"mesCourseReports"}))
    p.screens += [screen_entry(f, "reports") for f in files("reports", "screens")]
    for d in p.data:
        if d["modelName"] == "Workunit":
            for r in d["payload"]:
                r.setdefault("controlPanelScreenId", panel["header"]["id"])
                r["controlPanelScreenId"] = r["controlPanelScreenId"] or panel["header"]["id"]
    return p


# MES Core screens the course took over after 1.0.0: they keep their routes and get the course screen's design
# (see course()).
SCREENS_TAKEN_OVER = {"productionHomepage"}


def course():
    b = Bundle("mes-developer-course", "MES Developer Course", "1.22.0",
               "Everything a learner's application needs before Lab 1, in one package: MES Core 1.0.12 (Fuuz's MES "
               "accelerator: its models, flows, screens and setup records), Line 1's plant data, badge-in employees, "
               "the training roles, the Course Data screen with its sample history, and the Machine Control Panel. "
               "Install it into a new, empty application. It holds none of the models, flows or screens the labs "
               "build.", learner())
    # MES Core's own pages open its control panels by route: point those routes at the course panel, as
    # install.py --control-panel does, so every link in the application opens the same panel.
    panel = next(e for e in b.screens if e["header"]["id"] == "mesCourseControlPanel")
    for e in b.screens:
        if e is panel:
            continue
        keep = []
        for r in e.get("routes") or []:
            if r["path"].endswith("/:id") and "/controlPanels/controlPanel" in r["path"]:
                panel["routes"].append(dict(r, screenId=panel["header"]["id"], title="Control Panel"))
            else:
                keep.append(r)
        if e.get("routes"):
            e["routes"] = keep
    # MES Core's Production History, Work Unit Device Map and Scrap & Defect mapping pages open the course's
    # versions: Core's paths still work for every link to them, but leave the menu so only the Reports entries show
    # (Core's screens stay installed, unchanged).
    from install import REPLACES
    by_id = {e["header"]["id"]: e for e in b.screens}
    for core_id, course_id in REPLACES.items():
        core, ours = by_id.get(core_id), by_id.get(course_id)
        if core and ours and core_id in SCREENS_TAKEN_OVER:
            # 1.0.0 shipped this route under Core's screen, and an update can't move a route to another screen (the
            # installer creates it again: "A record already exists in the Route model"). So Core's screen keeps its
            # route and gets the course screen's design as a new version instead.
            v = copy.deepcopy(ours["version"])
            v["id"], v["screenId"] = content_id("screen", core_id, v["id"]), core_id
            core["version"] = v
            continue
        if core and ours and core.get("routes"):
            ours["routes"] = (ours.get("routes") or []) + [dict(r, screenId=course_id, isMenuAccessible=False)
                                                    for r in core["routes"]]
            core["routes"] = []
    return b


def point_marketplace_at(archive):
    """The Fuuz Marketplace installs the file fuuz.marketplace.json names, whatever the release is called: v1.6.0 went out
    with the 1.3.0 file. So the course build keeps that path in step."""
    path = os.path.join(ROOT, "fuuz.marketplace.json")
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    file = os.path.relpath(archive, ROOT).replace(os.sep, "/")
    new = re.sub(r'("package":\s*\{\s*"path":\s*")[^"]*', lambda m: m.group(1) + file, text, count=1)
    if json.loads(new)["package"]["path"] != file:
        raise SystemExit(f"fuuz.marketplace.json: couldn't set package.path to {file}")
    if new != text:
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new)


def main():
    for build in (starter, solution, andon, ignition, test_data, course):
        pkg = build()
        archive = pkg.write()
        if build is course:
            point_marketplace_at(archive)
        print(f"{os.path.relpath(archive, ROOT)}: {len(pkg.models)} models, {len(pkg.flows)} flows, "
              f"{len(pkg.screens)} screens, {sum(len(d['payload']) for d in pkg.data)} records "
              f"({os.path.getsize(archive) // 1024} KB)")


if __name__ == "__main__":
    main()
