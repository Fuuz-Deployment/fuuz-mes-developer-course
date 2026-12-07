"""Generate Fuuz data flow (header + version with flow and diagram) files for the course reference app."""
import json, os, sys, uuid, textwrap

OUT = sys.argv[1]
NS = uuid.UUID("0c7d1e2f-3a4b-4c5d-8e6f-7a8b9c0d1e2f")
SOURCES = {"schedule", "dataChanges", "topic", "request", "deviceSubscription", "webhook"}
PORT_FIELDS = ["nextNodes", "onTrueNextNodes", "onFalseNextNodes", "tryNextNodes", "catchNextNodes",
               "onConfirmNextNodes", "onDeclineNextNodes"]
STD_TOPIC = "mes.standardSignal"


def uid(*p):
    return str(uuid.uuid5(NS, "/".join(p)))


def jsonata(expr):
    """Edge Gateway flows run their logic as JSONata in transform nodes."""
    return textwrap.dedent(expr).strip()


def js(code):
    """Scripts end with a newline: Fuuz rejects a script whose last line is a // comment without one."""
    return textwrap.dedent(code).strip() + "\n"


DEFAULT_LOGGING = {"executionMetrics": False, "executionStarted": False, "executionSucceeded": False,
                   "executionFailed": True, "enableTraceLogging": False}
DEFAULT_DEBUG = {"breakpointEnabled": False, "publishSubscribeClient": False, "publishToMFGx": False}

NOTES = {}


def gql_vars(text):
    """MES Core declares id variables as String (String!, [String!]!), never ID."""
    return text.replace("[ID!]!", "[String!]!").replace(": ID!", ": String!")


def core_shape(ntype, data):
    """Node data in the shapes the MES Core package export uses."""
    for k in ("query", "mutation"):
        if k in data:
            data[k] = gql_vars(data[k])
    if ntype == "when":  # not a Core node type: an ifElse whose false port goes nowhere
        ntype = "ifElse"
        data = {"transform": data["transform"], "onTrueNextNodes": data["nextNodes"], "onFalseNextNodes": []}
    elif ntype == "snackbar":
        msg = data["messageTransform"]
        data = {"severityTransform": json.dumps(data.get("variant", "success")), "titleTransform": msg,
                "messageTransform": msg, "dataTransform": "$", "nextNodes": data["nextNodes"]}
    elif ntype == "searchTable":
        data = {"screenElementTransform": json.dumps(data["elementName"]), "nextNodes": data["nextNodes"]}
    elif ntype == "schedule":
        data = {"configure": "Open Schedule Editor", "nextNodes": data["nextNodes"]}
    elif ntype == "navigateReload":  # not a Core node type: screen flows answer with a response node
        ntype = "response"
        data = {"responseTransform": "$", "nextNodes": []}
    return ntype, data


def build(flow_id, name, ftype, description, nodes, folder, module="mesDevCourse", lab=None):
    """nodes: list of (key, name, type, data, note). Port values use node keys; resolved to ids here."""
    ids = {k: uid(flow_id, k) for k, *_ in nodes}

    def res(v):
        return [ids[x] for x in v]

    flow_nodes = []
    for key, nname, ntype, data, note in nodes:
        data = json.loads(json.dumps(data))
        ntype, data = core_shape(ntype, data)
        if note:
            NOTES.setdefault((folder, name), []).append((nname, note))
        for pf in PORT_FIELDS:
            if pf in data:
                data[pf] = res(data[pf])
        if "branches" in data:
            for b in data["branches"]:
                b["nextNodes"] = res(b["nextNodes"])
        node = {"id": ids[key], "name": nname, "type": ntype, "data": data,
                "debug": DEFAULT_DEBUG, "logging": DEFAULT_LOGGING, "_note": note}
        flow_nodes.append(node)

    version_id = uid(flow_id, "v1")
    notes = {n["id"]: n.pop("_note") for n in flow_nodes}
    flow = {"id": version_id, "name": name, "type": ftype, "version": "1.0.0", "nodes": flow_nodes}
    doc = {
        "header": {"id": flow_id, "name": name, "description": description, "active": True,
                   "dataFlowTypeId": ftype, "logLevelId": "Info", "moduleId": module},
        "version": {"id": version_id, "number": "1.0.0", "description": f"Course reference solution{(' for ' + lab) if lab else ''}.",
                    "dataFlowId": flow_id, "flow": flow,
                    "diagram": dict(diagram(version_id, flow_nodes, notes), name=name, type=ftype, version="1.0.0",
                                    walkthrough={"steps": [], "includeIntroduction": True})},
    }
    d = os.path.join(OUT, folder)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{flow_id}.json"), "w") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")


# Output port labels as the Fuuz flow designer writes them, by port field and, for nextNodes, by node type.
PORT_LABELS = {"onTrueNextNodes": "True", "onFalseNextNodes": "False", "tryNextNodes": "Try",
               "catchNextNodes": "Catch", "onConfirmNextNodes": "Confirm", "onDeclineNextNodes": "Decline"}
SOURCE_LABELS = {"request": "Payload", "schedule": "Payload", "dataChanges": "Message"}


def out_ports(node):
    """(port key, port fields, targets) for each output port, in the designer's shape: a plain port is
    labelled and points at data.<field>; a switch or fork branch is a port in the data.branches group."""
    data = node["data"]
    ports = []
    for pf in PORT_FIELDS:
        if pf in data:
            label = PORT_LABELS.get(pf) or SOURCE_LABELS.get(node["type"], "Output")
            ports.append((f"data.{pf}", {"fieldLabel": label, "fieldPath": f"data.{pf}"}, data[pf]))
    if "branches" in data:
        for i, b in enumerate(data["branches"]):
            ports.append((f"data.branches[{i}]",
                          {"fieldLabel": None, "fieldPath": "nextNodes", "groupIndex": i,
                           "groupPath": "data.branches", "groupName": b["name"]}, b["nextNodes"]))
    return ports


def diagram(version_id, nodes, notes=None):
    """The designer's diagram: a links layer and a nodes layer. Every port has a unique id and name; each
    link names its source and target node and port, and both ports list the link. Nodes are laid out in
    columns by distance from the source node."""
    notes = notes or {}
    byid = {n["id"]: n for n in nodes}
    depth = {}
    roots = [n["id"] for n in nodes if n["type"] in SOURCES] or [nodes[0]["id"]]
    queue = [(r, 0) for r in roots]
    while queue:
        nid, d = queue.pop(0)
        if nid in depth and depth[nid] >= d:
            continue
        depth[nid] = d
        for _, _, targets in out_ports(byid[nid]):
            for t in targets:
                if d + 1 < 50:
                    queue.append((t, d + 1))
    rows = {}
    for n in nodes:
        d = depth.get(n["id"], 0)
        rows.setdefault(d, []).append(n["id"])
    pos = {}
    for d, col in rows.items():
        for i, nid in enumerate(col):
            pos[nid] = (100 + d * 300, 100 + i * 160)

    links, dnodes, in_ports, out_ids = {}, {}, {}, {}
    for n in nodes:
        x, y = pos[n["id"]]
        ports = []
        if n["type"] not in SOURCES:
            pid = uid(n["id"], "in")
            in_ports[n["id"]] = pid
            ports.append({"id": pid, "type": "default", "x": x - 8, "y": y + 32, "name": uid(pid, "name"),
                          "parentNode": n["id"], "links": [], "in": True})
        outs = out_ports(n)
        for i, (key, fields, _) in enumerate(outs):
            pid = uid(n["id"], key)
            out_ids[(n["id"], key)] = pid
            ports.append(dict({"id": pid, "type": "default", "x": x + 200, "y": y + 32 + i * 24,
                               "name": uid(pid, "name"), "parentNode": n["id"], "links": [], "in": False,
                               "groupIndex": None, "groupPath": None}, **fields))
        node = {"id": n["id"], "type": n["type"], "selected": False, "x": x, "y": y, "ports": ports,
                "data": n["data"], "debug": n["debug"], "logging": n["logging"], "name": n["name"]}
        if notes.get(n["id"]):
            node["note"] = notes[n["id"]]
        dnodes[n["id"]] = node
    for n in nodes:
        for key, _, targets in out_ports(n):
            sp = out_ids[(n["id"], key)]
            sport = next(p for p in dnodes[n["id"]]["ports"] if p["id"] == sp)
            for t in targets:
                if t not in in_ports:
                    raise ValueError(f"{n['name']} links to a node with no input port: {t}")
                lid = uid(n["id"], key, t)
                tp = in_ports[t]
                tport = next(p for p in dnodes[t]["ports"] if p["id"] == tp)
                links[lid] = {"id": lid, "type": "default", "selected": False, "source": n["id"],
                              "sourcePort": sp, "target": t, "targetPort": tp, "labels": [], "width": 3,
                              "curvyness": 50,
                              "points": [{"id": uid(lid, "a"), "type": "point", "x": sport["x"], "y": sport["y"]},
                                         {"id": uid(lid, "b"), "type": "point", "x": tport["x"], "y": tport["y"]}]}
                sport["links"].append(lid)
                tport["links"].append(lid)
    return {"id": version_id, "offsetX": 0, "offsetY": 0, "zoom": 80, "gridSize": 5,
            "layers": [{"id": uid(version_id, "links"), "type": "diagram-links", "isSvg": True, "transformed": True,
                        "models": links},
                       {"id": uid(version_id, "nodes"), "type": "diagram-nodes", "isSvg": False,
                        "transformed": True, "models": dnodes}]}


def N(key, name, ntype, note="", **data):
    return (key, name, ntype, data, note)


# =====================================================================================
# EDGE FLOWS (run on the Fuuz Edge Gateway)
# =====================================================================================

NORMALIZE = jsonata(r"""
/* Golden standard normalizer (Lab 5).
   Input: one Device Subscription event, { "topic": "...tagValues.<subscription id>", "value": "<string>" }.
   Each subscription is named with the tag's standard path, e.g. demo.plant1.line1.m2.Count.Good.
   Output: one standard signal envelope, or null for anything that isn't a standard signal. */
(
  $SIGNALS := {
    "State": "STATE",
    "Mode": "MODE",
    "Count/Good": "GOOD_COUNT",
    "Count/Reject": "REJECT_COUNT",
    "Fault/Code": "FAULT",
    "Health/Heartbeat": "HEARTBEAT",
    "Mes/OrderAck": "ORDER_ACK"
  };
  $NUMERIC := ["GOOD_COUNT", "REJECT_COUNT", "FAULT", "HEARTBEAT"];

  /* READ EVENT: the subscription id is everything after ".tagValues." in the topic. */
  $sub := $contains(topic, ".tagValues.") ? $substringAfter(topic, ".tagValues.") : "";
  $parts := $split($replace($sub, /^ns=\d+;s=/, ""), /[.\/]/)[$ != ""];
  $n := $count($parts);

  /* MAP STANDARD PATH: <site>/<area>/<line>/<machine>/<group>/<signal>. Try the last two parts, then the last one. */
  $key2 := $n >= 2 ? $parts[$n - 2] & "/" & $parts[$n - 1] : "";
  $key1 := $n >= 1 ? $parts[$n - 1] : "";
  $sig2 := $lookup($SIGNALS, $key2);
  $signal := $exists($sig2) ? $sig2 : $lookup($SIGNALS, $key1);
  $full := $n > 0 ? $join($parts, "/") : "";
  $suffix := $exists($sig2) ? $key2 : $key1;
  $edgePath := $substring($full, 0, $length($full) - $length($suffix) - 1);

  /* Values arrive as strings: counts and codes become numbers, states and modes stay text. */
  $exists($signal) and $length($edgePath) > 0 ? {
    "edgePath": $edgePath,
    "signal": $signal,
    "value": $signal in $NUMERIC ? $number(value) : value,
    "timestamp": $now(),
    "source": "EDGE",
    "derived": false,
    "rolloverAt": $signal in ["GOOD_COUNT", "REJECT_COUNT"] ? 2147483648 : null
  } : null
)
""")

build("mesDevCourseEdgeStandardNormalizer", "Edge 01 - Standard Signal Normalizer", "Edge",
      "Turns OPC UA and MQTT events from golden standard machines into standard signal envelopes and publishes them.",
      [
          N("src", "Standard Machine Events", "deviceSubscription",
            "Select the M1 and M2 subscriptions here; a node with no subscription selected never fires. Name each subscription with the tag's standard path, such as demo.plant1.line1.m2.Count.Good: the event carries only that id (at the end of its topic) and the value, as a string.",
            nextNodes=["norm"]),
          N("norm", "Normalize To Standard Signal", "transform",
            "Reads the standard path from the subscription id at the end of the event topic and maps it to a signal name. Returns null for anything that isn't a standard signal.",
            transform=NORMALIZE, nextNodes=["pub"]),
          N("pub", "Publish Standard Signal", "publish",
            "Every machine, standard or mapped, lands on this one topic.", topicId=STD_TOPIC,
            bulkPublishing=False, nextNodes=[]),
      ], "solution/flows/edge", lab="Lab 5")

MAPPER = jsonata(r"""
/* Brownfield mapper for Machine 3 (Lab 6).
   Machine 3 runs on an existing ControlLogix programmed for the HMI, not for an MES
   (the Fuuz ControlLogix simulator, preset ab-1756-l83e). Compared with the line standard it has:
     - an integer state, Line_State: 0 Stopped, 1 Running, 2 Idle, 3 Starved, 4 Blocked, 5 Faulted
     - the OEM's own alarm numbers in AlarmCode (first-out) and Line_FaultCode, not the plant's fault table
     - DINT counters Line_GoodCount and Line_RejectCount (wrap at 2^31, drop to zero when someone resets them)
     - HMI_Mode 1 Auto, 2 Manual, 3 Maintenance, and no order context tags or MES handshakes
   Each event carries one tag: the tag name is the last part of the subscription id in the topic,
   and the value is a string. This turns each tag change into zero or more golden standard signals. */
(
  $raw := $state.context.raw;
  $wc := $state.context.workCenter;
  $prev := $type($wc.mapperState) = "object" ? $wc.mapperState : {};
  $ts := $now();
  $tag := $lowercase($split($substringAfter($raw.topic, ".tagValues."), ".")[-1]);
  $val := $number($raw.value);
  $DINT := 2147483648;

  /* The OEM alarm numbers, translated to this plant's fault table (ReasonCode.faultCode).
     Alarms not listed (label low, reject bin full, battery low) are warnings: the line keeps running. */
  $FAULT_MAP := { "1": 4, "2": 8, "101": 7, "120": 1, "204": 5, "210": 2, "420": 9 };
  $STATE_MAP := { "0": "STOPPED", "1": "EXECUTE", "2": "IDLE", "3": "SUSPENDED", "4": "SUSPENDED", "5": "HELD" };
  $MODE_MAP := { "1": "PRODUCTION", "2": "MANUAL", "3": "MAINTENANCE" };

  /* 1. Merge this tag into the last known image of the PLC. State and mode stay unknown until their
     tags report: the PLC sends them only on change, so after a deploy the first event may be a count. */
  $image := $merge([
    { "alarmCode": 0, "faultCode": 0 },
    $type($prev.image) = "object" ? $prev.image : {},
    $tag = "line_state" ? { "state": $val } :
    $tag = "alarmcode" ? { "alarmCode": $val } :
    $tag = "line_faultcode" ? { "faultCode": $val } :
    $tag = "hmi_mode" ? { "mode": $val } : {}
  ]);
  $base := { "edgePath": $wc.edgePath, "timestamp": $ts, "source": "EDGE", "derived": true };

  /* Counters pass straight through; the handler does rollover and reset-safe deltas for every machine.
     Anything else (motors, conveyors, recipe, HMI buttons) isn't part of the standard: ignore it. */
  $counts := $tag = "line_goodcount" ? [$merge([$base, { "signal": "GOOD_COUNT", "value": $val, "rolloverAt": $DINT }])] :
             $tag = "line_rejectcount" ? [$merge([$base, { "signal": "REJECT_COUNT", "value": $val, "rolloverAt": $DINT }])] : [];

  /* 2. First-out fault: AlarmCode wins, then Line_FaultCode. Translate to the plant's code. */
  $oem := $image.alarmCode != 0 ? $image.alarmCode : $image.faultCode;
  $plcState := $exists($image.state) ? $image.state : 1;
  $stopping := $plcState = 5 or $oem in [1, 2, 420];
  $plantFault := $lookup($FAULT_MAP, $string($oem));
  $faultCode := $oem != 0 and ($stopping or $plcState != 1) and $exists($plantFault) ? $plantFault : 0;

  /* 3. Derive the standard state: an e-stop is ABORTED whatever Line_State says. */
  $stateKnown := $exists($image.state) or $oem = 1;
  $mappedState := $lookup($STATE_MAP, $string($image.state));
  $stdState := $oem = 1 ? "ABORTED" : ($exists($mappedState) ? $mappedState : "STOPPED");
  $mappedMode := $lookup($MODE_MAP, $string($image.mode));
  $mode := $exists($mappedMode) ? $mappedMode : "PRODUCTION";
  $prevFault := $exists($prev.faultCode) ? $prev.faultCode : 0;

  $signals := $append($append($append($counts,
    $faultCode != $prevFault ? [$merge([$base, { "signal": "FAULT", "value": $faultCode, "oemCode": $oem }])] : []),
    $stateKnown and ($not($exists($prev.state)) or $stdState != $prev.state) ? [$merge([$base, { "signal": "STATE", "value": $stdState, "faultCode": $faultCode }])] : []),
    $exists($image.mode) and ($not($exists($prev.mode)) or $mode != $prev.mode) ? [$merge([$base, { "signal": "MODE", "value": $mode }])] : []);

  {
    "signals": $signals,
    "mapperState": $merge([
      { "image": $image, "faultCode": $faultCode, "updatedAt": $ts },
      $stateKnown ? { "state": $stdState } : {},
      $exists($image.mode) ? { "mode": $mode } : {}
    ])
  }
)
""")

build("mesDevCourseEdgeBrownfieldMapper", "Edge 02 - Brownfield Mapper (Machine 3)", "Edge",
      "Maps Machine 3's ControlLogix tags (the Fuuz ControlLogix simulator) onto the golden standard and publishes standard signals.",
      [
          N("src", "Machine 3 ControlLogix Tags", "deviceSubscription",
            "Pick the simsLogixL83e device (EtherNet/IP) from the simulator's package, with Line_State, Line_GoodCount, Line_RejectCount, Line_FaultCode, AlarmCode and HMI_Mode subscribed. Each event carries one tag: its subscription id ends in the tag name, and the value is a string. Select the subscriptions here; a node with none selected never fires.", nextNodes=["ctx"]),
          N("ctx", "Keep Raw Event", "setContext", "", transform="{ \"raw\": $ }", nextNodes=["lock"]),
          N("lock", "Lock Machine 3", "mutexLock",
            "Raw events arrive in bursts; the lock keeps the raw image consistent.",
            resourceIdTransform="\"demo/plant1/line1/m3\"", lockTTLms=30000, lockRetries=10,
            throwErrorWhenLockNotAcquired=False, nextNodes=["getwc"]),
          N("getwc", "Get Machine 3", "query", "",
            api="application",
            query="query ($path: String!) { workCenter(where: { edgePath: { _eq: $path } }, first: 1) { edges { node { id edgePath mapperState } } } }",
            variablesTransform="{ \"path\": \"demo/plant1/line1/m3\" }", nextNodes=["wcctx"]),
          N("wcctx", "Keep Work Center", "mergeContext", "",
            transform="{ \"workCenter\": workCenter.edges[0].node }", nextNodes=["map"]),
          N("map", "Map To Standard", "transform",
            "State translation, the OEM-to-plant fault table and counter pass-through all happen here, in JSONata.",
            transform=MAPPER, nextNodes=["outctx"]),
          N("outctx", "Keep Signals", "mergeContext", "", transform="{ \"signals\": signals }",
            nextNodes=["save"]),
          N("save", "Save Mapper State", "mutate", "",
            api="Application",
            mutation="mutation ($payload: [WorkCenterUpdatePayloadInput!]!) { updateWorkCenter(payload: $payload) { id } }",
            variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.workCenter.id }, \"update\": { \"mapperState\": mapperState } }] }",
            nextNodes=["unlock"]),
          N("unlock", "Unlock Machine 3", "mutexUnlock", "", nextNodes=["emit"]),
          N("emit", "Signals To Publish", "transform", "",
            transform="$count($state.context.signals) > 0 ? $state.context.signals : null", nextNodes=["pub"]),
          N("pub", "Publish Standard Signals", "publish",
            "Bulk publishing sends each signal as its own message, exactly like a standard machine.",
            topicId=STD_TOPIC, bulkPublishing=True, nextNodes=[]),
      ], "solution/flows/edge", lab="Lab 6")

CHECKWEIGHER = jsonata(r"""
/* Vendor checkweigher mapper for Machine 4 (Lab 6b).
   The checkweigher publishes its own JSON over MQTT and follows none of the line standard:
     vendor/cw01/result  {"seq": 1842, "wt": 12.43, "res": "OK", "cnt_ok": 1790, "cnt_rej": 52, "st": "RUN"}
     vendor/cw01/status  {"st": "RUN", "aw": 0} or {"st": "STOP", "aw": 5}
   There are no timestamps, so every signal is stamped with the gateway's time when it arrives.
   Its alarms are packed as bits in one word, aw. Its counters restart from zero when it restarts;
   the handler treats that drop as a reset. */
(
  /* READ EVENT: an MQTT subscription event's value holds the broker topic, the payload as Base64 in
     message, and, with the subscription's payload encoding set to json, the parsed payload in parsedValue. */
  $v := value;
  $msg := $type($v.parsedValue) = "object" ? $v.parsedValue :
          $type($v.parsedValue) = "string" ? $eval($v.parsedValue) :
          $type($v.message) = "string" ? $eval($base64decode($v.message)) : null;

  /* The alarm word, decoded in priority order: a bit word has no first-out of its own.
     JSONata has no bitwise operators: bit b of a word is floor(word / 2^b) mod 2. */
  $ALARM_BITS := [
    { "bit": 3, "fault": 4 },   /* skid e-stop       -> ESTOP */
    { "bit": 1, "fault": 5 },   /* load cell fault   -> SENSOR */
    { "bit": 0, "fault": 1 },   /* belt jam          -> JAM */
    { "bit": 2, "fault": 2 }    /* reject flap air   -> LOWAIR */
  ];
  $aw := $exists($msg.aw) ? $number($msg.aw) : 0;
  $first := $ALARM_BITS[$floor($aw / $power(2, bit)) % 2 = 1][0];
  $fault := $exists($first) ? $first.fault : 0;

  $base := { "edgePath": "demo/plant1/line1/m4", "timestamp": $now(), "source": "EDGE", "derived": true };

  $signals := $type($msg) = "object" ? $append($append(
    $exists($msg.cnt_ok) ? [
      $merge([$base, { "signal": "GOOD_COUNT", "value": $number($msg.cnt_ok), "rolloverAt": null }]),
      $merge([$base, { "signal": "REJECT_COUNT", "value": $number($msg.cnt_rej), "rolloverAt": null }])
    ] : [],
    /* Status messages carry the alarm word: publish the fault code (0 when clear) from those only. */
    $exists($msg.aw) ? [$merge([$base, { "signal": "FAULT", "value": $fault, "oemCode": $aw }])] : []),
    $exists($msg.st) ? [$merge([$base, {
      "signal": "STATE",
      "value": $fault = 4 ? "ABORTED" : $msg.st = "RUN" ? "EXECUTE" : $fault != 0 ? "HELD" : "STOPPED",
      "faultCode": $fault
    }])] : []) : [];

  $count($signals) > 0 ? $signals : null
)
""")

build("mesDevCourseEdgeCheckweigherMapper", "Edge 04 - Vendor Checkweigher Mapper (Machine 4)", "Edge",
      "Maps the vendor checkweigher's own MQTT JSON onto the golden standard, stamped with gateway time, and publishes standard signals.",
      [
          N("src", "Checkweigher Messages", "deviceSubscription",
            "An MQTT client device on the lab broker with one subscription to vendor/cw01/#, payload encoding json. Select that subscription here: a node with no subscription selected never fires.",
            nextNodes=["map"]),
          N("map", "Map To Standard", "transform",
            "Parses the vendor payload, stamps gateway time and translates counts, run state and alarms, in JSONata. Returns null when there is nothing to publish.",
            transform=CHECKWEIGHER, nextNodes=["pub"]),
          N("pub", "Publish Standard Signals", "publish",
            "Bulk publishing sends each signal as its own message, exactly like a standard machine.",
            topicId=STD_TOPIC, bulkPublishing=True, nextNodes=[]),
      ], "solution/flows/edge", lab="Lab 6b")

HANDLER = jsonata(r"""
/* Standard Signal Handler (Labs 5 to 7). The only flow that writes machine data into the MES.
   It sees golden standard signals only, so it never needs to know whether a machine is STANDARD or MAPPED.
   Returns { kind, ... } for the switch that follows, or null for an unknown edgePath or an unchanged state. */
(
  $sig := $state.context.signal;
  $wc := workCenter.edges[0].node;
  $order := (workOrder.edges.node)[areaId = $wc.areaId][0];
  $st := $merge([{ "counts": {} }, $type($wc.edgeState) = "object" ? $wc.edgeState : {}]);

  /* Reset- and rollover-safe delta for any counter. */
  $delta := function($last, $value, $rolloverAt) {(
    $not($exists($last)) ? 0 :                                     /* first value seen: baseline only */
    $value >= $last ? $value - $last :
    $exists($rolloverAt) and $last > $rolloverAt * 0.9 ? $rolloverAt - $last + $value :   /* wrapped */
    $value                                                          /* counter was reset (shift change) */
  )};

  $not($exists($wc)) ? null :   /* unknown edgePath: add the work center or fix its edgePath */

  $sig.signal in ["GOOD_COUNT", "REJECT_COUNT"] ? (
    $v := $number($sig.value);
    $d := $delta($lookup($st.counts, $sig.signal), $v, $sig.rolloverAt);
    $good := $sig.signal = "GOOD_COUNT" ? $d : 0;
    $scrap := $sig.signal = "REJECT_COUNT" ? $d : 0;
    $g := $order.goodQuantity + $good;
    $s := $order.scrapQuantity + $scrap;
    {
      "kind": "COUNT",
      "workCenter": { "id": $wc.id, "edgeState": $merge([$st, { "counts": $merge([$st.counts, { $sig.signal: $v }]) }]) },
      "record": $d > 0 ? {
        "workCenterId": $wc.id, "workOrderId": $exists($order) ? $order.id : null, "timestamp": $sig.timestamp,
        "goodCount": $good, "scrapCount": $scrap, "source": $sig.source
      } : null,
      /* Only the constraint machine's output counts toward the order. */
      "order": $d > 0 and $exists($order) and $wc.isConstraint ? $merge([
        { "id": $order.id, "goodQuantity": $g, "scrapQuantity": $s },
        $g >= $order.plannedQuantity ? { "status": "COMPLETE" } : {}
      ]) : null
    }
  ) :

  $sig.signal = "STATE" ? (
    $exists($st.lastState) and $st.lastState = $sig.value ? null : {   /* no change */
      "kind": "STATE",
      "workCenter": { "id": $wc.id, "edgeState": $merge([$st, { "lastState": $sig.value }]) },
      "event": {
        "workCenterId": $wc.id, "timestamp": $sig.timestamp, "state": $sig.value,
        "previousState": $exists($st.lastState) ? $st.lastState : null,
        "faultCode": $sig.faultCode ? $sig.faultCode : ($st.lastFault ? $st.lastFault : null),
        "derived": $sig.derived = true
      }
    }
  ) :

  $sig.signal = "FAULT" ? {
    "kind": "STATE_ONLY",
    "workCenter": { "id": $wc.id, "edgeState": $merge([$st, { "lastFault": $number($sig.value) != 0 ? $number($sig.value) : null }]) }
  } :

  { "kind": "IGNORE" }   /* HEARTBEAT, MODE, ORDER_ACK: see the debugging clinic */
)
""")

build("mesDevCourseEdgeStandardSignalHandler", "Edge 03 - Standard Signal Handler", "Edge",
      "Writes golden standard signals into the MES: production records, work order counts and machine state events.",
      [
          N("src", "Standard Signals", "topic", "Fed by Edge 01 and Edge 02.", topicName=STD_TOPIC,
            nextNodes=["ctx"]),
          N("ctx", "Keep Signal", "setContext", "", transform="{ \"signal\": $ }", nextNodes=["lock"]),
          N("lock", "Lock Work Center", "mutexLock",
            "One message per work center at a time so counter deltas never double count.",
            resourceIdTransform="edgePath", lockTTLms=30000, lockRetries=10,
            throwErrorWhenLockNotAcquired=False, nextNodes=["try"]),
          N("try", "Try", "tryCatch", "", tryNextNodes=["q"], catchNextNodes=["err"]),
          N("q", "Get Work Center And Running Orders", "query", "",
            api="application",
            query=("query ($path: String!) {\n"
                   "  workCenter(where: { edgePath: { _eq: $path } }, first: 1) { edges { node { id areaId isConstraint edgeState } } }\n"
                   "  workOrder(where: { status: { _eq: \"RUNNING\" } }, first: 50) { edges { node { id areaId plannedQuantity goodQuantity scrapQuantity } } }\n"
                   "}"),
            variablesTransform="{ \"path\": $state.context.signal.edgePath }", nextNodes=["decide"]),
          N("decide", "Decide What To Write", "transform", "Counter deltas, state changes and fault codes, in JSONata.", transform=HANDLER,
            nextNodes=["route"]),
          N("route", "Route By Kind", "switch", "",
            branches=[
                {"name": "Count", "transform": "kind = \"COUNT\"", "nextNodes": ["wcount"]},
                {"name": "State", "transform": "kind = \"STATE\"", "nextNodes": ["wstate"]},
                {"name": "State only", "transform": "kind = \"STATE_ONLY\"", "nextNodes": ["wwc"]},
                {"name": "Ignore", "transform": "true", "nextNodes": ["unlock"]},
            ]),
          N("wcount", "Write Count", "mutate", "Empty arrays are skipped when there is nothing to write.",
            api="Application",
            mutation=("mutation ($rec: [ProductionRecordCreatePayloadInput!]!, $wo: [WorkOrderUpdatePayloadInput!]!, $wc: [WorkCenterUpdatePayloadInput!]!) {\n"
                      "  createProductionRecord(payload: $rec) { id }\n"
                      "  updateWorkOrder(payload: $wo) { id }\n"
                      "  updateWorkCenter(payload: $wc) { id }\n"
                      "}"),
            variablesTransform=("{\n"
                                "  \"rec\": record ? [{ \"create\": record }] : [],\n"
                                "  \"wo\": order ? [{ \"where\": { \"id\": order.id }, \"update\": order ~> $sift(function($v, $k) { $k != \"id\" }) }] : [],\n"
                                "  \"wc\": [{ \"where\": { \"id\": workCenter.id }, \"update\": { \"edgeState\": workCenter.edgeState } }]\n"
                                "}"),
            nextNodes=["unlock"]),
          N("wstate", "Write State Event", "mutate", "Edge 03 creates the event; the downtime Document flow reacts to it.",
            api="Application",
            mutation=("mutation ($ev: [MachineStateEventCreatePayloadInput!]!, $wc: [WorkCenterUpdatePayloadInput!]!) {\n"
                      "  createMachineStateEvent(payload: $ev) { id }\n"
                      "  updateWorkCenter(payload: $wc) { id }\n"
                      "}"),
            variablesTransform=("{ \"ev\": [{ \"create\": event }],\n"
                                "  \"wc\": [{ \"where\": { \"id\": workCenter.id }, \"update\": { \"edgeState\": workCenter.edgeState } }] }"),
            nextNodes=["unlock"]),
          N("wwc", "Write Edge State", "mutate", "",
            api="Application",
            mutation="mutation ($wc: [WorkCenterUpdatePayloadInput!]!) { updateWorkCenter(payload: $wc) { id } }",
            variablesTransform="{ \"wc\": [{ \"where\": { \"id\": workCenter.id }, \"update\": { \"edgeState\": workCenter.edgeState } }] }",
            nextNodes=["unlock"]),
          N("err", "Log Handler Error", "log", "",
            messageTransform="\"Signal handler failed for \" & $state.context.signal.edgePath & \": \" & $state.lastError.message",
            level="Error", includeContext=True, includePayload=False, nextNodes=["unlock"]),
          N("unlock", "Unlock Work Center", "mutexUnlock", "", nextNodes=[]),
      ], "solution/flows/edge", lab="Labs 5 to 7")

# =====================================================================================
# DOCUMENT FLOWS (react to data changes on the backend)
# =====================================================================================

DOWNTIME_JS = js(r"""
// Downtime Tracker (Lab 7). Opens a downtime event when a machine leaves EXECUTE, closes it when it returns.
const ev = $state.context.event;
const open = ($.downtimeEvent.edges || []).map(e => e.node)[0] || null;
const wc = $.workCenter.edges[0].node;
const order = ($.workOrder.edges || []).map(e => e.node).find(o => o.areaId === wc.areaId) || null;
const reasons = ($.reasonCode.edges || []).map(e => e.node);
const byFault = reasons.find(r => ev.faultCode && r.faultCode === ev.faultCode);
const changeover = reasons.find(r => r.code === 'CHANGEOVER');

if (ev.state === 'EXECUTE') {
  return open ? { action: 'CLOSE', where: { id: open.id }, update: { endTime: ev.timestamp } } : { action: 'NONE' };
}
if (open) {
  // Already down. Fill in the reason if the PLC now reports one and nobody set it yet.
  return !open.reasonCodeId && byFault
    ? { action: 'REASON', where: { id: open.id }, update: { reasonCodeId: byFault.id, faultCode: ev.faultCode } }
    : { action: 'NONE' };
}
const reason = ev.state === 'CHANGEOVER' ? changeover : byFault;
return { action: 'OPEN', create: {
  workCenterId: ev.workCenterId, workOrderId: order ? order.id : null, startTime: ev.timestamp,
  faultCode: ev.faultCode || null, reasonCodeId: reason ? reason.id : null } };
""")

build("mesDevCourseDocDowntimeTracker", "Document 01 - Downtime Tracker", "Document",
      "Opens and closes downtime events from machine state events and assigns reasons from PLC fault codes.",
      [
          N("src", "Machine State Created", "dataChanges", "", api="Application", type="MachineStateEvent",
            operations=["Create"], nextNodes=["ctx"]),
          N("ctx", "Keep Event", "setContext", "", transform="{ \"event\": value.after }", nextNodes=["q"]),
          N("q", "Get Open Downtime, Reasons And Order", "query", "",
            api="application",
            query=("query ($wc: ID!) {\n"
                   "  downtimeEvent(where: { workCenterId: { _eq: $wc }, endTime: { _isNull: true } }, orderBy: [{ field: startTime, direction: desc }], first: 1) { edges { node { id reasonCodeId } } }\n"
                   "  workCenter(where: { id: { _eq: $wc } }, first: 1) { edges { node { id areaId } } }\n"
                   "  workOrder(where: { status: { _eq: \"RUNNING\" } }, first: 50) { edges { node { id areaId } } }\n"
                   "  reasonCode(where: { category: { _eq: \"DOWNTIME\" }, active: { _eq: true } }, first: 200) { edges { node { id code faultCode } } }\n"
                   "}"),
            variablesTransform="{ \"wc\": $state.context.event.workCenterId }", nextNodes=["decide"]),
          N("decide", "Decide Downtime Action", "javascriptTransform", "", transform=DOWNTIME_JS,
            nextNodes=["route"]),
          N("route", "Route By Action", "switch", "",
            branches=[
                {"name": "Open", "transform": "action = \"OPEN\"", "nextNodes": ["create"]},
                {"name": "Close or reason", "transform": "action in [\"CLOSE\", \"REASON\"]", "nextNodes": ["update"]},
                {"name": "Nothing", "transform": "true", "nextNodes": []},
            ]),
          N("create", "Open Downtime", "mutate", "",
            api="Application",
            mutation="mutation ($payload: [DowntimeEventCreatePayloadInput!]!) { createDowntimeEvent(payload: $payload) { id } }",
            variablesTransform="{ \"payload\": [{ \"create\": create }] }", nextNodes=[]),
          N("update", "Update Downtime", "mutate", "The model trigger computes durationSeconds on close.",
            api="Application",
            mutation="mutation ($payload: [DowntimeEventUpdatePayloadInput!]!) { updateDowntimeEvent(payload: $payload) { id } }",
            variablesTransform="{ \"payload\": [{ \"where\": where, \"update\": update }] }", nextNodes=[]),
      ], "solution/flows/document", lab="Lab 7")

build("mesDevCourseDocOrderDownload", "Document 02 - Order Download Handshake", "Document",
      "When a work order starts, writes order context to the constraint machine (golden standard G7 and G8).",
      [
          N("src", "Work Order Updated", "dataChanges", "", api="Application", type="WorkOrder",
            operations=["Update"], nextNodes=["gate"]),
          N("gate", "Just Started?", "when", "",
            transform="value.after.status = \"RUNNING\" and value.before.status != \"RUNNING\"", nextNodes=["ctx"]),
          N("ctx", "Keep Order", "setContext", "", transform="{ \"order\": value.after }", nextNodes=["q"]),
          N("q", "Get Constraint Machine And Product", "query", "",
            api="application",
            query=("query ($area: ID!, $product: ID!) {\n"
                   "  workCenter(where: { areaId: { _eq: $area }, isConstraint: { _eq: true } }, first: 1) { edges { node { id deviceId integrationProfile } } }\n"
                   "  product(where: { id: { _eq: $product } }, first: 1) { edges { node { code idealCycleTimeSeconds } } }\n"
                   "}"),
            variablesTransform="{ \"area\": $state.context.order.areaId, \"product\": $state.context.order.productId }",
            nextNodes=["can"]),
          N("can", "Machine Can Take Orders?", "ifElse",
            "MAPPED machines have no order tags; the MES keeps the context instead.",
            transform="workCenter.edges[0].node.integrationProfile = \"STANDARD\" and $exists(workCenter.edges[0].node.deviceId)",
            onTrueNextNodes=["write"], onFalseNextNodes=["skip"]),
          N("write", "Write Order Context", "executeDeviceFunction V2",
            "Uses the writeOrderContext function defined on the device in Course 1 module P7.",
            deviceIdTransform="workCenter.edges[0].node.deviceId",
            functionIdTransform="\"writeOrderContext\"",
            requestTransform={"orderNumber": "$string($state.context.order.number)",
                              "productCode": "product.edges[0].node.code",
                              "idealCycleTimeSeconds": "product.edges[0].node.idealCycleTimeSeconds",
                              "orderRequest": "true"},
            functionTimeoutSecondsTransform="10", nextNodes=["ok"]),
          N("ok", "Log Download", "log", "",
            messageTransform="\"Order \" & $state.context.order.number & \" downloaded\"", level="Info",
            includeContext=False, includePayload=True, nextNodes=[]),
          N("skip", "Log Skipped", "log", "",
            messageTransform="\"Order \" & $state.context.order.number & \" kept in MES only (machine is MAPPED)\"",
            level="Info", includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/flows/document", lab="Lab 5")

# =====================================================================================
# SYSTEM FLOWS (scheduled)
# =====================================================================================

SHIFT_WINDOWS_JS = js(r"""
// Find shifts that ended within the last `lookbackMinutes`, in each site's own time zone.
const lookbackMinutes = 65;
const now = Date.now();
function localParts(ms, tz) {
  const f = new Intl.DateTimeFormat('en-CA', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: '2-digit',
    day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' });
  const p = Object.fromEntries(f.formatToParts(new Date(ms)).map(x => [x.type, x.value]));
  return p;
}
function tzOffsetMs(ms, tz) {
  const p = localParts(ms, tz);
  const asUtc = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second);
  return asUtc - Math.floor(ms / 1000) * 1000;
}
function localToUtc(dateStr, timeStr, tz) {
  const [y, m, d] = dateStr.split('-').map(Number);
  const [hh, mm, ss] = timeStr.split(':').map(Number);
  const guess = Date.UTC(y, m - 1, d, hh, mm, ss || 0);
  return guess - tzOffsetMs(guess, tz);
}
const windows = [];
for (const s of $.shift.edges.map(e => e.node)) {
  const tz = s.site.timeZone;
  for (const back of [0, 1]) {  // today and yesterday (overnight shifts)
    const p = localParts(now - back * 86400000, tz);
    const date = `${p.year}-${p.month}-${p.day}`;
    const start = localToUtc(date, s.startTime, tz);
    let end = localToUtc(date, s.endTime, tz);
    if (end <= start) end += 86400000;
    if (end <= now && end > now - lookbackMinutes * 60000) {
      windows.push({ shiftId: s.id, siteId: s.siteId, shiftDate: date, windowStart: new Date(start).toISOString(),
        windowEnd: new Date(end).toISOString(), plannedBreakMinutes: s.plannedBreakMinutes });
    }
  }
}
return windows;
""")

OEE_JS = js(r"""
// OEE per work center per shift window (Lab 8). ISO 22400 style definitions:
//   planned production time = window - planned breaks - planned downtime
//   run time               = planned production time - unplanned downtime
//   availability = run time / planned production time
//   performance  = (sum of ideal cycle time x units) / run time
//   quality      = good / (good + scrap)
const windows = $state.context.windows;
const wcs = $.workCenter.edges.map(e => e.node);
const recs = $.productionRecord.edges.map(e => e.node);
const downs = $.downtimeEvent.edges.map(e => e.node);
const clip = (a, b, s, e) => Math.max(0, Math.min(b, e) - Math.max(a, s));
const results = [];
for (const w of windows) {
  const ws = Date.parse(w.windowStart), we = Date.parse(w.windowEnd);
  for (const wc of wcs.filter(x => x.area.siteId === w.siteId)) {
    let planned = 0, unplanned = 0;
    for (const d of downs.filter(x => x.workCenterId === wc.id)) {
      const ds = Date.parse(d.startTime), de = d.endTime ? Date.parse(d.endTime) : we;
      const secs = clip(ds, de, ws, we) / 1000;
      if (d.reasonCode && d.reasonCode.planned) planned += secs; else unplanned += secs;
    }
    const mine = recs.filter(r => r.workCenterId === wc.id && Date.parse(r.timestamp) >= ws && Date.parse(r.timestamp) < we);
    const good = mine.reduce((t, r) => t + r.goodCount, 0);
    const scrap = mine.reduce((t, r) => t + r.scrapCount, 0);
    const idealSecs = mine.reduce((t, r) => {
      const ict = (r.workOrder && r.workOrder.product && r.workOrder.product.idealCycleTimeSeconds) || wc.idealCycleTimeSeconds || 0;
      return t + ict * (r.goodCount + r.scrapCount);
    }, 0);
    const ppt = Math.max(0, (we - ws) / 1000 - w.plannedBreakMinutes * 60 - planned);
    const run = Math.max(0, ppt - unplanned);
    const total = good + scrap;
    const availability = ppt > 0 ? run / ppt : 0;
    const performance = run > 0 ? Math.min(1, idealSecs / run) : 0;
    const quality = total > 0 ? good / total : 0;
    results.push({
      id: `${wc.id}_${w.shiftId}_${w.shiftDate}`,
      workCenterId: wc.id, shiftId: w.shiftId, shiftDate: w.shiftDate,
      windowStart: w.windowStart, windowEnd: w.windowEnd,
      plannedProductionSeconds: ppt, downtimeSeconds: unplanned, goodCount: good, scrapCount: scrap,
      idealCycleTimeSeconds: total > 0 ? idealSecs / total : (wc.idealCycleTimeSeconds || 0),
      availability, performance, quality, oee: availability * performance * quality
    });
  }
}
return results;
""")

SHIFT_QUERY = ("query { shift(where: { active: { _eq: true } }, first: 200) { edges { node { id siteId startTime endTime plannedBreakMinutes site { timeZone } } } } }")

build("mesDevCourseSysOeeShiftRollup", "System 01 - OEE Shift Rollup", "System",
      "Every hour, computes OEE for each work center for any shift that just ended and upserts OeeShiftResult.",
      [
          N("src", "Hourly At 5 Past", "schedule", "Configure the schedule as hourly at minute 5.", nextNodes=["shifts"]),
          N("shifts", "Get Shifts", "query", "", api="application", query=SHIFT_QUERY,
            variablesTransform="{}", nextNodes=["win"]),
          N("win", "Shift Windows That Just Ended", "javascriptTransform", "", transform=SHIFT_WINDOWS_JS,
            nextNodes=["any"]),
          N("any", "Any Windows?", "when", "", transform="$count($) > 0", nextNodes=["ctx"]),
          N("ctx", "Keep Windows", "setContext", "", transform="{ \"windows\": $ }", nextNodes=["data"]),
          N("data", "Get Counts And Downtime", "query", "",
            api="application",
            query=("query ($from: DateTime!, $to: DateTime!) {\n"
                   "  workCenter(where: { active: { _eq: true } }, first: 500) { edges { node { id idealCycleTimeSeconds area { siteId } } } }\n"
                   "  productionRecord(where: { timestamp: { _gte: $from, _lt: $to } }, first: 10000) { edges { node { workCenterId timestamp goodCount scrapCount workOrder { product { idealCycleTimeSeconds } } } } }\n"
                   "  downtimeEvent(where: { startTime: { _lt: $to } }, first: 10000) { edges { node { workCenterId startTime endTime reasonCode { planned } } } }\n"
                   "}"),
            variablesTransform="{ \"from\": $min($.windowStart), \"to\": $max($.windowEnd) }",
            nextNodes=["oee"]),
          N("oee", "Compute OEE", "javascriptTransform",
            "Downtime that started before the window is clipped to it. Students: try changing this to an aggregate.",
            transform=OEE_JS, nextNodes=["save"]),
          N("save", "Upsert OEE Results", "mutate", "The id is work center + shift + date, so reruns overwrite.",
            api="Application",
            mutation="mutation ($payload: [OeeShiftResultUpsertPayloadInput!]!) { upsertOeeShiftResult(payload: $payload) { id oee } }",
            variablesTransform="{ \"payload\": [$.{ \"where\": { \"id\": id }, \"create\": $, \"update\": $sift($, function($v, $k) { $k != \"id\" }) }] }",
            nextNodes=[]),
      ], "solution/flows/system", lab="Lab 8")

# =====================================================================================
# INTEGRATION FLOWS (mock ERP, Lab 9)
# =====================================================================================

build("mesDevCourseIntErpPullOrders", "Integration 01 - ERP Work Order Pull", "Integration",
      "Every 5 minutes, pulls released orders from the mock ERP and creates any the MES does not have yet.",
      [
          N("src", "Every 5 Minutes", "schedule", "", nextNodes=["try"]),
          N("try", "Try", "tryCatch", "", tryNextNodes=["get"], catchNextNodes=["err"]),
          N("get", "Get Released Orders", "http", "Connection MockERP points at the mock-erp service.",
            connectionName="MockERP", httpMethod="get", httpPathTransform="\"/workorders?status=RELEASED\"",
            httpHeadersTransform="{ \"Accept\": \"application/json\" }", returnErrors=False, nextNodes=["ctx"]),
          N("ctx", "Keep ERP Orders", "setContext", "", transform="{ \"erp\": $type($.data) = \"array\" ? $.data : $ }",
            nextNodes=["q"]),
          N("q", "Get Existing Orders And Master Data", "query", "",
            api="application",
            query=("query ($ext: [String!]!, $products: [String!]!) {\n"
                   "  workOrder(where: { externalId: { _in: $ext } }, first: 1000) { edges { node { externalId } } }\n"
                   "  product(where: { code: { _in: $products } }, first: 1000) { edges { node { id code } } }\n"
                   "  area(first: 100) { edges { node { id code siteId } } }\n"
                   "}"),
            variablesTransform="{ \"ext\": [$state.context.erp.orderNumber], \"products\": [$state.context.erp.itemCode] }",
            nextNodes=["map"]),
          N("map", "Map New Orders", "transform",
            "The mapping students write by hand in Lab 9: ERP field names on the left, MES on the right.",
            transform=("(\n"
                       "  $have := workOrder.edges.node.externalId;\n"
                       "  $prod := product.edges.node;\n"
                       "  $areas := area.edges.node;\n"
                       "  [$state.context.erp[$not(orderNumber in $have)].(\n"
                       "    $o := $;\n"
                       "    $a := $areas[code = $o.lineCode];\n"
                       "    {\n"
                       "      \"create\": {\n"
                       "        \"externalId\": $o.orderNumber,\n"
                       "        \"siteId\": $a.siteId,\n"
                       "        \"areaId\": $a.id,\n"
                       "        \"productId\": $prod[code = $o.itemCode].id,\n"
                       "        \"plannedQuantity\": $o.quantity,\n"
                       "        \"plannedStart\": $o.dueStart,\n"
                       "        \"status\": \"RELEASED\"\n"
                       "      }\n"
                       "    }\n"
                       "  )]\n"
                       ")"),
            nextNodes=["any"]),
          N("any", "Anything New?", "when", "", transform="$count($) > 0", nextNodes=["create"]),
          N("create", "Create Orders", "mutate", "",
            api="Application",
            mutation="mutation ($payload: [WorkOrderCreatePayloadInput!]!) { createWorkOrder(payload: $payload) { id number externalId } }",
            variablesTransform="{ \"payload\": $ }", nextNodes=["log"]),
          N("log", "Log Created", "log", "", messageTransform="$string($count(createWorkOrder)) & \" orders created from ERP\"",
            level="Info", includeContext=False, includePayload=False, nextNodes=[]),
          N("err", "Log ERP Error", "log", "", messageTransform="\"ERP pull failed: \" & $state.lastError.message",
            level="Error", includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/flows/integration", lab="Lab 9")

build("mesDevCourseIntErpPostCompletion", "Integration 02 - ERP Completion Post", "Integration",
      "When an ERP order completes in the MES, posts good and scrap quantities back to the mock ERP.",
      [
          N("src", "Work Order Updated", "dataChanges", "", api="Application", type="WorkOrder",
            operations=["Update"], nextNodes=["gate"]),
          N("gate", "ERP Order Just Completed?", "when", "",
            transform=("value.after.status = \"COMPLETE\" and value.before.status != \"COMPLETE\" "
                       "and $exists(value.after.externalId) and $not($exists(value.after.erpSyncedAt))"),
            nextNodes=["ctx"]),
          N("ctx", "Keep Order", "setContext", "", transform="{ \"order\": value.after }", nextNodes=["try"]),
          N("try", "Try", "tryCatch", "", tryNextNodes=["post"], catchNextNodes=["err"]),
          N("post", "Post Completion", "http", "", connectionName="MockERP", httpMethod="post",
            httpPathTransform="\"/workorders/\" & $state.context.order.externalId & \"/completion\"",
            httpHeadersTransform="{ \"Content-Type\": \"application/json\" }",
            httpDataTransform=("{ \"goodQuantity\": $state.context.order.goodQuantity, "
                               "\"scrapQuantity\": $state.context.order.scrapQuantity, "
                               "\"completedAt\": $state.context.order.actualEnd }"),
            returnErrors=False, nextNodes=["mark"]),
          N("mark", "Mark Synced", "mutate", "",
            api="Application",
            mutation="mutation ($payload: [WorkOrderUpdatePayloadInput!]!) { updateWorkOrder(payload: $payload) { id } }",
            variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.order.id }, \"update\": { \"erpSyncedAt\": $now() } }] }",
            nextNodes=[]),
          N("err", "Log ERP Error", "log", "Not marked synced, so the next completion update retries.",
            messageTransform="\"ERP completion failed for \" & $state.context.order.externalId & \": \" & $state.lastError.message",
            level="Error", includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/flows/integration", lab="Lab 9")

# =====================================================================================
# SCREEN FLOWS (run in the browser from screen actions)
# =====================================================================================

UPD_WO = "mutation ($payload: [WorkOrderUpdatePayloadInput!]!) { updateWorkOrder(payload: $payload) { id status } }"

build("mesDevCourseScreenOperatorActions", "Screen 01 - Operator Station Actions", "Screen",
      "Start, pause and complete orders, report manual scrap and assign downtime reasons from the operator station.",
      [
          N("src", "Request", "request",
            "Called by the operator station buttons with { ACTION, workOrderId, ... }.", nextNodes=["ctx"]),
          N("ctx", "Set Context", "setContext", "", transform="$", nextNodes=["route"]),
          N("route", "Route Action", "switch", "",
            branches=[
                {"name": "Start", "transform": "ACTION = \"start\"", "nextNodes": ["start"]},
                {"name": "Pause", "transform": "ACTION = \"pause\"", "nextNodes": ["pause"]},
                {"name": "Complete", "transform": "ACTION = \"complete\"", "nextNodes": ["confirm"]},
                {"name": "Scrap", "transform": "ACTION = \"scrap\"", "nextNodes": ["scrap"]},
                {"name": "Reason", "transform": "ACTION = \"reason\"", "nextNodes": ["reason"]},
            ]),
          N("start", "Start Order", "mutate", "Edge counts follow the RUNNING order on the line.",
            api="Application", mutation=UPD_WO,
            variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.workOrderId }, \"update\": { \"status\": \"RUNNING\" } }] }",
            nextNodes=["ok"]),
          N("pause", "Pause Order", "mutate", "", api="Application", mutation=UPD_WO,
            variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.workOrderId }, \"update\": { \"status\": \"PAUSED\" } }] }",
            nextNodes=["ok"]),
          N("confirm", "Confirm Complete", "confirm", "",
            titleTransform="\"Complete order\"",
            messageTransform="\"Close the order with the quantities counted so far?\"",
            onConfirmNextNodes=["complete"], onDeclineNextNodes=[]),
          N("complete", "Complete Order", "mutate", "", api="Application", mutation=UPD_WO,
            variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.workOrderId }, \"update\": { \"status\": \"COMPLETE\" } }] }",
            nextNodes=["ok"]),
          N("scrap", "Report Manual Scrap", "mutate", "Manual scrap is recorded but not added to edge counters.",
            api="Application",
            mutation=("mutation ($rec: [ProductionRecordCreatePayloadInput!]!, $wo: [WorkOrderUpdatePayloadInput!]!) {\n"
                      "  createProductionRecord(payload: $rec) { id }\n"
                      "  updateWorkOrder(payload: $wo) { id }\n"
                      "}"),
            variablesTransform=("{\n"
                                "  \"rec\": [{ \"create\": { \"workOrderId\": $state.context.workOrderId, \"workCenterId\": $state.context.workCenterId,\n"
                                "    \"reasonCodeId\": $state.context.reasonCodeId, \"timestamp\": $now(), \"goodCount\": 0,\n"
                                "    \"scrapCount\": $number($state.context.quantity), \"source\": \"MANUAL\" } }],\n"
                                "  \"wo\": [{ \"where\": { \"id\": $state.context.workOrderId },\n"
                                "    \"update\": { \"scrapQuantity\": $state.context.currentScrap + $number($state.context.quantity) } }]\n"
                                "}"),
            nextNodes=["ok"]),
          N("reason", "Assign Downtime Reason", "mutate", "", api="Application",
            mutation="mutation ($payload: [DowntimeEventUpdatePayloadInput!]!) { updateDowntimeEvent(payload: $payload) { id } }",
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.downtimeEventId }, "
                                "\"update\": { \"reasonCodeId\": $state.context.reasonCodeId, \"comment\": $state.context.comment } }] }"),
            nextNodes=["ok"]),
          N("ok", "Done", "snackbar", "", messageTransform="\"Saved\"", variant="success", nextNodes=["refresh"]),
          N("refresh", "Reload Screen", "navigateReload", "", nextNodes=[]),
      ], "solution/flows/screen", lab="Lab 4 and Lab 7")

build("mesDevCourseScreenReleaseOrders", "Screen 02 - Release Work Orders", "Screen",
      "Releases the selected PLANNED work orders from the work order list.",
      [
          N("src", "Request", "request", "Called by the Release button with { ids: [...] }.", nextNodes=["ctx"]),
          N("ctx", "Set Context", "setContext", "", transform="$", nextNodes=["any"]),
          N("any", "Anything Selected?", "ifElse", "", transform="$count(ids) > 0",
            onTrueNextNodes=["confirm"], onFalseNextNodes=["none"]),
          N("none", "Nothing Selected", "snackbar", "", messageTransform="\"Select at least one planned order\"",
            variant="warning", nextNodes=[]),
          N("confirm", "Confirm Release", "confirm", "", titleTransform="\"Release orders\"",
            messageTransform="\"Release \" & $count($state.context.ids) & \" order(s) to the floor?\"",
            onConfirmNextNodes=["q"], onDeclineNextNodes=[]),
          N("q", "Get Planned Orders", "query", "Only PLANNED orders can be released.", api="application",
            query="query ($ids: [ID!]!) { workOrder(where: { id: { _in: $ids }, status: { _eq: \"PLANNED\" } }, first: 500) { edges { node { id } } } }",
            variablesTransform="{ \"ids\": $state.context.ids }", nextNodes=["upd"]),
          N("upd", "Release", "mutate", "", api="Application", mutation=UPD_WO,
            variablesTransform="{ \"payload\": [workOrder.edges.node.{ \"where\": { \"id\": id }, \"update\": { \"status\": \"RELEASED\" } }] }",
            nextNodes=["ok"]),
          N("ok", "Released", "snackbar", "", messageTransform="$string($count(updateWorkOrder)) & \" order(s) released\"",
            variant="success", nextNodes=["refresh"]),
          N("refresh", "Refresh Table", "searchTable", "", elementName="WorkOrderTable", searchTransform="{}",
            nextNodes=[]),
      ], "solution/flows/screen", lab="Lab 3")


OEE_TODAY = '(\n  $r := oeeShiftResult.edges.node;\n  $avg := function($xs) { $count($xs) > 0 ? $average($xs) : 0 };\n  { "oee": $avg($r.oee), "availability": $avg($r.availability), "performance": $avg($r.performance),\n    "quality": $avg($r.quality), "good": $count($r) > 0 ? $sum($r.goodCount) : 0,\n    "scrap": $count($r) > 0 ? $sum($r.scrapCount) : 0 }\n)'

build("mesDevCourseScreenOeeToday", "Screen 03 - OEE Today", "Screen",
      "Averages today's OEE shift results for the dashboard tiles.",
      [
          N("src", "Request", "request", "Called from the OEE dashboard's page load action with $executeFlow.",
            nextNodes=["q"]),
          N("q", "Get Today's Results", "query", "", api="application",
            query="query ($d: Date!) { oeeShiftResult(where: { shiftDate: { _gte: $d } }, first: 2000) { edges { node { availability performance quality oee goodCount scrapCount } } } }",
            variablesTransform="{ \"d\": $substring($now(), 0, 10) }", nextNodes=["avg"]),
          N("avg", "Average", "transform", "", transform=OEE_TODAY, nextNodes=["out"]),
          N("out", "Respond", "response", "", responseTransform="$", nextNodes=[]),
      ], "solution/flows/screen", lab="Lab 8")


# =====================================================================================
# COURSE ADD-ON ON MES CORE (Lab 12): ANDON CALL
# =====================================================================================

ANDON_MOD = "mesDevCourseAndon"
UPD_ANDON = "mutation ($payload: [AndonCallUpdatePayloadInput!]!) { updateAndonCall(payload: $payload) { id status } }"

build("mesDevCourseCoreAndonActions", "Core Ext 01 - Andon Call Actions", "Screen",
      "Raise andon calls from the operator station's call button; acknowledge and resolve them from the andon board.",
      [
          N("src", "Request", "request",
            "Called with { ACTION, workunitId, andonTypeId, comment, userId } or { ACTION, andonCallId, resolutionNote, userId }. Screens pass userId from $metadata.user.id.",
            nextNodes=["ctx"]),
          N("ctx", "Set Context", "setContext", "", transform="$", nextNodes=["route"]),
          N("route", "Route Action", "switch", "",
            branches=[
                {"name": "Raise", "transform": "ACTION = \"raise\"", "nextNodes": ["dup"]},
                {"name": "Acknowledge", "transform": "ACTION = \"acknowledge\"", "nextNodes": ["ack"]},
                {"name": "Resolve", "transform": "ACTION = \"resolve\"", "nextNodes": ["resolve"]},
            ]),
          N("dup", "Already Open?", "query", "One open call per machine and type: pressing twice doesn't page twice.",
            api="application",
            query=("query ($wu: String!, $type: String!) { andonCall(where: { workunitId: { _eq: $wu }, andonTypeId: { _eq: $type }, "
                   "status: { _in: [\"OPEN\", \"ACKNOWLEDGED\"] } }, first: 1) { total } }"),
            variablesTransform="{ \"wu\": $state.context.workunitId, \"type\": $state.context.andonTypeId }",
            nextNodes=["isdup"]),
          N("isdup", "New Call?", "ifElse", "", transform="andonCall.total = 0",
            onTrueNextNodes=["raise"], onFalseNextNodes=["already"]),
          N("already", "Already Called", "snackbar", "", messageTransform="\"Help is already on the way for this call\"",
            variant="info", nextNodes=[]),
          N("raise", "Raise Call", "mutate", "Document flow Core Ext 02 lights the stack light and notifies.",
            api="Application",
            mutation="mutation ($payload: [AndonCallCreatePayloadInput!]!) { createAndonCall(payload: $payload) { id number } }",
            variablesTransform=("{ \"payload\": [{ \"create\": { \"workunitId\": $state.context.workunitId, "
                                "\"andonTypeId\": $state.context.andonTypeId, \"comment\": $state.context.comment, "
                                "\"raisedAt\": $now(), \"raisedByUserId\": $state.context.userId } }] }"),
            nextNodes=["ok"]),
          N("ack", "Acknowledge Call", "mutate", "The model trigger stamps acknowledgedAt and responseSeconds.",
            api="Application", mutation=UPD_ANDON,
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.andonCallId }, \"update\": "
                                "{ \"status\": \"ACKNOWLEDGED\", \"acknowledgedByUserId\": $state.context.userId } }] }"),
            nextNodes=["ok"]),
          N("resolve", "Resolve Call", "mutate", "", api="Application", mutation=UPD_ANDON,
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.andonCallId }, \"update\": "
                                "{ \"status\": \"RESOLVED\", \"resolvedByUserId\": $state.context.userId, "
                                "\"resolutionNote\": $state.context.resolutionNote } }] }"),
            nextNodes=["ok"]),
          N("ok", "Done", "snackbar", "", messageTransform="\"Andon call updated\"", variant="success",
            nextNodes=["refresh"]),
          N("refresh", "Reload Screen", "navigateReload", "", nextNodes=[]),
      ], "solution/core-extension/flows", module=ANDON_MOD, lab="Lab 12")

LIGHT_JS = js(r"""
// Work out what the stack light on this machine should show: the highest-priority open call wins.
// RED/AMBER/BLUE/WHITE steady while OPEN, the same color flashing once ACKNOWLEDGED, OFF when nothing is open.
const wu = $.workunit.edges[0].node;
// The add-on's own AndonLight model maps a workunit to the device that drives its stack light,
// so MES Core's models stay untouched.
const deviceId = ($.andonLight.edges[0] || {}).node?.deviceId || null;
const open = $.andonCall.edges.map(e => e.node).sort((a, b) => a.andonType.priority - b.andonType.priority);
const top = open[0];
const light = top ? top.andonType.lightColor + (top.status === 'ACKNOWLEDGED' ? '_FLASH' : '') : 'OFF';
const change = $state.context.change;
// Data change messages carry value.before and value.after (no operation name): a new call has no before.
const isNew = !change.value.before;
return {
  deviceId,
  light,
  canWrite: !!deviceId,
  notify: isNew ? {
    to: (open.find(c => c.id === change.value.after.id) || {}).andonType?.notifyEmails || [],
    subject: `Andon: ${top ? top.andonType.name : 'help'} needed at ${wu.name}`,
    html: `<p><b>${wu.name}</b> needs ${top ? top.andonType.name.toLowerCase() : 'help'}.</p>` +
          `<p>${change.value.after.comment || ''}</p><p>Raised ${change.value.after.raisedAt}</p>`
  } : null
};
""")

build("mesDevCourseCoreAndonLight", "Core Ext 02 - Andon Light And Notify", "Document",
      "Keeps each machine's stack light in step with its open andon calls and emails responders when a call is raised.",
      [
          N("src", "Andon Call Changed", "dataChanges", "", api="Application", type="AndonCall",
            operations=["Create", "Update"], nextNodes=["ctx"]),
          N("ctx", "Keep Change", "setContext", "", transform="{ \"change\": $ }", nextNodes=["q"]),
          N("q", "Get Machine And Open Calls", "query", "",
            api="application",
            query=("query ($wu: String!) {\n"
                   "  workunit(where: { id: { _eq: $wu } }, first: 1) { edges { node { id code name } } }\n"
                   "  andonLight(where: { workunitId: { _eq: $wu } }, first: 1) { edges { node { deviceId } } }\n"
                   "  andonCall(where: { workunitId: { _eq: $wu }, status: { _in: [\"OPEN\", \"ACKNOWLEDGED\"] } }, first: 50) {\n"
                   "    edges { node { id status andonType { name priority lightColor notifyEmails } } } }\n"
                   "}"),
            variablesTransform="{ \"wu\": value.after.workunitId }", nextNodes=["decide"]),
          N("decide", "Decide Light And Notification", "javascriptTransform", "", transform=LIGHT_JS,
            nextNodes=["keep"]),
          N("keep", "Keep Decision", "mergeContext", "", transform="{ \"decision\": $ }", nextNodes=["can", "should"]),
          N("can", "Machine Has A Light?", "when",
            "A workunit with no AndonLight record has no light to drive; the andon board still shows the call.",
            transform="$state.context.decision.canWrite", nextNodes=["light"]),
          N("light", "Set Stack Light", "executeDeviceFunction V2",
            "Uses the setAndonLight function defined on the device (writes Mes.AndonLight).",
            deviceIdTransform="$state.context.decision.deviceId", functionIdTransform="\"setAndonLight\"",
            requestTransform={"light": "$state.context.decision.light"}, functionTimeoutSecondsTransform="10", nextNodes=[]),
          N("should", "New Call With Responders?", "when", "",
            transform="$exists($state.context.decision.notify) and $count($state.context.decision.notify.to) > 0", nextNodes=["email"]),
          N("email", "Email Responders", "systemEmail", "", emailToTransform="$state.context.decision.notify.to",
            emailSubjectTransform="$state.context.decision.notify.subject", emailHtmlTransform="$state.context.decision.notify.html", nextNodes=[]),
      ], "solution/core-extension/flows", module=ANDON_MOD, lab="Lab 12")

SCRAP_PARETO = '(\n  $r := productionHistory.edges.node;\n  $total := $count($r) > 0 ? $sum($r.quantity) : 0;\n  $g := $count($r) > 0 ? $r{ (scrapReason.code ? scrapReason.code : "Unassigned"): $sum(quantity) } : {};\n  $bars := [$each($g, function($v, $k) { { "reason": $k, "qty": $v } })^(>qty)];\n  {\n    "total": $total,\n    "bars": $total > 0 ? [$map($bars, function($b, $i) { $merge([$b, {\n      "pct": $b.qty / $total, "cumPct": $sum($bars[[0..$i]].qty) / $total }]) })] : []\n  }\n)'

build("mesDevCourseCoreScrapPareto", "Core Ext 03 - Scrap Pareto", "Screen",
      "Groups MES Core scrap (ProductionHistory with scrap = true) by scrap reason for one line and time range.",
      [
          N("src", "Request", "request", "Called by the Scrap Pareto screen with { from, to, workcenterId }.",
            nextNodes=["ctx"]),
          N("ctx", "Set Context", "setContext", "", transform="$", nextNodes=["q"]),
          N("q", "Get Scrap", "query", "", api="application",
            query=("query ($from: DateTime!, $to: DateTime!, $wc: String!) {\n"
                   "  productionHistory(where: { scrap: { _eq: true }, occurAt: { _gte: $from, _lt: $to }, "
                   "workunit: { workcenterId: { _eq: $wc } } }, first: 10000) {\n"
                   "    edges { node { quantity scrapReason { code } } } }\n}"),
            variablesTransform="{ \"from\": $state.context.from, \"to\": $state.context.to, \"wc\": $state.context.workcenterId }",
            nextNodes=["group"]),
          N("group", "Group By Reason", "transform", "Largest reason first, with each reason's share and the running total.",
            transform=SCRAP_PARETO, nextNodes=["out"]),
          N("out", "Respond", "response", "", responseTransform="$", nextNodes=[]),
      ], "solution/core-extension/flows", module=ANDON_MOD, lab="Lab 12b")


def write_notes():
    """Node notes for learners and instructors. Fuuz flow nodes carry no note field, so they live here."""
    by_folder = {}
    for (folder, flow), notes in NOTES.items():
        by_folder.setdefault(folder, []).append((flow, notes))
    for folder, flows in by_folder.items():
        lines = ["# Flow notes", "", "What each node in these reference flows is for, and what to watch for.", ""]
        for flow, notes in sorted(flows):
            lines += [f"## {flow}", ""] + [f"- **{n}**: {t}" for n, t in notes] + [""]
        with open(os.path.join(OUT, folder, "NOTES.md"), "w") as fh:
            fh.write("\n".join(lines))


write_notes()
print("ok")
