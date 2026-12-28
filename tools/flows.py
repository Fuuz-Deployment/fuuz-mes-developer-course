"""Generate Fuuz data flow (header + version with flow and diagram) files for the course reference app."""
import json, os, sys, uuid, textwrap

import ignition_flows, line1_screens

OUT = sys.argv[1]
NS = uuid.UUID("0c7d1e2f-3a4b-4c5d-8e6f-7a8b9c0d1e2f")
SOURCES = {"schedule", "dataChanges", "topic", "request", "deviceSubscription", "webhook"}
PORT_FIELDS = ["nextNodes", "onTrueNextNodes", "onFalseNextNodes", "tryNextNodes", "catchNextNodes",
               "onConfirmNextNodes", "onDeclineNextNodes"]
STD_TOPIC = "mes.standardSignal"
COUNT_TOPIC, ANDON_TOPIC, SHIFT_TOPIC = "mes.productionCount.dataChange", "mes.andon.dataChange", "mes.shift.dataChange"  # Document 02 publishes these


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


def build(flow_id, name, ftype, description, nodes, folder, module="mesDevCourse", lab=None, active=True):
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
        node = {"id": ids[key], "name": nname, "type": ntype, "note": note, "data": data,
                "debug": DEFAULT_DEBUG, "logging": DEFAULT_LOGGING}
        flow_nodes.append(node)

    version_id = uid(flow_id, "v1")
    # One comment node per explained step, so learners can read what each node does on the canvas.
    # Comment nodes are editor-only: they live in flow.editor.editorNodes, never in flow.nodes.
    comments = [{"id": uid(n["id"], "comment"), "name": f"About {n['name']}", "type": "comment",
                 "note": wrap(n["note"]), "data": {"backgroundColor": COMMENT_COLOR}, "_for": n["id"]}
                for n in flow_nodes if n["note"]]
    dgm, pos = diagram(version_id, flow_nodes, comments)
    layout = {nid: {"x": x, "y": y} for nid, (x, y) in pos.items()}
    for c in comments:
        c.pop("_for")
    flow = {"id": version_id, "name": name, "type": ftype, "version": "1.0.0", "nodes": flow_nodes,
            "editor": {"editorNodes": comments, "layout": layout}}
    doc = {
        "header": {"id": flow_id, "name": name, "description": description, "active": active,
                   "dataFlowTypeId": ftype, "logLevelId": "Info", "moduleId": module},
        "version": {"id": version_id, "number": "1.0.0", "description": f"Course reference solution{(' for ' + lab) if lab else ''}.",
                    "dataFlowId": flow_id, "flow": flow,
                    "diagram": dict(dgm, name=name, type=ftype, version="1.0.0",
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


COMMENT_COLOR = "#9fd3ff"  # designer comment colors: #ffde71 #9fd3ff #ffb3b3 #a8e6a1 #cccccc #d8bdf2
ROW, COL = 320, 420       # room under each node for its comment
COMMENT_WIDTH = 44        # characters per line: a comment is as wide as its longest line


def wrap(note):
    """The designer sizes a comment to its longest line, so long notes are broken into short lines
    to keep each comment inside its node's column."""
    return "\n".join(textwrap.wrap(note, COMMENT_WIDTH))


def diagram(version_id, nodes, comments=()):
    """The designer's diagram: a links layer and a nodes layer. Every port has a unique id and name; each
    link names its source and target node and port, and both ports list the link. Nodes are laid out in
    columns by distance from the source node."""
    byid = {n["id"]: n for n in nodes}
    depth = {}
    roots = [n["id"] for n in nodes if n["type"] in SOURCES] or [nodes[0]["id"]]
    queue = [(r, 0, frozenset()) for r in roots]
    while queue:
        nid, d, path = queue.pop(0)
        if nid in depth and depth[nid] >= d:
            continue
        depth[nid] = d
        for _, _, targets in out_ports(byid[nid]):
            for t in targets:
                if t not in path and t != nid:  # a link back to an earlier node (a wait loop) adds no column
                    queue.append((t, d + 1, path | {nid}))
    rows = {}
    for n in nodes:
        d = depth.get(n["id"], 0)
        rows.setdefault(d, []).append(n["id"])
    pos = {}
    for d, col in rows.items():
        for i, nid in enumerate(col):
            pos[nid] = (100 + d * COL, 100 + i * ROW)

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
        if n.get("note"):
            node["note"] = n["note"]
        dnodes[n["id"]] = node
    for c in comments:  # each comment sits just under the node it explains
        x, y = pos[c["_for"]]
        pos[c["id"]] = (x, y + 90)
        dnodes[c["id"]] = {"id": c["id"], "type": "comment", "selected": False, "x": x, "y": y + 90, "ports": [],
                           "data": c["data"], "name": c["name"], "note": c["note"]}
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
    return ({"id": version_id, "offsetX": 0, "offsetY": 0, "zoom": 80, "gridSize": 5,
            "layers": [{"id": uid(version_id, "links"), "type": "diagram-links", "isSvg": True, "transformed": True,
                        "models": links},
                       {"id": uid(version_id, "nodes"), "type": "diagram-nodes", "isSvg": False,
                        "transformed": True, "models": dnodes}]}), pos


def N(key, name, ntype, note="", **data):
    return (key, name, ntype, data, note)


def EDGE_PUBLISH(name, note):
    """On the Edge Gateway the Publish node can't resolve application topics ("No topic matching the given
    topic was found"), so Edge flows publish with the publishMessages mutation. One message per signal."""
    return N("pub", name, "mutate", note, api="Application",
             mutation="mutation ($p: [PublishMessagePayloadInput!]!) { publishMessages(payload: $p) { __typename } }",
             # Nothing to send (a transient state, an unmapped tag) publishes nothing: an empty payload is a
             # no-op, where a null message fails the mutation on every such event.
             variablesTransform='( $sig := [$][$type($) = "object"]; { "p": $count($sig) > 0 ? '
                                '[{ "topic": { "id": "' + STD_TOPIC + '" }, '
                                '"messages": [$map($sig, function($s) { { "value": $s } })] }] : [] } )',
             nextNodes=[])


# =====================================================================================
# EDGE FLOWS (run on the Fuuz Edge Gateway)
# =====================================================================================

NORMALIZE = jsonata(r"""
/* Golden standard normalizer (Lab 5).
   Input: one Device Subscription event, { "topic": "...<subscription type>.<subscription id>", "value": ... }.
   Each subscription is named with the tag's standard path, e.g. demo.plant1.line1.m2.Count.Good, whatever the
   machine calls the tag (on Line 1, M2's Count/Good is the capper's Mes/GoodCount).
   The standard is PackML (ISA-TR88) underneath: State is a PackML state, as text (Execute) or as its number (6),
   and Mode is a PackML unit mode (1 Produce, 2 Maintenance, 3 Manual). Transient acting states (Starting,
   Holding...) last a few seconds and aren't sent on.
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
  $PACKML := { "2": "STOPPED", "4": "IDLE", "5": "SUSPENDED", "6": "EXECUTE", "9": "ABORTED", "11": "HELD", "17": "COMPLETE" };
  $STABLE := ["STOPPED", "IDLE", "SUSPENDED", "EXECUTE", "ABORTED", "HELD", "COMPLETE"];
  $UNIT_MODE := { "1": "PRODUCTION", "2": "MAINTENANCE", "3": "MANUAL" };

  /* READ EVENT: the subscription id ends the topic, after the subscription type
     (nodeValues for OPC UA, mqttTopics for MQTT, tagValues for PLC tags). */
  $m := $match(topic, /\.(nodeValues|mqttTopics|tagValues)\.(.+)$/);
  $sub := $exists($m) ? $m.groups[1] : "";
  /* OPC UA and PLC values arrive as strings; an MQTT JSON payload such as {"value": 42} arrives in parsedValue. */
  $raw := $type(value) = "object" ? ($exists(value.parsedValue.value) ? value.parsedValue.value : value.value) : value;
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

  /* Values arrive as strings: counts and codes become numbers, states and modes become the standard's words. */
  $text := $uppercase($string($raw));
  $value := $signal in $NUMERIC ? $number($raw) :
            $signal = "STATE" ? ($exists($lookup($PACKML, $text)) ? $lookup($PACKML, $text) : $text) :
            $signal = "MODE" ? ($exists($lookup($UNIT_MODE, $text)) ? $lookup($UNIT_MODE, $text) : $text) :
            $string($raw);
  $exists($signal) and $length($edgePath) > 0 and ($signal != "STATE" or $value in $STABLE) ? {
    "edgePath": $edgePath,
    "signal": $signal,
    "value": $value,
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
            "Select one M1 or M2 subscription per node, with one node per subscription all wired here; a node with none selected never fires. Name each subscription with the tag's standard path, such as demo.plant1.line1.m2.Count.Good for the capper's Mes/GoodCount node: the event carries only that id (at the end of its topic) and the value, as a string.",
            nextNodes=["norm"]),
          N("norm", "Normalize To Standard Signal", "transform",
            "Reads the standard path from the subscription id at the end of the event topic and maps it to a signal name, with PackML states and unit modes in the standard's words. Returns null for anything that isn't a standard signal.",
            transform=NORMALIZE, nextNodes=["pub"]),
          EDGE_PUBLISH("Publish Standard Signal",
            "Every machine, standard or mapped, lands on mes.standardSignal. On the gateway, publish through the publishMessages mutation."),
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
  $em := $state.context.machine;
  $prev := $type($em.mapperState) = "object" ? $em.mapperState : {};
  $ts := $now();
  $tag := $lowercase($split($substringAfter($raw.topic, ".tagValues."), /[.\-]/)[-1]);   /* sims.simsLogixL83e.Line_State or simsLogixL83e-Line_State */
  /* Only the tags used below are numbers. The rest include text, such as Line_StateText, which $number can't read. */
  $val := $tag in ["line_state", "alarmcode", "line_faultcode", "hmi_mode", "line_goodcount", "line_rejectcount"] ? $number($raw.value);
  $DINT := 2147483648;

  /* The OEM alarm numbers, translated to this plant's fault codes (the plcCode on Line 1's production state list).
     Alarms not listed (label low, reject bin full, battery low) are warnings: the line keeps running. */
  $FAULT_MAP := { "1": 1, "2": 2, "101": 110, "120": 101, "204": 204, "210": 210, "420": 420 };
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
  $base := { "edgePath": $em.edgePath, "timestamp": $ts, "source": "EDGE", "derived": true };

  /* Counters pass straight through; the handler does rollover and reset-safe deltas for every machine.
     They carry the time the event came in, not the time the lock was free, so the handler can tell an old count.
     Anything else (motors, conveyors, recipe, HMI buttons) isn't part of the standard: ignore it. */
  $cbase := $exists($state.context.receivedAt) ? $merge([$base, { "timestamp": $state.context.receivedAt }]) : $base;
  $counts := $tag = "line_goodcount" ? [$merge([$cbase, { "signal": "GOOD_COUNT", "value": $val, "rolloverAt": $DINT }])] :
             $tag = "line_rejectcount" ? [$merge([$cbase, { "signal": "REJECT_COUNT", "value": $val, "rolloverAt": $DINT }])] : [];

  /* 2. First-out fault: AlarmCode wins, then Line_FaultCode. Translate to the plant's code. */
  $oem := $image.alarmCode != 0 ? $image.alarmCode : $image.faultCode;
  $plcState := $exists($image.state) ? $image.state : 1;
  $stopping := $plcState = 5 or $oem in [1, 2, 420];
  $plantFault := $lookup($FAULT_MAP, $string($oem));
  $faultCode := $oem != 0 and ($stopping or $plcState != 1) and $exists($plantFault) ? $plantFault : 0;

  /* 3. Derive the standard state. An e-stop is ABORTED, and a stop with a plant fault code is HELD, whatever
     Line_State says: this PLC reports a jam as Blocked, and a controller major fault leaves Line_State at Running. */
  $stateKnown := $exists($image.state) or $oem in [1, 2, 420];
  $mappedState := $lookup($STATE_MAP, $string($image.state));
  $prevFault := $exists($prev.faultCode) ? $prev.faultCode : 0;
  $stdState := $oem = 1 ? "ABORTED" : $faultCode != 0 ? "HELD" : ($exists($mappedState) ? $mappedState : "STOPPED");
  $mappedMode := $lookup($MODE_MAP, $string($image.mode));
  $mode := $exists($mappedMode) ? $mappedMode : "PRODUCTION";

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
            "Pick the simsLogixL83e device (EtherNet/IP) from the simulator's package, with Line_State, Line_GoodCount, Line_RejectCount, Line_FaultCode, AlarmCode and HMI_Mode subscribed. Each event carries one tag: its subscription id ends in the tag name, and the value is a string. On the gateway this node listens to one subscription, so the flow has one node per tag, all wired to Set Context. install.py --gateway adds them; a node with none selected never fires.", nextNodes=["ctx"]),
          N("ctx", "Keep Raw Event", "setContext", "Keeps the raw tag event so later nodes can read it after the query replaces the payload.",
            transform="{ \"raw\": $, \"receivedAt\": $now() }", nextNodes=["uses"]),
          N("uses", "Tag The Mapper Uses?", "when",
            "The package also subscribes tags the standard has no use for, such as Line_Speed, which changes every second. "
            "Stop them here: queued for the lock, they crowd out the states and alarms.",
            transform="$contains($state.context.raw.topic, /(Line_State|AlarmCode|Line_FaultCode|HMI_Mode|Line_GoodCount|Line_RejectCount)$/i)",
            nextNodes=["kind"]),
          N("kind", "Good Count?", "ifElse",
            "The PLC sends a good count every second, and a reject count, state, alarm or mode only when it changes. A good count that can't get "
            "the lock is dropped, because the next one carries the total. The others wait longer, because the next one can be minutes away.",
            transform="$contains($state.context.raw.topic, /GoodCount$/i)",
            onTrueNextNodes=["lock"], onFalseNextNodes=["lockstate"]),
          N("lockstate", "Lock Machine 3 For State Or Reject", "mutexLock",
            "The same lock as the good counts use, with more retries. If it still can't get the lock it throws an error, so a lost event shows in the logs.",
            resourceIdTransform="\"demo/plant1/line1/m3\"", lockTTLms=30000, lockRetries=20,
            throwErrorWhenLockNotAcquired=True, nextNodes=["getem"]),
          N("lock", "Lock Machine 3 For Good Count", "mutexLock",
            "Raw events arrive in bursts; the lock keeps the raw image consistent.",
            resourceIdTransform="\"demo/plant1/line1/m3\"", lockTTLms=30000, lockRetries=2,
            throwErrorWhenLockNotAcquired=False, nextNodes=["getem"]),
          N("getem", "Get Machine 3 Edge Record", "query",
            "Reads the course's EdgeMachine record for Machine 3: it holds the mapper's last image of the PLC. It reads the primary copy, so an event never starts from the image before the one just saved.",
            api="application",
            query="query ($path: String!) { edgeMachine(where: { edgePath: { _eq: $path } }, first: 1, readPreference: primaryPreferred) { edges { node { id edgePath mapperState } } } }",
            variablesTransform="{ \"path\": \"demo/plant1/line1/m3\" }", nextNodes=["emctx"]),
          N("emctx", "Keep Edge Record", "mergeContext", "Adds the EdgeMachine record to the context as machine.",
            transform="{ \"machine\": edgeMachine.edges[0].node }", nextNodes=["map"]),
          N("map", "Map To Standard", "transform",
            "State translation, the OEM-to-plant fault table and counter pass-through all happen here, in JSONata.",
            transform=MAPPER, nextNodes=["outctx"]),
          N("outctx", "Keep Signals", "mergeContext", "Keeps the signals to publish; the next node saves the mapper state.",
            transform="{ \"signals\": signals }", nextNodes=["save"]),
          N("save", "Save Mapper State", "mutate", "Stores the new PLC image on the EdgeMachine record for the next event.",
            api="Application",
            mutation="mutation ($payload: [EdgeMachineUpdatePayloadInput!]!) { updateEdgeMachine(payload: $payload) { id } }",
            variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.machine.id }, \"update\": { \"mapperState\": mapperState } }] }",
            nextNodes=["unlock"]),
          N("unlock", "Unlock Machine 3", "mutexUnlock", "Releases the lock as soon as the state is saved.", nextNodes=["emit"]),
          N("emit", "Signals To Publish", "transform", "Sends the signals on, or null to stop when this tag changed nothing.",
            transform="$count($state.context.signals) > 0 ? $state.context.signals : null", nextNodes=["pub"]),
          EDGE_PUBLISH("Publish Standard Signals",
            "Publishes each signal as its own message on mes.standardSignal, exactly like a standard machine, through the publishMessages mutation."),
      ], "solution/flows/edge", lab="Lab 6")

CHECKWEIGHER = jsonata(r"""
/* Checkweigher mapper for Machine 4 (Lab 6b).
   The checkweigher at the end of Line 1 (CW01 on the food plant's OPC UA server) came with the filling line but
   follows none of the line standard: it has no state, no mode and no fault code, only its own counters and
   measurements. Each subscription is named cw01.<tag>, e.g. cw01.AcceptCount, and the event carries that id at
   the end of its topic and the value as a string:
     AcceptCount, RejectCount   UDINT counters while packs pass (wrap at 2^32; zero when someone resets them)
     BeltSpeed                  m/min: 62 while the belt runs, 0 when it stops
     RejectBinFull              true when the reject bin needs emptying: the belt keeps running
   The machine's state is inferred from the belt: running is EXECUTE, stopped is STOPPED, and a full reject bin
   is a warning, not a stop. */
(
  $m := $match(topic, /\.(nodeValues|tagValues|mqttTopics)\.(.+)$/);
  $tag := $exists($m) ? $lowercase($split($m.groups[1], /[.\/]/)[-1]) : "";
  $raw := $type(value) = "object" ? value.value : value;
  $UDINT := 4294967296;
  $base := { "edgePath": "demo/plant1/line1/m4", "timestamp": $now(), "source": "EDGE", "derived": true };

  $tag = "acceptcount" ? $merge([$base, { "signal": "GOOD_COUNT", "value": $number($raw), "rolloverAt": $UDINT }]) :
  $tag = "rejectcount" ? $merge([$base, { "signal": "REJECT_COUNT", "value": $number($raw), "rolloverAt": $UDINT }]) :
  $tag = "beltspeed" ? $merge([$base, { "signal": "STATE", "value": $number($raw) > 0 ? "EXECUTE" : "STOPPED", "faultCode": 0 }]) :
  null
)
""")

build("mesDevCourseEdgeCheckweigherMapper", "Edge 03 - Checkweigher Mapper (Machine 4)", "Edge",
      "Maps the checkweigher's own counters and belt speed onto the golden standard, inferring its state, and publishes standard signals.",
      [
          N("src", "Checkweigher Tags", "deviceSubscription",
            "One OPC UA subscription per checkweigher tag on the food plant device, named cw01.AcceptCount, cw01.RejectCount and cw01.BeltSpeed. On the gateway this node listens to one subscription, so the flow has one node per tag, all wired to Map To Standard; a node with none selected never fires.",
            nextNodes=["map"]),
          N("map", "Map To Standard", "transform",
            "Counters pass through, and the belt speed becomes a state, in JSONata. Returns null for tags that aren't part of the standard.",
            transform=CHECKWEIGHER, nextNodes=["pub"]),
          EDGE_PUBLISH("Publish Standard Signals",
            "Publishes each signal as its own message on mes.standardSignal, exactly like a standard machine, through the publishMessages mutation."),
      ], "solution/flows/edge", lab="Lab 6b")

TAG_EVENT = jsonata(r"""
/* Line Setup router (Line Setup page). Input: one Device Subscription event from any device on the gateway.
   Only subscriptions the Line Setup page made (ids starting ls-) go on; the rest belong to Edge 01 to 03. */
(
  $m := $match(topic, /\.(nodeValues|mqttTopics|tagValues)\.(.+)$/);
  $sub := $exists($m) ? $m.groups[1] : "";
  $raw := $type(value) = "object" ? ($exists(value.parsedValue.value) ? value.parsedValue.value : value.value) : value;
  $substring($sub, 0, 3) = "ls-" ? { "tagId": $sub, "raw": $string($raw), "at": $now() } : null
)
""")

TAG_TO_STANDARD = jsonata(r"""
/* The tag map (EdgeTagMap) says which machine and which golden standard signal this tag is, and how raw
   values translate: a STATE tag's valueMap turns PLC numbers into standard states, e.g. {"1": "EXECUTE"}. */
(
  $tag := $state.context.tag;
  $map := edgeTagMap.edges[0].node;
  $vm := $type($map.valueMap) = "object" ? $map.valueMap : {};
  $mapped := $lookup($vm, $tag.raw);
  $v := $exists($mapped) ? $mapped : $tag.raw;
  /* Most tags repeat the same value every second. Send a value on only when it changed, or once a minute
     as a sign of life, so System 02 and the page's live view see changes, not a flood. */
  $changed := $map.lastValue ? $tag.raw != $map.lastValue : true;
  $stale := $map.lastSeenAt ? $toMillis($tag.at) - $toMillis($map.lastSeenAt) > 60000 : true;
  $exists($map) and $map.active and $exists($map.edgeMachine.edgePath) and ($changed or $stale) ? {
    "signal": {
      "edgePath": $map.edgeMachine.edgePath,
      "signal": $map.signal,
      "value": $map.signal in ["GOOD_COUNT", "REJECT_COUNT", "FAULT"] ? $number($v) : $string($v),
      "timestamp": $tag.at,
      "source": "EDGE",
      "derived": false,
      "rolloverAt": $map.signal in ["GOOD_COUNT", "REJECT_COUNT"] ? 2147483648 : null
    },
    "seen": { "where": { "id": $map.id }, "update": { "lastValue": $tag.raw, "lastSeenAt": $tag.at } },
    "live": ($changed and ($map.signal in ["STATE", "FAULT"])) ? { "tagId": $map.id, "signal": $map.signal, "raw": $tag.raw } : null
  } : null
)
""")

build("mesDevCourseEdgeLineSetupRouter", "Edge 05 - Line Setup Tag Router", "Edge",
      "Turns any tag wired on the Line Setup page into a golden standard signal, using the EdgeTagMap records, so a new line needs no new flow.",
      [
          N("src", "Gateway Device Events", "deviceSubscription",
            "One node per Line Setup pool subscription (ids starting ls-), all wired here. install.py --gateway subscribes the pool and adds the nodes; a node with none selected never fires.",
            nextNodes=["tag"]),
          N("tag", "Line Setup Tag?", "transform",
            "Keeps only subscriptions the Line Setup page made (ids starting ls-) and reads the raw value. Returns null for every other tag.",
            transform=TAG_EVENT, nextNodes=["isls"]),
          N("isls", "Mapped Here?", "when", "Edge 01 to 03 handle every other tag: the flow stops here for them.",
            transform="$exists(tagId)", nextNodes=["ctx"]),
          N("ctx", "Keep Tag", "setContext", "Keeps the raw tag so later nodes can read it after the query replaces the payload.",
            transform="{ \"tag\": $ }", nextNodes=["getmap"]),
          N("getmap", "Get Tag Map", "query",
            "Reads this tag's EdgeTagMap record: equipment, signal, value map and the last value sent.",
            api="application",
            query="query ($id: String!) { edgeTagMap(where: { id: { _eq: $id } }, first: 1) { edges { node { id signal valueMap active lastValue lastSeenAt edgeMachine { edgePath } } } } }",
            variablesTransform="{ \"id\": $state.context.tag.tagId }", nextNodes=["map"]),
          N("map", "Map To Standard", "transform",
            "Translates the raw value with the tag map and builds the standard signal. Returns null when the tag isn't mapped (yet).",
            transform=TAG_TO_STANDARD, nextNodes=["ok"]),
          N("ok", "Mapped?", "when", "A tag the Line Setup page subscribed but hasn't mapped yet stops here.",
            transform="$exists(signal)", nextNodes=["keep"]),
          N("keep", "Keep Signal", "mergeContext", "Keeps the signal and the live-view update.",
            transform="$", nextNodes=["seen"]),
          N("seen", "Save Last Value", "mutate",
            "Stores the raw value and time on the tag map, for the Line Setup page's live view.",
            api="Application",
            mutation="mutation ($p: [EdgeTagMapUpdatePayloadInput!]!) { updateEdgeTagMap(payload: $p) { id } }",
            variablesTransform="{ \"p\": [$state.context.seen] }", nextNodes=["pub"]),
          N("pub", "Publish Standard Signal", "mutate",
            "Publishes the signal on mes.standardSignal, exactly like Edge 01 to 03: System 02 turns it into state, downtime and counts. "
            "A state or fault change also goes on mes.lineSetupTag, which the Line Setup page listens to for its live view.",
            api="Application",
            mutation="mutation ($p: [PublishMessagePayloadInput!]!) { publishMessages(payload: $p) { __typename } }",
            variablesTransform='{ "p": $append([{ "topic": { "id": "' + STD_TOPIC + '" }, "messages": [{ "value": $state.context.signal }] }], '
                               '$state.context.live ? [{ "topic": { "id": "mes.lineSetupTag" }, "messages": [{ "value": $state.context.live }] }] : []) }',
            nextNodes=[]),
      ], "solution/flows/edge", lab="Line Setup")

LINE_SETUP = jsonata(r"""
/* Line Setup actions (Line Setup page). One request, one action:
     ADD_LINE    { code, name }                        a MES Core work center on the Packaging area
     ADD_MACHINE { lineId, code, name }                a MES Core workunit with Line 1's state lists, and its EdgeMachine
     BROWSE      { deviceId }                          the tags a gateway device offers (OPC UA nodes or PLC tags)
     WIRE        { machineId, signal, deviceId, address, preset }
                                                       maps a subscribed tag to a machine signal (EdgeTagMap)
     UNWIRE      { id }                                removes a tag's mapping
     DELETE_LINE { lineId }                            deletes a line that has no equipment
     DELETE_MACHINE { machineId }                      deletes equipment that has no tags wired to it (and its EdgeMachine)
   Tags come from the Line Setup tag pool: subscriptions (ids ls-<device>-<address>) that install.py --gateway
   made, with Edge 05 already listening to each. A gateway picks up a new subscription only at its next
   configuration sync or restart, so a mapping takes effect at once only for a subscribed tag. */
(
  $r := $state.context;
  $data := function($x) { $x.data ? $x.data : $x };
  $q := function($s, $v) { $data($query({ "statement": $s, "variables": $v })) };
  $m := function($s, $v) { $data($mutate({ "statement": $s, "variables": $v })) };
  $slug := function($s) { $lowercase($replace($trim($s), /[^A-Za-z0-9]+/, "-")) };
  $poolId := function($d, $a) { "ls-" & $replace($slug($d & "-" & $a), /^-+|-+$/, "") };
  $PRESETS := {
    "logix-state": { "0": "STOPPED", "1": "EXECUTE", "2": "IDLE", "3": "SUSPENDED", "4": "SUSPENDED", "5": "HELD" },
    "running-bit": { "true": "EXECUTE", "false": "STOPPED", "1": "EXECUTE", "0": "STOPPED" },
    "logix-alarm": { "1": 1, "2": 2, "101": 110, "120": 101, "204": 204, "210": 210, "420": 420 },
    "s7-state": { "1": "EXECUTE", "2": "IDLE", "3": "SUSPENDED", "4": "SUSPENDED", "5": "HELD", "6": "STOPPED" }
  };

  $r.ACTION = "ADD_LINE" ? (
    $id := $uppercase($slug($r.code));
    $m("mutation ($p: [WorkcenterUpsertPayloadInput!]!) { upsertWorkcenter(payload: $p) { id } }",
       { "p": [{ "where": { "id": $id }, "create": { "id": $id, "code": $id, "name": $r.name, "areaId": "PACK", "active": true,
                 "productionLine": true, "productionCell": false, "productionUnit": false },
                 "update": { "name": $r.name } }] });
    { "SUCCESS": true, "id": $id, "MESSAGE": $r.name & " added" }
  ) :

  $r.ACTION = "ADD_MACHINE" ? (
    $line := $q("query ($id: String) { workcenter(where: { id: { _eq: $id } }) { edges { node { id code } } } }", { "id": $r.lineId }).workcenter.edges[0].node;
    $id := $uppercase($slug($r.code));
    $like := $q("query { workunit(where: { id: { _eq: \"M1\" } }) { edges { node { scheduleGroupId controlPanelScreenId productionStateListId changeoverStateListId idleStateListId maintenanceStateListId disabledStateListId otherStateListId } } } }", {}).workunit.edges[0].node;
    $m("mutation ($p: [WorkunitUpsertPayloadInput!]!) { upsertWorkunit(payload: $p) { id } }",
       { "p": [{ "where": { "id": $id }, "create": $merge([$like, { "id": $id, "code": $id, "name": $r.name, "workcenterId": $line.id,
                 "active": true, "constraint": false, "productionType": true, "unitPerCycle": 1, "idealDuration": "PT1S", "cycleDuration": "PT1S",
                 "hourlyLaborCost": 0, "hourlyOverheadCost": 0, "hourlySetupCost": 0 }]),
                 "update": { "name": $r.name, "workcenterId": $line.id } }] });
    $path := "demo/plant1/" & $lowercase($line.code) & "/" & $lowercase($id);
    $m("mutation ($p: [EdgeMachineUpsertPayloadInput!]!) { upsertEdgeMachine(payload: $p) { id } }",
       { "p": [{ "where": { "id": $id }, "create": { "id": $id, "workunitId": $id, "edgePath": $path, "integrationProfile": "MAPPED" },
                 "update": { "edgePath": $path } }] });
    { "SUCCESS": true, "id": $id, "MESSAGE": $r.name & " added to " & $line.code }
  ) :

  $r.ACTION = "BROWSE" and ($r.deviceId ? false : true) ? { "SUCCESS": false, "MESSAGE": "Pick a gateway device first, then press Browse tags." } :
  $r.ACTION = "BROWSE" ? (
    $dev := $q("query ($id: String) { device(where: { id: { _eq: $id } }) { edges { node { id deviceDriverId } } } }", { "id": $r.deviceId }).device.edges[0].node;
    $call := function($fn, $req) { $m("mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }",
       { "p": { "deviceId": $dev.id, "functionId": $fn, "request": $req, "functionTimeoutSeconds": 20 } }).executeDeviceFunction };
    $SCALAR := ["BOOL", "SINT", "INT", "DINT", "LINT", "REAL", "LREAL"];
    $tags := $dev.deviceDriverId = "opcuaClient" ? (
      /* Walk the server's own namespaces (ns=1 and up) below Objects, four levels deep, keeping variables. */
      $walk := function($node, $depth) {(
        $kids := $call("opcuaBrowse", { "nodeId": $node }).response[$not($startsWith(nodeId, "ns=0;"))];
        $append($kids[nodeClass.value = "Variable"].{ "address": nodeId, "label": displayName.text, "dataType": "" },
                $depth < 4 ? $kids[nodeClass.value = "Object"].$walk(nodeId, $depth + 1) : [])
      )};
      $walk("ns=0;i=85", 0)
    ) : $dev.deviceDriverId = "ethernetIpPlc" ? (
      /* Controller tags: plain scalars, and the scalar members of structures such as Line.State. */
      $ctl := $call("plcBrowseTags", {}).response.scopes.controller;
      $append(
        $keys($ctl)[$lookup($ctl, $).type in $SCALAR].{ "address": $, "label": $, "dataType": $lookup($ctl, $).type },
        $keys($ctl)[$type($lookup($ctl, $).members) = "object"].(
          $t := $; $mem := $lookup($ctl, $t).members;
          $keys($mem)[$lookup($mem, $).type in $SCALAR and $not($startsWith($, "ZZZZ"))].{ "address": $t & "." & $, "label": $t & "." & $, "dataType": $lookup($mem, $).type }
        ))
    ) : [];
    /* Mark the tags the pool already subscribes: those can be wired at once. */
    /* Other subscriptions on the device (the labs' own, which Edge 01 to 03 read) already use some tags: show
       those as taken by the labs, since Line Setup maps only its pool. */
    $subs := $q("query ($d: String) { deviceSubscription(where: { deviceGatewayDevice: { deviceId: { _eq: $d } } }, first: 1000) { edges { node { id configuration } } } }", { "d": $dev.id }).deviceSubscription.edges.node;
    $pool := $subs[$startsWith(id, "ls-")].id;
    $lab := $reduce($subs[$not($startsWith(id, "ls-"))].configuration.[nodes, tag, tags], $append, []);
    $out := $map($tags, function($t) {( $sid := $poolId($dev.id, $t.address);
      $merge([$t, { "subscriptionId": $sid, "subscribed": $sid in $pool, "lab": $not($sid in $pool) and $t.address in $lab }]) )});
    $not($exists($dev)) ? { "SUCCESS": false, "MESSAGE": "That device no longer exists." } :
    $not($dev.deviceDriverId in ["opcuaClient", "ethernetIpPlc"]) ? { "SUCCESS": false, "MESSAGE": "Only OPC UA servers and EtherNet/IP PLCs can be browsed. An MQTT broker has no tag list: its topics come from whatever publishes to it." } :
    { "SUCCESS": true, "deviceId": $dev.id, "driver": $dev.deviceDriverId, "tags": [$out^(>(subscribed ? 1 : 0), >(lab ? 1 : 0), address)] }
  ) :

  $r.ACTION = "WIRE" ? (
    $id := $poolId($r.deviceId, $r.address);
    $sub := $q("query ($id: String) { deviceSubscription(where: { id: { _eq: $id } }) { edges { node { id } } } }", { "id": $id }).deviceSubscription.edges[0].node;
    $taken := $q("query ($id: String) { edgeTagMap(where: { id: { _eq: $id } }) { edges { node { edgeMachineId signal } } } }", { "id": $id }).edgeTagMap.edges[0].node;
    $not($exists($sub)) ? { "SUCCESS": false, "MESSAGE": $r.address & " isn't in the Line Setup tag pool, so it can't be wired here. Pick a tag marked Subscribed. (A tag marked Used by the labs already feeds Line 1 through the lab's Edge flows.)" } :
    $taken and $taken.edgeMachineId != $r.machineId ? { "SUCCESS": false, "MESSAGE": $r.address & " is already wired to " & $taken.edgeMachineId & " as " & $taken.signal & ". Unwire it on step 3 first." } : (
    $vm := $r.preset ? $lookup($PRESETS, $r.preset) : $r.signal = "STATE" ? $lookup($PRESETS, "logix-state") : {};
    /* An OPC UA browse gives no data type, so the page can't tell an on/off tag from a number tag. Its values can't
       clash with state numbers, so every state map also knows true and false. */
    $vm := $r.signal = "STATE" ? $merge([$vm, { "true": "EXECUTE", "false": "STOPPED" }]) : $vm;
    $row := { "edgeMachineId": $r.machineId, "signal": $r.signal, "deviceId": $r.deviceId, "address": $r.address, "valueMap": $vm ? $vm : {}, "active": true };
    $m("mutation ($p: [EdgeTagMapUpsertPayloadInput!]!) { upsertEdgeTagMap(payload: $p) { id } }",
       { "p": [{ "where": { "id": $id }, "create": $merge([{ "id": $id }, $row]), "update": $row }] });
    /* A tag reaches Edge 05 only when its value changes. Read it now, so the page shows a value at once and
       MES Core gets the equipment's current state and counts without waiting for the next change. */
    $dev := $q("query ($id: String) { device(where: { id: { _eq: $id } }) { edges { node { id deviceDriverId } } } }", { "id": $r.deviceId }).device.edges[0].node;
    $read := function($fn, $req) { $m("mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }",
       { "p": { "deviceId": $dev.id, "functionId": $fn, "request": $req, "functionTimeoutSeconds": 20 } }).executeDeviceFunction.response };
    $val := $dev.deviceDriverId = "opcuaClient" ? $read("opcuaRead", [{ "nodeId": $r.address }])[0].value :
            $dev.deviceDriverId = "ethernetIpPlc" and $r.dataType ? $read("plcReadTags", [{ "tag": $r.address, "type": $r.dataType }])[0].tagValue : null;
    $exists($val) ? (
      $raw := $string($val);
      $at := $now();
      $mapped := $lookup($vm ? $vm : {}, $raw);
      $v := $exists($mapped) ? $mapped : $raw;
      $path := $q("query ($id: String) { edgeMachine(where: { id: { _eq: $id } }) { edges { node { edgePath } } } }", { "id": $r.machineId }).edgeMachine.edges[0].node.edgePath;
      $m("mutation ($p: [EdgeTagMapUpdatePayloadInput!]!) { updateEdgeTagMap(payload: $p) { id } }",
         { "p": [{ "where": { "id": $id }, "update": { "lastValue": $raw, "lastSeenAt": $at } }] });
      $path ? $m("mutation ($p: [PublishMessagePayloadInput!]!) { publishMessages(payload: $p) { __typename } }",
         { "p": [{ "topic": { "id": "mes.standardSignal" }, "messages": [{ "value": {
             "edgePath": $path, "signal": $r.signal,
             "value": $r.signal in ["GOOD_COUNT", "REJECT_COUNT", "FAULT"] ? $number($v) : $string($v),
             "timestamp": $at, "source": "EDGE", "derived": false,
             "rolloverAt": $r.signal in ["GOOD_COUNT", "REJECT_COUNT"] ? 2147483648 : null } }] }] })
    ) : null;
    { "SUCCESS": true, "id": $id, "MESSAGE": $r.address & " wired to " & $r.machineId & " " & $r.signal & ($exists($val) ? " (now " & $string($val) & ")" : "") } )
  ) :

  $r.ACTION = "UNWIRE" ? (
    $m("mutation ($p: [EdgeTagMapDeletePayloadInput!]!) { deleteEdgeTagMap(payload: $p) { id } }", { "p": [{ "where": { "id": $r.id } }] });
    { "SUCCESS": true, "id": $r.id, "MESSAGE": "Tag unwired; it stays subscribed in the pool" }
  ) :

  $r.ACTION = "DELETE_LINE" ? (
    $line := $q("query ($id: String) { workcenter(where: { id: { _eq: $id } }) { edges { node { id code name workunits(first: 1) { edges { node { id } } } } } } }", { "id": $r.lineId }).workcenter.edges[0].node;
    $not($exists($line)) ? { "SUCCESS": false, "MESSAGE": "That line no longer exists." } :
    $line.id = "LINE1" ? { "SUCCESS": false, "MESSAGE": "Line 1 is the course's line, which the labs use, so it can't be deleted here." } :
    $count($line.workunits.edges) > 0 ? { "SUCCESS": false, "MESSAGE": $line.code & " still has equipment. Delete its equipment first." } : (
      $d := $mutate({ "statement": "mutation ($p: [WorkcenterDeletePayloadInput!]!) { deleteWorkcenter(payload: $p) { id } }", "variables": { "p": [{ "where": { "id": $line.id } }] } });
      $d.errors ? { "SUCCESS": false, "MESSAGE": $line.code & " can't be deleted: " & $d.errors[0].message } :
      { "SUCCESS": true, "id": $line.id, "MESSAGE": $line.code & " deleted" } )
  ) :

  $r.ACTION = "DELETE_MACHINE" ? (
    $wu := $q("query ($id: String) { workunit(where: { id: { _eq: $id } }) { edges { node { id code workcenterId } } } }", { "id": $r.machineId }).workunit.edges[0].node;
    $wired := $q("query ($id: String) { edgeTagMap(where: { edgeMachineId: { _eq: $id } }, first: 1) { edges { node { id } } } workunitDevice(where: { workunitId: { _eq: $id } }, first: 1) { edges { node { deviceId } } } }", { "id": $r.machineId });
    /* The edge's own last-seen state is scratch data; MES Core's state and production history is the record that
       must not be orphaned. */
    $hist := $q("query ($id: String) { workunitStateHistory(where: { workunitId: { _eq: $id } }, first: 1) { edges { node { id } } } productionHistory(where: { workunitId: { _eq: $id } }, first: 1) { edges { node { id } } } }", { "id": $r.machineId });
    $not($exists($wu)) ? { "SUCCESS": false, "MESSAGE": "That equipment no longer exists." } :
    $wu.workcenterId = "LINE1" ? { "SUCCESS": false, "MESSAGE": $wu.code & " is part of the course's Line 1, which the labs use, so it can't be deleted here." } :
    $count($wired.edgeTagMap.edges) > 0 ? { "SUCCESS": false, "MESSAGE": $wu.code & " has tags wired to it. Unwire them on step 3 first." } :
    $count($wired.workunitDevice.edges) > 0 ? { "SUCCESS": false, "MESSAGE": $wu.code & " is connected to " & $wired.workunitDevice.edges[0].node.deviceId & ", so it can't be deleted here." } :
    $count($hist.workunitStateHistory.edges) + $count($hist.productionHistory.edges) > 0 ? { "SUCCESS": false, "MESSAGE": $wu.code & " has MES Core state or production history, so it can't be deleted here. Set it inactive in Work Units instead." } : (
      $m("mutation ($p: [EdgeMachineDeletePayloadInput!]!) { deleteEdgeMachine(payload: $p) { id } }", { "p": [{ "where": { "id": $wu.id } }] });
      $d := $mutate({ "statement": "mutation ($p: [WorkunitDeletePayloadInput!]!) { deleteWorkunit(payload: $p) { id } }", "variables": { "p": [{ "where": { "id": $wu.id } }] } });
      $d.errors ? { "SUCCESS": false, "MESSAGE": $wu.code & " can't be deleted: " & $d.errors[0].message } :
      { "SUCCESS": true, "id": $wu.id, "MESSAGE": $wu.code & " deleted" } )
  ) :

  { "SUCCESS": false, "MESSAGE": "Unknown action " & $r.ACTION }
)
""")

build("mesDevCourseSysLineSetup", "System 03 - Line Setup Actions", "System",
      "Adds a line and its equipment, browses a gateway device's tags and wires tags to equipment signals for the Line Setup page. The screen calls it with $executeFlow.",
      [
          N("src", "Request", "request", "Called with { ACTION, ... }: ADD_LINE, ADD_MACHINE, BROWSE, WIRE, UNWIRE, DELETE_LINE or DELETE_MACHINE.",
            nextNodes=["ctx"]),
          N("ctx", "Keep Request", "setContext", "Keeps the request for the action.", transform="$", nextNodes=["act"]),
          N("act", "Do Action", "transform",
            "Each action in JSONata with $query and $mutate: MES Core records for a new line, executeDeviceFunction to browse, an EdgeTagMap record to wire a pool tag.",
            transform=LINE_SETUP, nextNodes=["ok"]),
          N("ok", "Respond", "response", "Answers the screen with SUCCESS and MESSAGE.", responseTransform="$", nextNodes=[]),
      ], "solution/flows/system", lab="Line Setup")

HANDLER = jsonata(r"""
/* Standard Signal Handler (Labs 5 to 7). The only flow that writes machine data into the MES.
   It sees golden standard signals only, so it never needs to know whether a machine is STANDARD or MAPPED.
   It does not write MES Core's tables itself: it works out what happened and hands that to Core's own flows
   (productionFunctions PRODUCE for counts, workunitFunctions STATE_CHANGE for states), so Core's rules,
   histories and screens stay in charge.
   Returns { kind, edgeMachine, produce?, stateChange? }; kind drives the switch that follows. */
(
  $sig := $state.context.signal;
  $em := $state.context.machine;
  $wu := $em.workunit;
  $loaded := productionSetupOutput.edges[0].node;      /* the order loaded on this workunit, if any */
  $lists := stateListState.edges.node;
  $st := $merge([{ "counts": {} }, $type($em.edgeState) = "object" ? $em.edgeState : {}]);

  /* Reset- and rollover-safe delta for any counter. */
  $delta := function($last, $value, $rolloverAt) {(
    $not($exists($last)) ? 0 :                                     /* first value seen: baseline only */
    $value >= $last ? $value - $last :
    $type($rolloverAt) = "number" and $last > $rolloverAt * 0.9 ? $rolloverAt - $last + $value :   /* wrapped */
    $value < $last * 0.5 ? $value :                                 /* counter was reset (shift change) */
    0                                                               /* a late, out-of-order message */
  )};
  $late := function($last, $value) { $exists($last) and $value < $last and $value >= $last * 0.5 };
  /* The run total: what the machine counted for the loaded order, whether or not Core took it. It starts when a new
     order is first seen, from what Core had booked by then. END_RUN compares it with what Core booked. */
  $runWith := function($g, $r) {(
    $run := $st.run.output = $loaded.id ? $st.run : { "output": $loaded.id, "since": $fromMillis($millis()),
      "baseGood": $coalesce([$loaded.produced, 0]), "baseReject": $coalesce([$loaded.scrapped, 0]), "good": 0, "reject": 0,
      "handler": "mesDevCourseSysStandardSignalHandler" };   /* this flow's id: the panel asks it to end the run */
    $merge([$run, { "good": $run.good + $g, "reject": $run.reject + $r }])
  )};
  /* A count sent before the last one handled is old news. Without this check, an old count that arrives just after
     a counter reset looks like thousands of new units. */
  $lastAt := $lookup($type($st.countsAt) = "object" ? $st.countsAt : {}, $sig.signal);
  $oldCount := $exists($lastAt) and $exists($sig.timestamp) and $toMillis($sig.timestamp) < $toMillis($lastAt);
  /* An edge flow stamps a count when it handles it, so a count from just before a reset can still carry a later time.
     For 30 seconds after a reset, a value close to the one before it is ignored too: the next count carries the total. */
  $reset := $lookup($type($st.resets) = "object" ? $st.resets : {}, $sig.signal);
  $beforeReset := function($v) { $exists($reset) and $reset.from >= 20 and $toMillis($sig.timestamp) - $toMillis($reset.at) < 30000
    and $v >= $reset.from * 0.9 and $v <= $reset.from * 1.1 + 10 and $v > $lookup($st.counts, $sig.signal) };

  /* Each machine's usual reject reason (MES Core ScrapReason codes), used when a reject count names none. */
  $REJECT_REASON := { "M1": "UNDERFILL", "M2": "BADCAP", "M3": "DAMAGED", "M4": "UNDERFILL" };

  /* Golden standard mode and state names, translated to MES Core's Mode and State records. */
  $MODES := { "PRODUCTION": "Production", "MANUAL": "Other", "MAINTENANCE": "Maintenance" };
  $STATES := { "EXECUTE": "Running", "IDLE": "Idle", "SUSPENDED": "Starved", "STOPPED": "STOPPED",
               "HELD": "STOPPED", "ABORTED": "ESTOP", "COMPLETE": "Idle" };
  $LIST_OF := { "Production": $wu.productionStateListId, "Changeover": $wu.changeoverStateListId,
                "Idle": $wu.idleStateListId, "Maintenance": $wu.maintenanceStateListId,
                "Disabled": $wu.disabledStateListId, "Other": $wu.otherStateListId };

  $not($exists($em)) ? { "kind": "IGNORE" } :   /* unknown edgePath: add an EdgeMachine record or fix its edgePath */

  $sig.signal in ["GOOD_COUNT", "REJECT_COUNT"] ? ($oldCount or $beforeReset($number($sig.value)) ? { "kind": "IGNORE" } : (
    $v := $number($sig.value);
    $d := $delta($lookup($st.counts, $sig.signal), $v, $sig.rolloverAt);
    $good := $sig.signal = "GOOD_COUNT";
    $last := $lookup($st.counts, $sig.signal);
    $edgeState := $merge([$st, { "counts": $merge([$st.counts, { $sig.signal: $late($last, $v) ? $last : $v }]),
      "countsAt": $merge([$type($st.countsAt) = "object" ? $st.countsAt : {}, { $sig.signal: $sig.timestamp }]) },
      $type($sig.rolloverAt) = "number" ? { "rollover": $merge([$type($st.rollover) = "object" ? $st.rollover : {}, { $sig.signal: $sig.rolloverAt }]) } : {},
      $exists($loaded) ? { "run": $runWith($good ? $d : 0, $good ? 0 : $d) } : {},
      $exists($last) and $v < $last * 0.5 and $not($type($sig.rolloverAt) = "number" and $last > $sig.rolloverAt * 0.9)
        ? { "resets": $merge([$type($st.resets) = "object" ? $st.resets : {}, { $sig.signal: { "from": $last, "at": $sig.timestamp } }]) } : {}]);
    {
      /* No order loaded: keep the units on the EdgeMachine record so nothing is lost. */
      "kind": $d = 0 ? "EDGE_STATE" : $exists($loaded) ? "PRODUCE" : "UNLOADED",
      "edgeMachine": $merge([
        { "id": $em.id, "edgeState": $edgeState },
        $d > 0 and $not($exists($loaded)) ? ($good
          ? { "unloadedGoodCount": $em.unloadedGoodCount + $d }
          : { "unloadedRejectCount": $em.unloadedRejectCount + $d }) : {}
      ]),
      "produce": $d > 0 and $exists($loaded) ? {
        "REQUEST": { "ACTION": "PRODUCE", "DATA": $merge([{
          "workunitId": $wu.id, "productionSetupOutputId": $loaded.id,
          "output": $good ? { "producedQuantity": $d } : { "scrappedQuantity": $d }
        }, $good ? {} : {
          /* Scrap carries a reason, the way the control panel's scrap picker sends one: the signal's own
             reasonCode when the source sends it, else the machine's usual reject reason. */
          "assemblyScrapReasons": {
            "scrapReason": { "code": $exists($sig.reasonCode) ? $sig.reasonCode : $lookup($REJECT_REASON, $wu.code) },
            "workunitId": $wu.id, "workunit": { "code": $wu.code }, "selected": true }
        }]) }
      } : null
    }
  )) :

  $sig.signal = "STATE" ? (
    $mode := $exists($lookup($MODES, $st.lastMode)) ? $lookup($MODES, $st.lastMode) : "Production";
    $allowed := $lists[stateListId = $lookup($LIST_OF, $mode)].stateId;
    /* A stopped machine's fault code picks the state whose plcCode matches it on this mode's state list.
       The code comes with the STATE signal when the source sends one (mapped machines), else from the last FAULT. */
    $fault := $exists($sig.faultCode) ? $sig.faultCode : $st.lastFault;
    $byFault := $lists[stateListId = $lookup($LIST_OF, $mode) and plcCode = $string($fault)][0].stateId;
    $stopped := $sig.value in ["STOPPED", "HELD", "ABORTED"];
    $want := $sig.value = "EXECUTE" ? "Running" :
             $fault and $stopped and $exists($byFault) ? $byFault : $lookup($STATES, $sig.value);
    /* Core only accepts a state that is on the workunit's list for its mode. */
    $stateId := $want in $allowed ? $want : ("STOPPED" in $allowed ? "STOPPED" : null);
    $changed := $not($exists($st.lastState)) or $st.lastState != $sig.value or $st.lastStateId != $stateId;
    /* Two states sent within the same second can arrive in either order. An older one never replaces a newer one. */
    $older := $exists($st.lastStateAt) and $exists($sig.timestamp) and $toMillis($sig.timestamp) < $toMillis($st.lastStateAt);
    $older ? { "kind": "IGNORE" } : {
      "kind": $changed and $exists($stateId) ? "STATE" : "EDGE_STATE",
      "edgeMachine": { "id": $em.id, "edgeState": $merge([$st, { "lastState": $sig.value, "lastStateId": $stateId, "lastStateAt": $sig.timestamp }]) },
      "stateChange": {
        "ACTION": "STATE_CHANGE",
        "REQUEST": { "DATA": { "workunitId": $wu.id, "modeId": $mode, "stateId": $stateId } }
      }
    }
  ) :

  $sig.signal = "FAULT" ? {
    "kind": "EDGE_STATE",
    "edgeMachine": { "id": $em.id, "edgeState": $merge([$st, { "lastFault": $number($sig.value) != 0 ? $number($sig.value) : null }]) }
  } :

  $sig.signal = "MODE" ? {
    "kind": "EDGE_STATE",
    "edgeMachine": { "id": $em.id, "edgeState": $merge([$st, { "lastMode": $sig.value }]) }
  } :

  { "kind": "IGNORE" }   /* HEARTBEAT, ORDER_ACK: see the debugging clinic */
)
""")

SAVE_EDGE = "mutation ($payload: [EdgeMachineUpdatePayloadInput!]!) { updateEdgeMachine(payload: $payload) { id } }"


# END_RUN: the end-of-run check. It lives in the signal handler because a lock belongs to one flow: only here can it
# hold off the counts of the same machine while the order comes off.
_cut = lambda a, b: HANDLER[HANDLER.index(a):HANDLER.index(b)]
END_PLAN = jsonata(r"""
/* What the machine counted that the MES hasn't booked yet, by the same rules as every other count. */
(
  $c := $state.context;
  $em := $c.machine;
  $loaded := $c.loaded;
  $st := $merge([{ "counts": {} }, $type($em.edgeState) = "object" ? $em.edgeState : {}]);
  $now := $fromMillis($millis());

  @@RULES@@
  $good := $c.read.response[0].value;
  $reject := $c.read.response[1].value;
  $answered := $c.tags.canRead and $type($good) = "number" and $type($reject) = "number";
  $new := function($signal, $v) { $delta($lookup($st.counts, $signal), $v, $lookup($type($st.rollover) = "object" ? $st.rollover : {}, $signal)) };
  $keep := function($signal, $v) {( $last := $lookup($st.counts, $signal); $late($last, $v) ? $last : $v )};
  $dg := $answered ? $new("GOOD_COUNT", $good) : 0;
  $dr := $answered ? $new("REJECT_COUNT", $reject) : 0;
  $isReset := function($signal, $v) {( $last := $lookup($st.counts, $signal); $exists($last) and $v < $last and $new($signal, $v) = $v )};
  $resets := $merge([$type($st.resets) = "object" ? $st.resets : {},
    $answered and $isReset("GOOD_COUNT", $good) ? { "GOOD_COUNT": { "from": $st.counts.GOOD_COUNT, "at": $now } } : {},
    $answered and $isReset("REJECT_COUNT", $reject) ? { "REJECT_COUNT": { "from": $st.counts.REJECT_COUNT, "at": $now } } : {}]);
  {
    "answer": $answered ? "OK" : $c.tags.canRead ? "NONE" : "NOT_ASKED",
    "lastCountAt": $max([$st.countsAt.GOOD_COUNT, $st.countsAt.REJECT_COUNT].$toMillis($)),
    "good": $dg, "reject": $dr,
    "edgeState": $merge([$st, { "run": $runWith($dg, $dr) }, $answered ? {
      "counts": $merge([$st.counts, { "GOOD_COUNT": $keep("GOOD_COUNT", $good), "REJECT_COUNT": $keep("REJECT_COUNT", $reject) }]),
      "countsAt": { "GOOD_COUNT": $now, "REJECT_COUNT": $now }, "resets": $resets } : {}])
  }
)
""").replace("@@RULES@@", _cut("/* Reset- and rollover-safe", "/* A count sent before"))
END_REJECT = _cut("$REJECT_REASON := {", "/* Golden standard mode")
END_COMPARE = jsonata(r"""
/* Made: what the machine counted for this load. Booked: what Core recorded for it, less what operators entered. */
(
  $c := $state.context;
  $run := $c.plan.edgeState.run;
  $out := productionSetupOutput.edges[0].node;
  $typed := productionHistory.edges.node;
  $typedGood := $sum([0, $typed[scrap != true].quantity]);
  $typedReject := $sum([0, $typed[scrap = true].quantity]);
  $made := { "good": $run.good, "reject": $run.reject };
  $booked := { "good": $coalesce([$out.produced, 0]) - $run.baseGood - $typedGood, "reject": $coalesce([$out.scrapped, 0]) - $run.baseReject - $typedReject };
  $same := $made.good = $booked.good and $made.reject = $booked.reject;
  {
    "status": $c.plan.answer = "NONE" ? "NO_ANSWER" : $same ? "MATCH" : "DIFFERS",
    "machineAsked": $c.plan.answer != "NOT_ASKED",
    "made": $made, "booked": $booked, "operator": { "good": $typedGood, "reject": $typedReject },
    "total": { "good": $out.produced, "reject": $out.scrapped },
    "difference": { "good": $made.good - $booked.good, "reject": $made.reject - $booked.reject },
    "lastCountAt": $exists($c.plan.lastCountAt) ? $fromMillis($c.plan.lastCountAt) : null,
    "runActive": ( $r := workunit.edges[0].node.currentProductionRunId; $exists($r) and $r != null and $r != "" )
  }
)
""")
# Read when the order's end is recorded. A machine that isn't asked for its counters ends on the counts it sent.
END_RECORD = jsonata(r"""
(
  $c := $state.context;
  $d := $c.loaded.workOrderProcessDistribution;
  $old := $type($d.customData) = "object" ? $d.customData : {};
  { "p": [{ "where": { "id": $d.id }, "update": { "customData": $merge([$old, {
    "endOfRuns": $append($exists($old.endOfRuns) ? $old.endOfRuns : [], [{
      "at": $fromMillis($millis()), "by": $c.end.by, "userId": $c.end.userId,
      "countConfirmed": $c.result.status = "MATCH" and $c.result.machineAsked, "result": $c.result.status,
      "made": $c.result.made, "booked": $c.result.booked, "operator": $c.result.operator }]) }]) } }] }
)
""")


def end_run(N):
    """The nodes of the end-of-run check."""
    produce = lambda out, extra="": (
        "(\n  " + (END_REJECT.strip() + "\n  " if extra else "") + "$c := $state.context;\n"
        "  { \"REQUEST\": { \"ACTION\": \"PRODUCE\", \"DATA\": { \"workunitId\": $c.end.workunitId, \"productionSetupOutputId\": $c.loaded.id,\n"
        "    \"output\": { " + out + " }" + extra + " } } }\n)")
    return [
        N("ereq", "End Run Requested", "request",
          "Called by the control panel's END RUN with { ACTION: END_RUN, workunitId, outputId, keep, force, by, userId }. outputId is the loaded order the "
          "operator saw. force ends the run even when the counts are not confirmed.", nextNodes=["ectx"]),
        N("ectx", "Keep Request", "setContext", "Every later step reads the request from the context.",
          transform="{ \"end\": $ }", nextNodes=["efind"]),
        N("efind", "Find Edge Path", "query", "The lock is named by the machine's edge path, so that comes first.",
          api="application",
          query=("query ($wu: String!) {\n"
                 "  edgeMachine(where: { workunitId: { _eq: $wu } }, first: 1) { edges { node { edgePath } } }\n}"),
          variablesTransform="{ \"wu\": $string($state.context.end.workunitId) }", nextNodes=["epath"]),
        N("epath", "Keep Edge Path", "mergeContext", "Named like the lock of the signals: the edge path.",
          transform="{ \"edgePath\": edgeMachine.edges[0].node.edgePath }", nextNodes=["eknown"]),
        N("eknown", "Does The Machine Count Here?", "ifElse", "Equipment with no EdgeMachine record is counted by hand, so there is nothing to check.",
          transform="$state.context.end.ACTION = \"END_RUN\" and $exists($state.context.edgePath)",
          onTrueNextNodes=["elock"], onFalseNextNodes=["enone"]),
        N("enone", "Respond Not Counted Here", "response", "The control panel then ends the run without this check.",
          responseTransform="{ \"status\": \"NO_MACHINE\", \"ended\": false }", nextNodes=[]),
        N("elock", "Lock Machine For End Of Run", "mutexLock",
          "The same lock as the signals use. While it is held no count of this machine can reach Core, and none is lost: counters are totals, so the next "
          "signal carries every unit. It outlives the slowest end of run, and it is released as soon as the check is done.",
          resourceIdTransform="$state.context.edgePath", lockTTLms=90000, lockRetries=100,
          throwErrorWhenLockNotAcquired=True, nextNodes=["etry"]),
        N("etry", "Try End Of Run", "tryCatch", "Any error is logged, reported to the operator, and still releases the lock.",
          tryNextNodes=["eget"], catchNextNodes=["eerr"]),
        N("eget", "Get Machine, Order And Tags", "query",
          "The machine's saved counters, the order loaded now, and where its counters are: its subscriptions are named with the standard path.",
          api="application",
          query=("query ($wu: String!, $subs: [String!]!) {\n"
                 "  edgeMachine(where: { workunitId: { _eq: $wu } }, first: 1, readPreference: primaryPreferred) { edges { node { id edgePath integrationProfile edgeState workunit { id code } } } }\n"
                 "  productionSetupOutput(where: { workunitId: { _eq: $wu } }, first: 1, readPreference: primaryPreferred) { edges { node { id produced scrapped\n"
                 "    workOrderProcessDistributionId workOrderProcessDistribution { id customData } } } }\n"
                 "  workunitDevice(where: { workunitId: { _eq: $wu }, primary: { _eq: true } }, first: 1) { edges { node { deviceId } } }\n"
                 "  deviceSubscription(where: { id: { _in: $subs } }, first: 10) { edges { node { id configuration } } }\n}"),
          variablesTransform=("(\n  $p := $replace($state.context.edgePath, \"/\", \".\");\n"
                              "  { \"wu\": $state.context.end.workunitId, \"subs\": [$p & \".Count.Good\", $p & \".Count.Reject\", $p & \".Health.Heartbeat\"] }\n)"),
          nextNodes=["ekeep"]),
        N("ekeep", "Keep Machine And Order", "mergeContext",
          "canRead is true for a machine whose counters are OPC UA nodes on its primary device. Others end on the counts they sent.",
          transform=("(\n  $p := $replace($state.context.edgePath, \"/\", \".\");\n"
                     "  $subs := deviceSubscription.edges.node;\n"
                     "  $node := function($n) {( $x := $subs[id = $p & $n][0].configuration.nodes[0]; $type($x) = \"string\" ? $x : null )};\n"
                     "  $dev := workunitDevice.edges[0].node.deviceId;\n"
                     "  $good := $node(\".Count.Good\"); $reject := $node(\".Count.Reject\"); $hb := $node(\".Health.Heartbeat\");\n"
                     "  { \"machine\": edgeMachine.edges[0].node, \"loaded\": productionSetupOutput.edges[0].node,\n"
                     "    \"tags\": { \"deviceId\": $dev, \"good\": $good, \"reject\": $reject,\n"
                     "      \"canRead\": $exists($dev) and $good != null and $reject != null,\n"
                     "      \"base\": $hb != null and edgeMachine.edges[0].node.integrationProfile = \"STANDARD\" ? $replace($hb, /Heartbeat$/, \"\") : null } }\n)"),
          nextNodes=["esame"]),
        N("esame", "Still The Same Order?", "ifElse",
          "A second press, or another panel, may have ended this order already. Ending whatever is loaded now would take off the wrong one.",
          transform="$exists($state.context.loaded.id) and $state.context.loaded.id = $state.context.end.outputId",
          onTrueNextNodes=["ecan"], onFalseNextNodes=["egone"]),
        N("egone", "Order Already Gone", "mergeContext", "Nothing is changed.",
          transform="{ \"result\": { \"status\": \"GONE\" } }", nextNodes=["eunlock"]),
        N("ecan", "Can The Machine Be Asked?", "ifElse", "Only a machine with readable counters is asked.",
          transform="$state.context.tags.canRead", onTrueNextNodes=["etryread"], onFalseNextNodes=["etrybook"]),
        N("etryread", "Try Asking The Machine", "tryCatch", "A machine that is offline must not trap the order.",
          tryNextNodes=["eread"], catchNextNodes=["enoread"]),
        N("eread", "Read Final Counters", "mutate", "Both counters in one request, so they belong to the same moment.",
          api="Application",
          mutation="mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }",
          variablesTransform=("{ \"p\": { \"deviceId\": $state.context.tags.deviceId, \"functionId\": \"opcuaRead\", \"functionTimeoutSeconds\": 5,\n"
                              "  \"request\": [{ \"nodeId\": $state.context.tags.good }, { \"nodeId\": $state.context.tags.reject }] } }"),
          nextNodes=["ekeepread"]),
        N("ekeepread", "Keep Final Counters", "mergeContext", "response[0] is the good counter, response[1] the reject counter.",
          transform="{ \"read\": executeDeviceFunction }", nextNodes=["etrybook"]),
        N("enoread", "No Answer", "mergeContext", "The check goes on with the counts already received and says the machine didn't answer.",
          transform="{ \"read\": { \"error\": $string($state.lastError.message) } }", nextNodes=["etrybook"]),
        N("etrybook", "Try Booking", "tryCatch",
          "A new Try, so an error from here on is not taken for a machine that didn't answer.",
          tryNextNodes=["eplan"], catchNextNodes=["eerr"]),
        N("eplan", "Work Out What Is Not Booked", "transform", "Decides only; writes nothing.",
          transform=END_PLAN, nextNodes=["ekeepplan"]),
        N("ekeepplan", "Keep Plan", "mergeContext", "The booking and the comparison read it.",
          transform="{ \"plan\": $ }", nextNodes=["esave"]),
        N("esave", "Save Final Counters", "mutate",
          "Saved before Core is called, so no unit can be booked twice, even when Core's answer is lost.",
          api="Application", mutation=SAVE_EDGE,
          variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.machine.id }, \"update\": { \"edgeState\": $state.context.plan.edgeState } }] }",
          nextNodes=["echeck"]),
        N("echeck", "Read Final Counters Back", "query", "Proves the save landed before any units go to Core.",
          api="application",
          query=("query ($id: String!) {\n"
                 "  edgeMachine(where: { id: { _eq: $id } }, first: 1, readPreference: primaryPreferred) { edges { node { edgeState } } }\n}"),
          variablesTransform="{ \"id\": $state.context.machine.id }", nextNodes=["elanded"]),
        N("elanded", "Did The Final Save Land?", "ifElse", "If it didn't, nothing is booked and the order stays loaded.",
          transform=("(\n  $a := edgeMachine.edges[0].node.edgeState; $b := $state.context.plan.edgeState;\n"
                     "  $a.run.output = $b.run.output and $a.run.good = $b.run.good and $a.run.reject = $b.run.reject and\n"
                     "  $string($a.counts.GOOD_COUNT) = $string($b.counts.GOOD_COUNT) and $string($a.counts.REJECT_COUNT) = $string($b.counts.REJECT_COUNT)\n)"),
          onTrueNextNodes=["egood"], onFalseNextNodes=["eunsaved"]),
        N("eunsaved", "Final Save Missing", "mergeContext", "The operator can try again.",
          transform="{ \"result\": { \"status\": \"ERROR\", \"message\": \"The final counts could not be saved.\" } }", nextNodes=["eunlock"]),
        N("egood", "Good Units Left To Book?", "ifElse", "Usually a second or two of production.",
          transform="$state.context.plan.good > 0", onTrueNextNodes=["epgood"], onFalseNextNodes=["erej"]),
        N("epgood", "Book Last Good Units", "executeFlow",
          "One call, never repeated: the comparison below shows whether Core took it.",
          flowId="productionFunctions", payloadTransform=produce("\"producedQuantity\": $c.plan.good"), nextNodes=["erej"]),
        N("erej", "Rejects Left To Book?", "ifElse", "A reject in the last second counts too.",
          transform="$state.context.plan.reject > 0", onTrueNextNodes=["eprej"], onFalseNextNodes=["ebooked"]),
        N("eprej", "Book Last Rejects", "executeFlow", "With the machine's usual reject reason, as for any other reject.",
          flowId="productionFunctions",
          payloadTransform=produce("\"scrappedQuantity\": $c.plan.reject",
                                   ",\n    \"assemblyScrapReasons\": { \"scrapReason\": { \"code\": $lookup($REJECT_REASON, $c.machine.workunit.code) },\n"
                                   "      \"workunitId\": $c.end.workunitId, \"workunit\": { \"code\": $c.machine.workunit.code }, \"selected\": true }"),
          nextNodes=["ebooked"]),
        N("ebooked", "Read What Core Booked", "query",
          "Core's totals for this load, and the entries operators made on it since the run total began. Counts from the machine carry no operator name.",
          api="application",
          query=("query ($output: String!, $wu: String!, $dist: String!, $since: DateTime!) {\n"
                 "  productionSetupOutput(where: { id: { _eq: $output } }, first: 1, readPreference: primaryPreferred) { edges { node { id produced scrapped } } }\n"
                 "  workunit(where: { id: { _eq: $wu } }, first: 1, readPreference: primaryPreferred) { edges { node { id currentProductionRunId } } }\n"
                 "  productionHistory(where: { workOrderProcessDistributionId: { _eq: $dist }, createdAt: { _gte: $since }, _not: { employeeFullName: { _eq: \" \" } } },\n"
                 "    first: 1000, readPreference: primaryPreferred) { edges { node { quantity scrap } } }\n}"),
          variablesTransform=("{ \"output\": $state.context.loaded.id, \"wu\": $state.context.end.workunitId,\n"
                              "  \"dist\": $state.context.loaded.workOrderProcessDistributionId, \"since\": $state.context.plan.edgeState.run.since }"),
          nextNodes=["ecompare"]),
        N("ecompare", "Compare Made With Booked", "transform", "The order may come off only when they agree, or when a person decides so.",
          transform=END_COMPARE, nextNodes=["ekeepres"]),
        N("ekeepres", "Keep Result", "mergeContext", "Goes back to the control panel and onto the order.",
          transform="{ \"result\": $ }", nextNodes=["emay"]),
        N("emay", "May The Order Come Off?", "ifElse", "Yes when the counts agree, or when the operator chose END ANYWAY.",
          transform="$state.context.result.status = \"MATCH\" or $state.context.end.force = true",
          onTrueNextNodes=["erunning"], onFalseNextNodes=["eunlock"]),
        N("erunning", "Run Still Open?", "ifElse", "Core's run flow starts a run when none is open, so it is called only to stop one.",
          transform="$state.context.result.runActive", onTrueNextNodes=["estop"], onFalseNextNodes=["eunload"]),
        N("estop", "Stop Run In Core", "executeFlow", "After the last units are booked, so they belong to the run.",
          flowId="productionRunFunctions", payloadTransform="{ \"workunitId\": $state.context.end.workunitId }", nextNodes=["estopped"]),
        N("estopped", "Did The Run Stop?", "ifElse", "Core answers { title, severity, message }.",
          transform="severity = \"success\"", onTrueNextNodes=["eunload"], onFalseNextNodes=["erefused"]),
        N("eunload", "Unload Order In Core", "executeFlow",
          "reset puts the rest of the order back in the queue; complete closes it on this machine.",
          flowId="dispatchFunctions",
          payloadTransform=("{ \"REQUEST\": { \"ACTION\": \"UNLOAD\", \"DATA\": { \"id\": $state.context.loaded.workOrderProcessDistributionId },\n"
                            "  \"OPTIONS\": { \"CREATE_NEW_DISTRIBUTIONS\": $state.context.end.keep = true ? \"reset\" : \"complete\", \"CREATE_NEXT_PROCESS_DISTRIBUTIONS\": false } } }"),
          nextNodes=["eunloaded"]),
        N("eunloaded", "Did The Order Come Off?", "ifElse", "Core answers { SUCCESS, MESSAGE }.",
          transform="SUCCESS = true", onTrueNextNodes=["eended"], onFalseNextNodes=["erefused"]),
        N("erefused", "Core Refused To End", "mergeContext", "The order is still loaded; the operator sees Core's message.",
          transform=("{ \"result\": $merge([$state.context.result, { \"status\": \"ERROR\",\n"
                     "  \"message\": $string($exists(MESSAGE) ? MESSAGE : $exists(message) ? message : \"Core did not end the run.\") }]) }"),
          nextNodes=["eunlock"]),
        N("eended", "Order Is Off", "mergeContext", "From here on the run has ended, whatever happens to the steps below.",
          transform="{ \"ended\": true }", nextNodes=["etrytidy"]),
        N("etrytidy", "Try Finishing Up", "tryCatch", "An error here is logged; the run has still ended.",
          tryNextNodes=["erecord"], catchNextNodes=["etidyerr"]),
        N("erecord", "Record The End Of Run", "mutate",
          "Adds who ended it, when, made, booked and whether the count was confirmed to the order's dispatch record.",
          api="Application",
          mutation="mutation ($p: [WorkOrderProcessDistributionUpdatePayloadInput!]!) { updateWorkOrderProcessDistribution(payload: $p) { id } }",
          variablesTransform=END_RECORD, nextNodes=["econf"]),
        N("econf", "Machine Answered?", "ifElse", "The order tags are cleared only on a machine that has them and is answering.",
          transform="$state.context.plan.answer = \"OK\" and $state.context.tags.base != null",
          onTrueNextNodes=["eclear"], onFalseNextNodes=["eunlock"]),
        N("eclear", "Clear Order Tags", "mutate", "Golden standard G8: the MES takes its request back once the order is over.",
          api="Application",
          mutation="mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }",
          variablesTransform=("{ \"p\": { \"deviceId\": $state.context.tags.deviceId, \"functionId\": \"opcuaWrite\", \"functionTimeoutSeconds\": 5, \"request\": [\n"
                              "  { \"nodeId\": $state.context.tags.base & \"OrderReq\", \"value\": false, \"dataType\": \"Boolean\" },\n"
                              "  { \"nodeId\": $state.context.tags.base & \"OrderNumber\", \"value\": \"\", \"dataType\": \"String\" }] } }"),
          nextNodes=["eunlock"]),
        N("etidyerr", "Log Finishing Error", "log", "The order is off; only the record or the tags are missing.",
          messageTransform="\"End of run on \" & $state.context.edgePath & \" finished with an error: \" & $state.lastError.message",
          level="Error", includeContext=True, includePayload=False, nextNodes=["eunlock"]),
        N("eerr", "Log End Of Run Error", "log", "The operator is told and can try again: counters are saved first, so nothing is booked twice.",
          messageTransform="\"End of run failed for \" & $state.context.edgePath & \": \" & $state.lastError.message",
          level="Error", includeContext=True, includePayload=False, nextNodes=["eerrres"]),
        N("eerrres", "Keep Error", "mergeContext", "The control panel shows it.",
          transform="{ \"result\": { \"status\": \"ERROR\", \"message\": \"The end of run did not finish. Try again.\" } }", nextNodes=["eunlock"]),
        N("eunlock", "Unlock After End Of Run", "mutexUnlock", "On every path, before the answer goes out.", nextNodes=["eresp"]),
        N("eresp", "Respond To Control Panel", "response",
          "status is MATCH, DIFFERS, NO_ANSWER, GONE or ERROR; ended says whether the order came off.",
          responseTransform="$merge([$state.context.result, { \"ended\": $state.context.ended = true }])", nextNodes=[]),
    ]


build("mesDevCourseSysStandardSignalHandler", "System 02 - Standard Signal Handler", "System",
      "Turns golden standard signals into MES Core production and state history by calling Core's own flows.",
      [
          N("src", "Standard Signals", "topic",
            "Fires for every message on mes.standardSignal, from Edge 01, 02 and 03. The message is in value.",
            topicName=STD_TOPIC, nextNodes=["ctx"]),
          N("ctx", "Keep Signal", "setContext",
            "A topic event is { headers, topic, value }: the standard signal itself is value.",
            transform="{ \"signal\": value }", nextNodes=["uses"]),
          N("uses", "Signal The MES Uses?", "when",
            "Heartbeats and order acks arrive every second or so and change nothing here; letting them queue for the lock would crowd out counts and states. "
            "A count more than two minutes old is skipped too: counters are totals, so the next fresh count carries every unit, and a queue that "
            "fell behind drains in seconds instead of replaying old totals out of order.",
            transform=("$state.context.signal.signal in [\"STATE\", \"MODE\", \"FAULT\"] or\n"
                       "($state.context.signal.signal in [\"GOOD_COUNT\", \"REJECT_COUNT\"] and\n"
                       " $toMillis($state.context.signal.timestamp) > $millis() - 120000)"),
            nextNodes=["kind"]),
          N("kind", "Good Count?", "ifElse",
            "A dropped good count costs nothing, because the next one, a second later, carries the total. A reject count is sent only when a unit "
            "is rejected, so the next one can be minutes away, and a dropped state, mode or fault is lost for good. So those wait longer for the lock.",
            transform="$state.context.signal.signal = \"GOOD_COUNT\"",
            onTrueNextNodes=["lock"], onFalseNextNodes=["lockstate"]),
          N("lock", "Lock Machine For Good Count", "mutexLock",
            "One message per machine at a time, so two counts never compute their deltas from the same last value. Equipment can send a new count every second, "
            "so a message that finds the machine busy gets two retries and is then dropped; the next count still carries the total. Long retry chains "
            "pile up runs waiting on the same machine and stall the whole handler.",
            resourceIdTransform="$state.context.signal.edgePath", lockTTLms=30000, lockRetries=2,
            throwErrorWhenLockNotAcquired=False, nextNodes=["try"]),
          N("lockstate", "Lock Machine For State Or Reject", "mutexLock",
            "The same lock as the good counts use, with more retries: a jam's state and fault arrive together, and with two retries one of them was "
            "dropped. On a machine with an order, good counts keep the lock busy, and rejects would fall behind: recording one takes Core about two seconds, so 100 retries wait about half a minute. If it still can't get the lock it "
            "throws an error, so a lost signal shows in the logs.",
            resourceIdTransform="$state.context.signal.edgePath", lockTTLms=30000, lockRetries=100,
            throwErrorWhenLockNotAcquired=True, nextNodes=["try"]),
          N("try", "Try", "tryCatch", "Any error goes to the catch branch, which logs it and still releases the lock.",
            tryNextNodes=["getem"], catchNextNodes=["err"]),
          N("getem", "Get Edge Machine", "query",
            "Finds the EdgeMachine record for the signal's edgePath and the MES Core workunit it belongs to.",
            api="application",
            query=("query ($path: String!) {\n"
                   "  edgeMachine(where: { edgePath: { _eq: $path } }, first: 1, readPreference: primaryPreferred) { edges { node {\n"
                   "    id workunitId integrationProfile edgeState unloadedGoodCount unloadedRejectCount\n"
                   "    workunit { id code productionStateListId changeoverStateListId idleStateListId\n"
                   "      maintenanceStateListId disabledStateListId otherStateListId } } } }\n"
                   "}"),
            variablesTransform="{ \"path\": $state.context.signal.edgePath }", nextNodes=["emctx"]),
          N("emctx", "Keep Edge Machine", "mergeContext", "Adds the record to the context as machine.",
            transform="{ \"machine\": edgeMachine.edges[0].node }", nextNodes=["getcore"]),
          N("getcore", "Get Loaded Order And State Lists", "query",
            "Asks MES Core which order is loaded on the workunit (its production setup output) and which states each of its state lists allows.",
            api="application",
            query=("query ($wu: String!) {\n"
                   "  productionSetupOutput(where: { workunitId: { _eq: $wu } }, first: 1, readPreference: primaryPreferred) { edges { node { id produced scrapped } } }\n"
                   "  stateListState(first: 1000) { edges { node { stateListId stateId plcCode } } }\n"
                   "}"),
            variablesTransform="{ \"wu\": $exists($state.context.machine) ? $state.context.machine.workunitId : \"\" }",
            nextNodes=["decide"]),
          N("decide", "Decide What Happened", "transform",
            "Counter deltas, state translation and fault-to-state lookup, in JSONata. Writes nothing: it only decides.",
            transform=HANDLER, nextNodes=["keep"]),
          N("keep", "Keep Decision", "mergeContext",
            "The switch and the nodes after it read the decision from the context.",
            transform="{ \"decision\": $ }", nextNodes=["fresh"]),
          N("fresh", "Read Record Again", "query",
            "A run can stall in the flow engine for minutes, longer than the lock lives, and then finish with what it read at the start. "
            "Reading the record again just before writing catches that.",
            api="application",
            query=("query ($id: String!) {\n"
                   "  edgeMachine(where: { id: { _eq: $id } }, first: 1, readPreference: primaryPreferred) { edges { node { edgeState } } }\n"
                   "}"),
            variablesTransform="{ \"id\": $state.context.machine.id }",
            nextNodes=["current"]),
          N("current", "Still Current?", "ifElse",
            "Goes on only if nothing changed the record since this run read it, and a count is still under two minutes old. "
            "Otherwise a newer message has already done the work, and writing now would put an older counter back.",
            transform=("(\n  $now := edgeMachine.edges[0].node.edgeState;\n  $then := $state.context.machine.edgeState;\n"
                       "  $sig := $state.context.signal;\n"
                       "  $s := function($v) { $exists($v) ? $string($v) : \"-\" };\n"
                       "  $s($now.counts.GOOD_COUNT) = $s($then.counts.GOOD_COUNT) and $s($now.counts.REJECT_COUNT) = $s($then.counts.REJECT_COUNT) and\n"
                       "  $s($now.lastState) = $s($then.lastState) and $s($now.lastMode) = $s($then.lastMode) and $s($now.lastFault) = $s($then.lastFault) and\n"
                       "  ($not($sig.signal in [\"GOOD_COUNT\", \"REJECT_COUNT\"]) or $toMillis($sig.timestamp) > $millis() - 120000)\n)"),
            onTrueNextNodes=["route"], onFalseNextNodes=["stale"]),
          N("stale", "Log Stale Run", "log", "Nothing is written: a later message carries the same totals.",
            messageTransform=("\"Stale run dropped for \" & $state.context.signal.edgePath & \" \" & $state.context.signal.signal & "
                              "\" sent \" & $state.context.signal.timestamp"),
            # Debug: a busy line drops a few of these a minute, which would bury real warnings in the logs.
            level="Debug", includeContext=False, includePayload=False, nextNodes=["unlock"]),
          N("route", "Route By Kind", "switch",
            "The first branch whose condition is true runs. Branch conditions read the context, not the payload.",
            branches=[
                {"name": "Produce", "transform": "$state.context.decision.kind = \"PRODUCE\"", "nextNodes": ["presave"]},
                {"name": "State", "transform": "$state.context.decision.kind = \"STATE\"", "nextNodes": ["state"]},
                {"name": "Edge state", "transform": "$state.context.decision.kind in [\"UNLOADED\", \"EDGE_STATE\"]",
                 "nextNodes": ["save"]},
                {"name": "Ignore", "transform": "true", "nextNodes": ["unlock"]},
            ]),
          N("presave", "Save Counters First", "mutate",
            "Stores the new counter values before Core is called, so a count is never handed to Core twice, even when Core's answer is lost or slow.",
            api="Application", mutation=SAVE_EDGE,
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.decision.edgeMachine.id },\n"
                                "  \"update\": $sift($state.context.decision.edgeMachine, function($v, $k) { $k != \"id\" }) }] }"),
            nextNodes=["check"]),
          N("check", "Read Counters Back", "query",
            "Reads the EdgeMachine record again, from the primary, to prove the save landed before any units go to Core.",
            api="application",
            query=("query ($id: String!) {\n"
                   "  edgeMachine(where: { id: { _eq: $id } }, first: 1, readPreference: primaryPreferred) { edges { node { edgeState } } }\n"
                   "}"),
            variablesTransform="{ \"id\": $state.context.decision.edgeMachine.id }",
            nextNodes=["landed"]),
          N("landed", "Did The Save Land?", "ifElse",
            "Only a saved counter may be handed to Core. If the stored value is not the one just written, the next signal would "
            "count the same units again, so this one records nothing and says so.",
            transform=("$lookup(edgeMachine.edges[0].node.edgeState.counts, $state.context.signal.signal) = "
                       "$lookup($state.context.decision.edgeMachine.edgeState.counts, $state.context.signal.signal)"),
            onTrueNextNodes=["produce"], onFalseNextNodes=["unsaved"]),
          N("unsaved", "Log Unsaved Counter", "log", "The units in this signal are not recorded; the next signal's delta covers them.",
            messageTransform=("\"Counter save did not land for \" & $state.context.signal.edgePath & \" \" & $state.context.signal.signal & "
                              "\": nothing sent to Core\""),
            level="Error", includeContext=True, includePayload=True, nextNodes=["unlock"]),
          N("produce", "Record Production In Core", "executeFlow",
            "Calls MES Core's productionFunctions flow with PRODUCE: Core writes ProductionHistory and updates the loaded order's counts.",
            flowId="productionFunctions", payloadTransform="$state.context.decision.produce",
            nextNodes=["okprod"]),
          N("okprod", "Did Core Record It?", "ifElse",
            "The counters are already saved, so a refused count is never sent to Core again. The refusal is logged, then the handler checks why.",
            transform="SUCCESS = true", onTrueNextNodes=["unlock"], onFalseNextNodes=["refusedcount"]),
          N("refusedcount", "Log Refused Count", "log", "Core's MESSAGE says why.",
            messageTransform="\"Core refused PRODUCE for \" & $state.context.signal.edgePath & \": \" & MESSAGE",
            level="Warn", includeContext=True, includePayload=True, nextNodes=["whyrefused"]),
          N("whyrefused", "Keep Core's Message", "mergeContext", "The check after the next query reads it.",
            transform="{ \"refusal\": $string(MESSAGE) }", nextNodes=["stillloaded"]),
          N("stillloaded", "Is The Order Still Loaded?", "query",
            "A count can arrive while the order is being unloaded: it was loaded when this run looked, and gone when Core recorded the units. "
            "Reads the order's setup output again, and the units already kept for this machine.",
            api="application",
            query=("query ($output: String!, $id: String!) {\n"
                   "  productionSetupOutput(where: { id: { _eq: $output } }, first: 1, readPreference: primaryPreferred) { edges { node { id } } }\n"
                   "  edgeMachine(where: { id: { _eq: $id } }, first: 1, readPreference: primaryPreferred) { edges { node { id unloadedGoodCount unloadedRejectCount } } }\n"
                   "}"),
            variablesTransform=("{ \"output\": $state.context.decision.produce.REQUEST.DATA.productionSetupOutputId,\n"
                                "  \"id\": $state.context.decision.edgeMachine.id }"),
            nextNodes=["orderleft"]),
          N("orderleft", "Order Unloaded Meanwhile?", "ifElse",
            "Keeps the units as made with no order loaded, but only when the order is gone and Core's message starts with Failed to Produce. Core sends "
            "those before it writes anything. Any other error can come after the write, so keeping the units would count them twice; the log is the record.",
            transform=("$count(productionSetupOutput.edges) = 0 and $count(edgeMachine.edges) = 1 and\n"
                       "$substring($state.context.refusal, 0, 18) = \"Failed to Produce.\""),
            onTrueNextNodes=["keepunits"], onFalseNextNodes=["unlock"]),
          N("keepunits", "Keep Units Without An Order", "mutate",
            "Adds the units to the EdgeMachine record's unloaded count, the same place as units made with no order loaded, so none are lost.",
            api="Application", mutation=SAVE_EDGE,
            variablesTransform=("(\n  $em := edgeMachine.edges[0].node;\n  $out := $state.context.decision.produce.REQUEST.DATA.output;\n"
                                "  { \"payload\": [{ \"where\": { \"id\": $em.id }, \"update\": $exists($out.producedQuantity)\n"
                                "    ? { \"unloadedGoodCount\": $sum([$em.unloadedGoodCount, $out.producedQuantity]) }\n"
                                "    : { \"unloadedRejectCount\": $sum([$em.unloadedRejectCount, $out.scrappedQuantity]) } }] }\n)"),
            nextNodes=["unlock"]),
          N("state", "Change State In Core", "executeFlow",
            "Calls MES Core's workunitFunctions flow with STATE_CHANGE: Core closes the last WorkunitStateHistory and opens a new one.",
            flowId="workunitFunctions", payloadTransform="$state.context.decision.stateChange",
            nextNodes=["okp"]),
          N("okp", "Did Core Accept It?", "ifElse",
            "Core answers { SUCCESS, MESSAGE }. On a refused state change the edge state is not saved, so the next state message retries it.",
            transform="SUCCESS = true", onTrueNextNodes=["save"], onFalseNextNodes=["refused"]),
          N("refused", "Log Core Refusal", "log", "Core's MESSAGE says why, for example a state that isn't on the workunit's list.",
            messageTransform="\"Core refused \" & $state.context.decision.kind & \" for \" & $state.context.signal.edgePath & \": \" & MESSAGE",
            level="Warn", includeContext=True, includePayload=True, nextNodes=["unlock"]),
          N("save", "Save Edge State", "mutate",
            "Stores the last counter values, state, fault and mode on the EdgeMachine record (and any units counted with no order loaded).",
            api="Application", mutation=SAVE_EDGE,
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.decision.edgeMachine.id },\n"
                                "  \"update\": $sift($state.context.decision.edgeMachine, function($v, $k) { $k != \"id\" }) }] }"),
            nextNodes=["unlock"]),
          N("err", "Log Handler Error", "log", "Logs the failure with the context, then falls through to the unlock.",
            messageTransform="\"Signal handler failed for \" & $state.context.signal.edgePath & \": \" & $state.lastError.message",
            level="Error", includeContext=True, includePayload=False, nextNodes=["unlock"]),
          N("unlock", "Unlock Machine", "mutexUnlock", "Releases the lock taken at the start, on every path.",
            nextNodes=[]),
      ] + end_run(N), "solution/flows/system", lab="Labs 5 to 7")

# =====================================================================================
# DOCUMENT FLOWS (react to data changes on the backend)
# =====================================================================================

DURATION_SECONDS = r'''$secs := function($d) {(
    $g := $match($d ? $d : "", /PT(?:([\d.]+)H)?(?:([\d.]+)M)?(?:([\d.]+)S)?/)[0].groups;
    $n := function($s) { $s ? $number($s) : 0 };
    $n($g[0]) * 3600 + $n($g[1]) * 60 + $n($g[2])
  )};'''

build("mesDevCourseDocOrderDownload", "Document 01 - Order Download Handshake", "Document",
      "When MES Core loads an order onto a workunit, writes the order context to the machine (golden standard G7 and G8).",
      [
          N("src", "Order Loaded On A Workunit", "dataChanges",
            "MES Core's dispatch LOAD creates a ProductionSetupOutput for the workunit: that is the moment the order starts there.",
            api="Application", type="ProductionSetupOutput", operations=["Create"], nextNodes=["ctx"]),
          N("ctx", "Keep Setup Output", "setContext", "A data change message carries value.before and value.after.",
            transform="{ \"output\": value.after }", nextNodes=["q"]),
          N("q", "Get Machine, Device And Order", "query",
            "The workunit's primary WorkunitDevice is the gateway device; EdgeMachine says whether it follows the standard. Its subscriptions are named with the standard path, so the Health.Heartbeat one tells where the machine's MES tags are.",
            api="application",
            query=("query ($wu: String!, $dist: String!) {\n"
                   "  workunit(where: { id: { _eq: $wu } }, first: 1) { edges { node { id idealDuration } } }\n"
                   "  workunitDevice(where: { workunitId: { _eq: $wu }, primary: { _eq: true } }, first: 1) { edges { node { deviceId } } }\n"
                   "  edgeMachine(where: { workunitId: { _eq: $wu } }, first: 1) { edges { node { integrationProfile edgePath } } }\n"
                   "  deviceSubscription(where: { id: { _endsWith: \".Health.Heartbeat\" } }, first: 50) { edges { node { id configuration } } }\n"
                   "  workOrderProcessDistribution(where: { id: { _eq: $dist } }, first: 1) { edges { node {\n"
                   "    workOrderProcess { workOrder { number product { code } } } } } }\n"
                   "}"),
            variablesTransform="{ \"wu\": $state.context.output.workunitId, \"dist\": $state.context.output.workOrderProcessDistributionId }",
            nextNodes=["shape"]),
          N("shape", "Shape Order Context", "transform",
            "Flattens the answer and converts the workunit's ideal duration (ISO 8601, such as PT1.5S) to seconds.",
            transform=("(\n  " + DURATION_SECONDS + "\n"
                       "  $wo := workOrderProcessDistribution.edges[0].node.workOrderProcess.workOrder;\n"                       "  /* M2's Health.Heartbeat subscription points at its Mes/Heartbeat node; the order tags sit next to it. */\n"
                       "  $hb := $replace(edgeMachine.edges[0].node.edgePath, \"/\", \".\") & \".Health.Heartbeat\";\n"
                       "  {\n"
                       "    \"deviceId\": workunitDevice.edges[0].node.deviceId,\n"
                       "    \"profile\": edgeMachine.edges[0].node.integrationProfile,\n"
                       "    \"orderNumber\": $string($wo.number),\n"
                       "    \"productCode\": $wo.product.code,\n"
                       "    \"idealCycleTimeSeconds\": $secs(workunit.edges[0].node.idealDuration),\n"
                       "    \"tagBase\": $replace(deviceSubscription.edges.node[id = $hb][0].configuration.nodes[0], /Heartbeat$/, \"\")\n"
                       "  }\n)"),
            nextNodes=["keep"]),
          N("keep", "Keep Order Context", "mergeContext", "The device write and both logs read it from the context.",
            transform="{ \"order\": $ }", nextNodes=["can"]),
          N("can", "Machine Can Take Orders?", "ifElse",
            "MAPPED machines have no order tags; the MES keeps the context instead.",
            transform="$state.context.order.profile = \"STANDARD\" and $exists($state.context.order.deviceId) and $exists($state.context.order.tagBase)",
            onTrueNextNodes=["write"], onFalseNextNodes=["skip"]),
          N("write", "Write Order Context", "mutate",
            "Writes the order tags, then OrderReq, in the machine's Mes folder with the OPC UA driver's write function (opcuaWrite): one entry per node, each with its OPC UA data type.",
            api="Application",
            mutation="mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }",
            variablesTransform=("(\n  $o := $state.context.order;\n  { \"p\": { \"deviceId\": $o.deviceId, \"functionId\": \"opcuaWrite\", \"functionTimeoutSeconds\": 10,\n"
                                "    \"request\": [\n"
                                "      { \"nodeId\": $o.tagBase & \"OrderNumber\", \"value\": $o.orderNumber, \"dataType\": \"String\" },\n"
                                "      { \"nodeId\": $o.tagBase & \"OrderProduct\", \"value\": $o.productCode, \"dataType\": \"String\" },\n"
                                "      { \"nodeId\": $o.tagBase & \"OrderIdealCycleTime\", \"value\": $o.idealCycleTimeSeconds, \"dataType\": \"Float\" },\n"
                                "      { \"nodeId\": $o.tagBase & \"OrderReq\", \"value\": true, \"dataType\": \"Boolean\" }\n"
                                "    ] } }\n)"),
            nextNodes=["ok"]),
          N("ok", "Log Download", "log", "The machine acknowledges on OrderAck (subscribed as Mes/OrderAck), which the handler sees as ORDER_ACK.",
            messageTransform="\"Order \" & $state.context.order.orderNumber & \" downloaded\"", level="Info",
            includeContext=False, includePayload=True, nextNodes=[]),
          N("skip", "Log Skipped", "log", "No primary device, no Health.Heartbeat subscription to find the tags by, or a MAPPED machine: nothing to write.",
            messageTransform="\"Order \" & $state.context.order.orderNumber & \" kept in MES only\"",
            level="Info", includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/flows/document", lab="Lab 5")

# =====================================================================================
# SYSTEM FLOWS (scheduled)
# =====================================================================================

SHIFT_WINDOWS = r"""(
  /* How far back to look for shifts that ended. The flow runs every hour; 65 minutes overlaps a little. */
  $lookbackMinutes := 65;
  $tz := setting.edges[0].node.defaultValue;
  $zone := $tz ? $tz : "UTC";
  $now := $millis();
  $since := $now - $lookbackMinutes * 60000;
  $ms := function($t) { $toMillis($moment($t).toISOString()) };
  /* Each workunit names its schedule group, so machines on different shift patterns get their own shifts. */
  $units := workunit.edges.node;
  [$distinct($units.scheduleGroupId[$]).(
    $groupId := $;
    /* A group with no shifts means planned 24/7: use MES Core's Default group, whose one shift runs around the clock. */
    $hasShifts := $count($units[scheduleGroupId = $groupId].scheduleGroup.schedules.edges.node.scheduleEvents.edges.node) > 0;
    $group := $scheduleGroup($hasShifts ? $groupId : "default");
    /* The whole shifts that touch the look-back. Fuuz expands the rules, in plant time. */
    $group.getCurrentSchedules($fromMillis($since), $fromMillis($now), { "inclusive": true }).(
      $shift := $;
      $first := $ms($shift.range.start);
      $last := $ms($shift.range.end);
      /* Fuuz joins the back-to-back days of a 24-hour shift into one long range: cut it into days, one result each. */
      [0..$floor(($last - $first) / 86400000)].(
        $day := $;
        $start := $ms($moment($fromMillis($first)).tz($zone).add($day, "days"));
        $end := $min([$last, $ms($moment($fromMillis($first)).tz($zone).add($day + 1, "days"))]);
        $start < $end and $end <= $now and $end > $since ? (
          /* The part of the shift the calendar makes available: breaks and holidays are already taken out. */
          $available := [$group.getAvailabilityBetween($fromMillis($start), $fromMillis($end))[scheduleId = $shift.scheduleId].(
            $from := $max([$ms(range.start), $start]);
            $to := $min([$ms(range.end), $end]);
            $to > $from ? { "start": $fromMillis($from), "end": $fromMillis($to) }
          )];
          /* No available time (a holiday) means no OEE for that shift. */
          $count($available) > 0 ? {
            "scheduleGroupId": $groupId,
            "scheduleId": $shift.scheduleId,
            "shiftDate": $moment($fromMillis($start)).tz($zone).format("YYYY-MM-DD"),
            "windowStart": $fromMillis($start),
            "windowEnd": $fromMillis($end),
            "available": $available
          }
        )
      )
    )
  )]
)"""

OEE_JS = js(r"""
// OEE per workunit per shift window (Lab 8), from MES Core's own histories. ISO 22400 style:
//   available time          = the shift's time in the workunit's schedule group, without its breaks and holidays;
//                             around the clock when that group has no shifts (planned 24/7)
//   planned production time = available time - time in Planned Downtime states
//   run time                = time in Running states
//   availability = run time / planned production time
//   performance  = (ideal cycle time x units) / run time
//   quality      = good / (good + scrap)
// Performance is saved as 100% at most, so one wrong cycle time can't lift OEE. The dashboard works out the real figure
// from the saved counts, cycle time and run time, and flags it when it is over 100%.
// Only available time counts, for states and for units, so work during a break changes nothing.
// A state lasts until its end time or the workunit's next state, whichever comes first, so no time counts twice.
const windows = $state.context.windows;
const units = $.workunit.edges.map(e => e.node);
const states = $.workunitStateHistory.edges.map(e => e.node);
// A machine can stay in one state for days: the state it is in now counts however long ago it began.
const known = new Set(states.map(s => s.id));
units.forEach(wu => {
  const s = wu.currentStateHistory;
  if (s && !known.has(s.id)) states.push({ ...s, workunitId: wu.id });
});
const prod = $.productionHistory.edges.map(e => e.node);
// One result per machine, shift and date is allowed (unique index). A row someone added under another id keeps that id.
const saved = {};
$.oeeShiftResult.edges.forEach(e => {
  saved[`${e.node.workunitId}_${e.node.scheduleId}_${String(e.node.shiftDate).slice(0, 10)}`] = e.node.id;
});
const clip = (a, b, s, e) => Math.max(0, Math.min(b, e) - Math.max(a, s));
function seconds(d) {
  const m = /PT(?:([\d.]+)H)?(?:([\d.]+)M)?(?:([\d.]+)S)?/.exec(d || '') || [];
  return (+(m[1] || 0)) * 3600 + (+(m[2] || 0)) * 60 + (+(m[3] || 0));
}
const results = [];
for (const w of windows) {
  const available = w.available.map(a => [Date.parse(a.start), Date.parse(a.end)]);
  const availableSeconds = available.reduce((t, [s, e]) => t + (e - s) / 1000, 0);
  for (const wu of units.filter(u => u.scheduleGroupId === w.scheduleGroupId)) {
    const mine = states.filter(s => s.workunitId === wu.id).sort((a, b) => Date.parse(a.occurAt) - Date.parse(b.occurAt));
    let planned = 0, run = 0;
    mine.forEach((s, i) => {
      const from = Date.parse(s.occurAt);
      const to = Math.min(s.endAt ? Date.parse(s.endAt) : Infinity, mine[i + 1] ? Date.parse(mine[i + 1].occurAt) : Infinity,
        Date.now());
      const secs = available.reduce((t, [s, e]) => t + clip(from, to, s, e) / 1000, 0);
      const cat = s.state && s.state.stateCategoryId;
      if (cat === 'Planned Downtime') planned += secs;
      else if (cat === 'Running') run += secs;
    });
    const counts = prod.filter(p => p.workunitId === wu.id &&
      available.some(([s, e]) => Date.parse(p.occurAt) >= s && Date.parse(p.occurAt) < e));
    const good = counts.filter(p => !p.scrap).reduce((t, p) => t + p.quantity, 0);
    const scrap = counts.filter(p => p.scrap).reduce((t, p) => t + p.quantity, 0);
    const ideal = seconds(wu.idealDuration);
    const ppt = Math.max(0, availableSeconds - planned);
    const total = good + scrap;
    const availability = ppt > 0 ? Math.min(1, run / ppt) : 0;
    const performance = run > 0 ? Math.min(1, ideal * total / run) : 0;
    const quality = total > 0 ? good / total : 0;
    const key = `${wu.id}_${w.scheduleId}_${w.shiftDate}`;
    results.push({
      id: saved[key] || key,
      workunitId: wu.id, scheduleId: w.scheduleId, shiftDate: w.shiftDate,
      windowStart: w.windowStart, windowEnd: w.windowEnd,
      plannedProductionSeconds: ppt, downtimeSeconds: Math.max(0, ppt - run), goodCount: good, scrapCount: scrap,
      idealCycleTimeSeconds: ideal, availability, performance, quality, oee: availability * performance * quality
    });
  }
}
return results;
""")

build("mesDevCourseSysOeeShiftRollup", "System 01 - OEE Shift Rollup", "System",
      "Every hour, computes OEE for each workunit for any shift that just ended, from its schedule group and MES Core's histories, and upserts OeeShiftResult.",
      [
          N("src", "Hourly At 5 Past", "schedule", "Configure the schedule as hourly at minute 5.", nextNodes=["shifts"]),
          N("shifts", "Get Schedule Groups", "query",
            "Each workunit has a schedule group, which holds its shifts, breaks and holidays. A group with no shifts means planned 24/7. Also reads the plant's time zone, for the shift date.",
            api="application",
            query=("query { workunit(where: { active: { _eq: true } }, first: 500) { edges { node { scheduleGroupId\n"
                   "    scheduleGroup { schedules(first: 50) { edges { node { scheduleEvents(first: 1) { edges { node { id } } } } } } } } } }\n"
                   "  setting(where: { id: { _eq: \"TimeZone\" } }, first: 1) { edges { node { defaultValue } } } }"),
            variablesTransform="{}", nextNodes=["win"]),
          N("win", "Shifts That Just Ended", "transform",
            "Asks each schedule group for the shifts that ended in the last hour ($scheduleGroup, getCurrentSchedules) and for the time each one was available (getAvailabilityBetween). A group with no shifts uses MES Core's 24-hour shift.",
            transform=SHIFT_WINDOWS, nextNodes=["any"]),
          N("any", "Any Windows?", "when", "Most hours no shift has ended: the flow stops here.",
            transform="$count($) > 0", nextNodes=["ctx"]),
          N("ctx", "Keep Windows", "setContext", "The next query replaces the payload, so the windows go to the context.",
            transform="{ \"windows\": $ }", nextNodes=["data"]),
          N("data", "Get State And Production History", "query",
            "Reads MES Core's WorkunitStateHistory and ProductionHistory around the windows, and the state each workunit is in now (currentStateHistory), which may have begun days ago. States that began before a window are clipped to it.",
            api="application",
            query=("query ($from: DateTime!, $to: DateTime!, $since: DateTime!, $dates: [Date!]!) {\n"
                   "  workunit(where: { active: { _eq: true } }, first: 500) { edges { node { id idealDuration scheduleGroupId\n"
                   "    currentStateHistory { id occurAt endAt state { stateCategoryId } } } } }\n"
                   "  workunitStateHistory(where: { occurAt: { _lt: $to }, _or: [{ occurAt: { _gte: $since } }, { endAt: { _gt: $from } }] }, first: 10000) { edges { node {\n"
                   "    id workunitId occurAt endAt state { stateCategoryId } } } }\n"
                   "  productionHistory(where: { occurAt: { _gte: $from, _lt: $to } }, first: 50000) { edges { node {\n"
                   "    workunitId occurAt quantity scrap } } }\n"
                   "  oeeShiftResult(where: { shiftDate: { _in: $dates } }, first: 2000) { edges { node { id workunitId scheduleId shiftDate } } }\n"
                   "}"),
            variablesTransform=("( $s := $min($.windowStart.$toMillis($)); $e := $max($.windowEnd.$toMillis($));\n"
                                "  { \"from\": $fromMillis($s), \"to\": $fromMillis($e), \"since\": $fromMillis($s - 86400000),\n"
                                "    \"dates\": [$distinct($.shiftDate)] } )"),
            nextNodes=["oee"]),
          N("oee", "Compute OEE", "javascriptTransform",
            "Available time comes from the schedule group, run time from the state history. Students: compare with Core's ProductionRun OEE.",
            transform=OEE_JS, nextNodes=["save"]),
          N("save", "Upsert OEE Results", "mutate", "The id is workunit + shift + date, so reruns overwrite. A row that already exists for that machine, shift and date keeps its own id.",
            api="Application",
            mutation="mutation ($payload: [OeeShiftResultUpsertPayloadInput!]!) { upsertOeeShiftResult(payload: $payload) { id oee } }",
            variablesTransform="{ \"payload\": [$.{ \"where\": { \"id\": id }, \"create\": $, \"update\": $sift($, function($v, $k) { $k != \"id\" }) }] }",
            nextNodes=["done"]),
          N("done", "Log Results", "log", "One line per run: how many workunit-shift results were written.",
            messageTransform="$string($count(upsertOeeShiftResult)) & \" OEE shift results upserted\"",
            level="Info", includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/flows/system", lab="Lab 8")

# =====================================================================================
# INTEGRATION FLOWS (SAP S/4HANA through the gateway, Lab 9)
# =====================================================================================

# The ERP is Kojo's SAP S/4HANA simulator (sap-s4hana), reached through its package's HTTP Client device (simsSapS4) on the
# gateway, so the cloud application needs no tunnel into the plant. OData V2 over the released APIs, sap-client 100.
ERP_HTTP = r"""
  $odata := "/sap/opu/odata/sap/";
  /* One call through the gateway's HTTP Client device. The driver answers a non-2xx status as an error that
     still carries the response, so both paths end in { status, headers, body }. */
  $http := function($method, $path, $headers, $body) { (
    $x := $executeDeviceFunction({ "deviceId": "simsSapS4", "functionId": "HTTPRequest", "functionTimeoutSeconds": 30,
      "request": $merge([{ "type": $method, "path": $path, "headers": $headers, "responseType": "text" },
                         $exists($body) ? { "data": $string($body) } : {}]) });
    $res := $type($x.error) = "object" and $exists($x.error.jse_info.response) ? $x.error.jse_info.response : $x.response;
    $x.error and $not($exists($res.statusCode)) ? $error($method & " " & $path & ": " & $string($x.error)) : (
      $text := $type($res.body) = "string" ? $res.body : $type($res.data) = "string" ? $res.data : undefined;
      { "status": $res.statusCode, "headers": $res.headers,
        "body": $type($res.body) = "object" ? $res.body : $exists($text) and $substring($trim($text), 0, 1) = "{" ? $eval($text) : undefined }
    )
  ) };
  $ok := function($r) { $r.status >= 200 and $r.status < 300 };
  $sapError := function($r) { "HTTP " & $r.status & ": " & ($exists($r.body.error) ? $r.body.error.message.value : "no answer") };
"""

# ERP material number -> MES Core product: the ERP's plant 1000 makes materials 100001 and 100002 on what the MES
# calls Line 1. A cross-reference like this is part of every ERP integration; in a real plant it lives on the
# product master.
ERP_MATERIALS = '{ "100001": "SPARK-12", "100002": "SPARK-24" }'

build("mesDevCourseIntErpPullOrders", "Integration 01 - ERP Work Order Pull", "Integration",
      "Every 5 minutes, pulls released production orders from SAP S/4HANA and creates any MES Core work orders that don't exist yet.",
      [
          N("src", "Every 5 Minutes", "schedule", "Configure the schedule as every 5 minutes.", nextNodes=["try"]),
          N("try", "Try", "tryCatch", "If the ERP is down, the catch branch logs it and the next run tries again.",
            tryNextNodes=["get"], catchNextNodes=["err"]),
          N("get", "Get Released Orders", "transform",
            "GET A_ProductionOrder_2 for plant 1000 with its status, through the simsSapS4 HTTP Client device on the gateway. Keeps orders whose system status includes REL and not TECO or DLV, for a material Line 1 makes.",
            transform=("(" + ERP_HTTP + "\n"
                       "  $MATERIALS := " + ERP_MATERIALS + ";\n"
                       "  $r := $http(\"GET\", $odata & \"API_PRODUCTION_ORDER_2_SRV/A_ProductionOrder_2?$filter=\" &\n"
                       "        $encodeUrlComponent(\"ProductionPlant eq '1000'\") & \"&$expand=to_ProductionOrderStatus&sap-client=100\", {}, undefined);\n"
                       "  $ok($r) ? [$r.body.d.results[$exists($lookup($MATERIALS, Material))].(\n"
                       "    $st := to_ProductionOrderStatus.results[IsUserStatus = false].StatusShortName;\n"
                       "    \"REL\" in $st and $not(\"TECO\" in $st) and $not(\"DLV\" in $st) ? {\n"
                       "      \"order\": ManufacturingOrder, \"product\": $lookup($MATERIALS, Material), \"quantity\": $number(TotalQuantity),\n"
                       "      \"start\": $fromMillis($number($match(MfgOrderPlannedStartDate, /-?[0-9]+/)[0].match))\n"
                       "    } : undefined\n"
                       "  )] : $error(\"ERP order pull failed: \" & $sapError($r))\n)"),
            nextNodes=["ctx"]),
          N("ctx", "Keep ERP Orders", "setContext", "The ERP's orders go to the context before the MES query replaces the payload.",
            transform="{ \"erp\": $type($) = \"array\" ? $ : $exists($) ? [$] : [] }", nextNodes=["q"]),
          N("q", "Get Existing Orders And Products", "query",
            "ERP order numbers are kept in WorkOrder.externalId; the material cross-reference names the product.",
            api="application",
            query=("query ($ext: [String!]!, $products: [String!]!) {\n"
                   "  workOrder(where: { externalId: { _in: $ext } }, first: 1000) { edges { node { externalId } } }\n"
                   "  product(where: { code: { _in: $products } }, first: 1000) { edges { node { id code } } }\n"
                   "}"),
            variablesTransform="{ \"ext\": [$state.context.erp.order], \"products\": [$state.context.erp.product] }",
            nextNodes=["map"]),
          N("map", "Map New Orders", "transform",
            "The mapping students write by hand in Lab 9: ERP fields on the left, MES Core on the right.",
            transform=("(\n"
                       "  $have := workOrder.edges.node.externalId;\n"
                       "  $prod := product.edges.node;\n"
                       "  [$state.context.erp[$not(order in $have)].(\n"
                       "    $o := $;   /* keep the order: inside $prod[...] a bare field name reads the product */\n"
                       "    {\n"
                       "    \"create\": {\n"
                       "      \"number\": order,\n"
                       "      \"externalId\": order,\n"
                       "      \"productId\": $prod[code = $o.product].id,\n"
                       "      \"quantity\": quantity,\n"
                       "      \"scheduledStartAt\": start,\n"
                       "      \"workOrderStatusId\": \"Planned\",\n"
                       "      \"active\": true\n"
                       "    }\n"
                       "    }\n"
                       "  )]\n"
                       ")"),
            nextNodes=["any"]),
          N("any", "Anything New?", "when", "Nothing new: the flow stops here.", transform="$count($) > 0",
            nextNodes=["create"]),
          N("create", "Create Orders", "mutate",
            "New orders arrive Planned; a planner releases them to the line from the Release Orders action.",
            api="Application",
            mutation="mutation ($payload: [WorkOrderCreatePayloadInput!]!) { createWorkOrder(payload: $payload) { id number externalId } }",
            variablesTransform="{ \"payload\": $ }", nextNodes=["log"]),
          N("log", "Log Created", "log", "One line per run that created orders.",
            messageTransform="$string($count(createWorkOrder)) & \" orders created from ERP\"",
            level="Info", includeContext=False, includePayload=False, nextNodes=[]),
          N("err", "Log ERP Error", "log", "The error text is in $state.lastError.",
            messageTransform="\"ERP pull failed: \" & $state.lastError.message",
            level="Error", includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/flows/integration", lab="Lab 9")

build("mesDevCourseIntErpPostCompletion", "Integration 02 - ERP Completion Post", "Integration",
      "When an ERP work order is complete in MES Core and off the machine, confirms its good and scrap quantities on the SAP S/4HANA production order.",
      [
          N("src", "Work Order Updated", "dataChanges", "Fires on every WorkOrder update; the gate below picks the completions.",
            api="Application", type="WorkOrder", operations=["Update"], nextNodes=["gate"]),
          N("gate", "ERP Order Just Completed?", "when",
            "Status moved to Complete, the order came from the ERP, and it hasn't been posted yet. MES Core sets Complete by itself as soon as "
            "the ordered quantity is reached, while the machine may still be running the order.",
            transform=("value.after.workOrderStatusId = \"Complete\" and value.before.workOrderStatusId != \"Complete\" "
                       "and $exists(value.after.externalId) and $not($exists(value.after.customData.erpSyncedAt))"),
            nextNodes=["idwo"]),
          N("idwo", "Keep Completed Order Id", "setContext", "Which order to check.",
            transform="{ \"orderId\": value.after.id }", nextNodes=["lock"]),
          N("srcout", "Run Ended", "dataChanges",
            "MES Core deletes the workunit's ProductionSetupOutput when the operator ends the run: from then on no more units are counted.",
            api="Application", type="ProductionSetupOutput", operations=["Delete"], nextNodes=["qdist"]),
          N("qdist", "Get Order Of The Run", "query", "The deleted record names the distribution; the distribution leads to the order.",
            api="application",
            query=("query ($dist: ID!) {\n"
                   "  workOrderProcessDistribution(where: { id: { _eq: $dist } }, first: 1) { edges { node { workOrderProcess { workOrderId } } } }\n"
                   "}"),
            variablesTransform="{ \"dist\": value.before.workOrderProcessDistributionId }", nextNodes=["idrun"]),
          N("idrun", "Keep Run Order Id", "setContext", "Which order to check.",
            transform="{ \"orderId\": workOrderProcessDistribution.edges[0].node.workOrderProcess.workOrderId }", nextNodes=["lock"]),
          N("lock", "Lock Order", "mutexLock",
            "Finishing an order can complete it and end its run at the same moment. One at a time, so SAP never gets two confirmations.",
            resourceIdTransform="\"erpCompletion/\" & $state.context.orderId", lockTTLms=120000, lockRetries=20,
            throwErrorWhenLockNotAcquired=True, nextNodes=["try"]),
          N("try", "Try", "tryCatch", "If the confirmation fails, the order isn't marked, and the catch branch still releases the lock.",
            tryNextNodes=["getwo"], catchNextNodes=["err"]),
          N("getwo", "Get Order Now", "query",
            "Reads the order again inside the lock, with the machines it is still loaded on.",
            api="application",
            query=("query ($wo: String!) {\n"
                   "  workOrder(where: { id: { _eq: $wo } }, first: 1, readPreference: primaryPreferred) { edges { node {\n"
                   "    id externalId customData workOrderStatusId\n"
                   "    workOrderProcesses { edges { node { workOrderProcessDistributions { edges { node {\n"
                   "      productionSetupOutputs { edges { node { id } } } } } } } } } } } }\n"
                   "}"),
            variablesTransform="{ \"wo\": $state.context.orderId }", nextNodes=["ctx"]),
          N("ctx", "Keep Order", "setContext", "The order, and how many machines still have it loaded.",
            transform=("(\n"
                       "  $o := workOrder.edges[0].node;\n"
                       "  { \"orderId\": $o.id, \"order\": $o,\n"
                       "    \"loaded\": $count($o.workOrderProcesses.edges.node.workOrderProcessDistributions.edges.node.productionSetupOutputs.edges.node.id) }\n"
                       ")"),
            nextNodes=["ready"]),
          N("ready", "Complete And Off The Machine?", "ifElse",
            "Post only the final quantity: complete, from the ERP, not posted yet, and no longer loaded. Otherwise the other trigger posts it later.",
            transform=("$state.context.order.workOrderStatusId = \"Complete\" and $exists($state.context.order.externalId) "
                       "and $state.context.order.externalId != null\n"
                       "  and $not($exists($state.context.order.customData.erpSyncedAt)) and $state.context.loaded = 0"),
            onTrueNextNodes=["q"], onFalseNextNodes=["unlock"]),
          N("q", "Get Production History", "query",
            "MES Core keeps every good and scrap record in ProductionHistory, linked to the order through its distributions.",
            api="application",
            query=("query ($wo: String!) {\n"
                   "  productionHistory(where: { workOrderProcessDistribution: { workOrderProcess: { workOrderId: { _eq: $wo } } } }, first: 50000) {\n"
                   "    edges { node { quantity scrap } } }\n"
                   "}"),
            variablesTransform="{ \"wo\": $state.context.order.id }", nextNodes=["sum"]),
          N("sum", "Total Good And Scrap", "transform", "Sums the records; $sum of nothing would be undefined, so count first.",
            transform=("(\n"
                       "  $r := productionHistory.edges.node;\n"
                       "  {\n"
                       "    \"goodQuantity\": $count($r[scrap = false]) > 0 ? $sum($r[scrap = false].quantity) : 0,\n"
                       "    \"scrapQuantity\": $count($r[scrap = true]) > 0 ? $sum($r[scrap = true].quantity) : 0\n"
                       "  }\n"
                       ")"),
            nextNodes=["post"]),
          N("post", "Confirm In ERP", "transform",
            "Reads the order's operations, fetches a CSRF token and posts a final confirmation of the last operation (ProdnOrdConf2) with the good and scrap totals, through the simsSapS4 device.",
            transform=("(" + ERP_HTTP + "\n"
                       "  $n := $state.context.order.externalId;\n"
                       "  $good := goodQuantity; $scrap := scrapQuantity;\n"
                       "  $o := $http(\"GET\", $odata & \"API_PRODUCTION_ORDER_2_SRV/A_ProductionOrder_2('\" & $n & \"')?$expand=to_ProductionOrderOperation&sap-client=100\", {}, undefined);\n"
                       "  $ok($o) ? (\n"
                       "    $ops := $o.body.d.to_ProductionOrderOperation.results.ManufacturingOrderOperation;\n"
                       "    $svc := $odata & \"API_PROD_ORDER_CONFIRMATION_2_SRV/\";\n"
                       "    $t := $http(\"GET\", $svc & \"?sap-client=100\", { \"x-csrf-token\": \"Fetch\" }, undefined);\n"
                       "    $tok := $lookup($t.headers, \"x-csrf-token\");\n"
                       "    $sc := $lookup($t.headers, \"set-cookie\");\n"
                       "    $cookie := $join([($type($sc) = \"array\" ? $sc : [$sc]).$trim($substringBefore($, \";\"))], \"; \");\n"
                       "    $r := $http(\"POST\", $svc & \"ProdnOrdConf2?sap-client=100\",\n"
                       "      { \"x-csrf-token\": $type($tok) = \"array\" ? $tok[0] : $tok, \"Cookie\": $cookie, \"Content-Type\": \"application/json\" },\n"
                       "      { \"OrderID\": $n, \"OrderOperation\": $ops[-1], \"ConfirmationYieldQuantity\": $string($good),\n"
                       "        \"ConfirmationScrapQuantity\": $string($scrap), \"IsFinalConfirmation\": true });\n"
                       "    $ok($r) ? { \"confirmation\": $r.body.d.ConfirmationGroup } : $error(\"ERP confirmation failed: \" & $sapError($r))\n"
                       "  ) : $error(\"Reading ERP order \" & $n & \" failed: \" & $sapError($o))\n)"),
            nextNodes=["mark"]),
          N("mark", "Mark Synced", "mutate",
            "Core's WorkOrder has no ERP fields of its own, so the sync time goes in customData, merged with what is there.",
            api="Application",
            mutation="mutation ($payload: [WorkOrderUpdatePayloadInput!]!) { updateWorkOrder(payload: $payload) { id } }",
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.order.id }, \"update\": { \"customData\":\n"
                                "  $merge([$type($state.context.order.customData) = \"object\" ? $state.context.order.customData : {}, { \"erpSyncedAt\": $now() }]) } }] }"),
            nextNodes=["done"]),
          N("done", "Log Posted", "log", "Records that the ERP has the completion.",
            messageTransform="\"Completion confirmed in ERP for \" & $state.context.order.externalId",
            level="Info", includeContext=False, includePayload=False, nextNodes=["unlock"]),
          N("err", "Log ERP Error", "log", "Not marked synced: open the order in Core and complete it again to retry.",
            messageTransform="\"ERP completion failed for \" & $state.context.orderId & \": \" & $state.lastError.message",
            level="Error", includeContext=False, includePayload=False, nextNodes=["unlock"]),
          N("unlock", "Unlock Order", "mutexUnlock", "Releases the lock, on every path.", nextNodes=[]),
      ], "solution/flows/integration", lab="Lab 9")

# =====================================================================================
# SCREEN FLOWS (run in the browser from screen actions)
# =====================================================================================

build("mesDevCourseScreenReleaseOrders", "Screen 01 - Release Work Orders", "Screen",
      "Releases the selected Planned work orders to Line 1's constraint workunit (M2) in MES Core.",
      [
          N("src", "Request", "request", "Called by the Release button with { ids: [...] }.", nextNodes=["ctx"]),
          N("ctx", "Set Context", "setContext", "Keeps the request; later nodes read ids from the context.",
            transform="$", nextNodes=["any"]),
          N("any", "Anything Selected?", "ifElse", "Guards against an empty selection.", transform="$count(ids) > 0",
            onTrueNextNodes=["confirm"], onFalseNextNodes=["none"]),
          N("none", "Nothing Selected", "snackbar", "Tells the planner what to do.",
            messageTransform="\"Select at least one planned order\"", variant="warning", nextNodes=[]),
          N("confirm", "Confirm Release", "confirm", "Releasing sends work to the floor, so it asks first.",
            titleTransform="\"Release orders\"",
            messageTransform="\"Release \" & $count($state.context.ids) & \" order(s) to the floor?\"",
            onConfirmNextNodes=["q"], onDeclineNextNodes=[]),
          N("q", "Get Planned Orders And The Constraint", "query",
            "Only Planned orders can be released. Orders run on the line's constraint workunit.",
            api="application",
            query=("query ($ids: [ID!]!) {\n"
                   "  workOrder(where: { id: { _in: $ids }, workOrderStatusId: { _eq: \"Planned\" } }, first: 500) { edges { node { id number quantity } } }\n"
                   "  workunit(where: { workcenterId: { _eq: \"LINE1\" }, constraint: { _eq: true } }, first: 1) { edges { node { id unitPerCycle } } }\n"
                   "}"),
            variablesTransform="{ \"ids\": $state.context.ids }", nextNodes=["build"]),
          N("build", "Build Operation And Dispatch", "transform",
            "MES Core runs orders through operations (WorkOrderProcess) dispatched to workunits (WorkOrderProcessDistribution). One operation, one dispatch, per order.",
            transform=("(\n"
                       "  $wu := workunit.edges[0].node;\n"
                       "  $orders := workOrder.edges.node;\n"
                       "  {\n"
                       "    \"ops\": [$orders.{ \"where\": { \"id\": id & \"-10\" }, \"create\": { \"id\": id & \"-10\", \"workOrderId\": id,\n"
                       "      \"sequence\": 10, \"processId\": \"Default\", \"active\": true }, \"update\": { \"active\": true } }],\n"
                       "    \"dists\": [$orders.{ \"where\": { \"id\": id & \"-10-\" & $wu.id }, \"create\": { \"id\": id & \"-10-\" & $wu.id,\n"
                       "      \"name\": number & \" \" & $wu.id, \"workOrderProcessId\": id & \"-10\", \"workunitId\": $wu.id,\n"
                       "      \"quantity\": quantity, \"unitPerCycle\": $wu.unitPerCycle ? $wu.unitPerCycle : 1, \"dispatchSequence\": 1,\n"
                       "      \"distributionStatusId\": \"Released\", \"active\": true }, \"update\": { \"distributionStatusId\": \"Released\" } }],\n"
                       "    \"orders\": [$orders.{ \"where\": { \"id\": id }, \"update\": { \"workOrderStatusId\": \"Released\" } }]\n"
                       "  }\n"
                       ")"),
            nextNodes=["upd"]),
          N("upd", "Release", "mutate",
            "One request: upsert operations and dispatches, then mark the orders Released. Core's control panel can now load them on M2.",
            api="Application",
            mutation=("mutation ($ops: [WorkOrderProcessUpsertPayloadInput!]!, $dists: [WorkOrderProcessDistributionUpsertPayloadInput!]!,\n"
                      "  $orders: [WorkOrderUpdatePayloadInput!]!) {\n"
                      "  upsertWorkOrderProcess(payload: $ops) { id }\n"
                      "  upsertWorkOrderProcessDistribution(payload: $dists) { id }\n"
                      "  updateWorkOrder(payload: $orders) { id }\n"
                      "}"),
            variablesTransform="$", nextNodes=["ok"]),
          N("ok", "Released", "snackbar", "Confirms how many orders went out.",
            messageTransform="$string($count(updateWorkOrder)) & \" order(s) released\"",
            variant="success", nextNodes=["refresh"]),
          N("refresh", "Refresh Table", "searchTable", "Reloads the work order table so the new status shows.",
            elementName="WorkOrderTable", searchTransform="{}", nextNodes=[]),
      ], "solution/flows/screen", lab="Lab 3")


OEE_TODAY = '(\n  $all := [oeeShiftResult.edges.node];\n  $day := $all[0].shiftDate;\n  /* a shift with nothing made and no downtime (the line was off) has no OEE: leave it out of the averages */\n  $r := $all[shiftDate = $day and (goodCount + scrapCount > 0 or downtimeSeconds > 0)];\n  $avg := function($xs) { $count($xs) > 0 ? $average($xs) : null };\n  $g := $sum([0, $r.goodCount]); $s := $sum([0, $r.scrapCount]);\n  { "oee": $avg($r.oee), "availability": $avg($r.availability), "performance": $avg($r.performance),\n    "quality": $g + $s > 0 ? $g / ($g + $s) : null, "good": $g, "scrap": $s, "day": $day }\n)'

# A screen reads a flow's answer only from $executeFlow, which runs System flows: so this "Screen" flow is a System flow.
build("mesDevCourseScreenOeeToday", "Screen 02 - OEE Today", "System",
      "Averages the latest shift day's OEE results for the dashboard tiles. The screen calls it with $executeFlow.",
      [
          N("src", "Request", "request", "Called by the OEE dashboard with $executeFlow, on page load and from its Refresh button.",
            nextNodes=["q"]),
          N("q", "Get Recent Results", "query",
            "The newest shift results. The plant's own shift date decides which day they belong to, so the dashboard never has to guess the time zone.",
            api="application",
            query="query { oeeShiftResult(orderBy: [{ field: shiftDate, direction: desc }], first: 200) { edges { node { shiftDate availability performance quality oee goodCount scrapCount downtimeSeconds } } } }",
            variablesTransform="{}", nextNodes=["avg"]),
          N("avg", "Average", "transform", "Simple averages across workunits and shifts; null when there is nothing yet, which the tiles show as a dash.",
            transform=OEE_TODAY, nextNodes=["out"]),
          N("out", "Respond", "response", "Returns the tile values to the screen.", responseTransform="$", nextNodes=[]),
      ], "solution/flows/screen", lab="Lab 8")


BADGE_OUT_HISTORY = r'''(
  $op := $state.context.op;
  $t := $now();
  $wu := $op.workunit;
  $scheduleId := $wu.scheduleGroupId ?
    $scheduleGroup($wu.scheduleGroupId).getCurrentSchedules($t, $t, { "inclusive": false })[0].scheduleId : null;
  { "payload": [{ "create": {
      "userId": $op.userId, "operatorActivityId": $op.operatorActivityId, "transactionTypeId": "Badge Out",
      "scheduleId": $scheduleId, "occurAt": $t, "message": "Employee Badge Out: " & $op.employeeFullName,
      "workunitId": $op.workunitId, "productionRunId": $wu.currentProductionRunId,
      "employeeFullName": $op.employeeFullName } }] }
)'''

# Screens never query on a timer. This flow turns record changes into topic messages, and each screen's data
# subscription reloads when one arrives. A dataChanges node names its model as text, so the flow deploys before the
# learner has built EdgeTagMap or AndonCall and starts hearing them once they exist.
LIVE_ROW = "$r := $type(value.after) = \"object\" ? value.after : value.before;"
build("mesDevCourseDocLiveScreens", "Document 02 - Live Screen Updates", "Document",
      "Publishes count, andon, shift and wired-tag changes on topics, so screens reload when the data changes instead of on a timer.",
      [
          N("srcCount", "Loaded Order Changed", "dataChanges",
            "MES Core keeps a loaded order's good and scrap counts on ProductionSetupOutput and announces nothing when they change.",
            api="Application", type="ProductionSetupOutput", operations=["Create", "Update", "Delete"], nextNodes=["counted"]),
          N("counted", "Count Changed?", "when", "Good, scrap or order quantity differs, or the order was loaded or unloaded. Any other edit stops here.",
            transform=("( $k := function($r) { $string($r.id) & \"|\" & $string($r.produced) & \"|\" & $string($r.scrapped) & \"|\" & $string($r.quantity) };\n"
                       "  $k(value.before) != $k(value.after) )"), nextNodes=["count"]),
          N("count", "Shape Count Message", "transform", "The equipment comes first: screens filter on workunitId.",
            transform=("( " + LIVE_ROW + "\n  { \"workunitId\": $r.workunitId, \"productionSetupOutputId\": $r.id,\n"
                       "    \"produced\": $r.produced, \"scrapped\": $r.scrapped, \"quantity\": $r.quantity } )"), nextNodes=["pubCount"]),
          N("pubCount", "Publish Count Change", "publish", "Control panels and the Production Home listen here.",
            topicId=COUNT_TOPIC, bulkPublishing=False, nextNodes=[]),

          N("srcReq", "Andon Request Changed", "dataChanges",
            "MES Core announces only Quality and Supervisor requests. This hears every type.",
            api="Application", type="AndonRequest", operations=["Create", "Update", "Delete"], nextNodes=["req"]),
          N("req", "Shape Request Message", "transform", "An AndonRequest names its equipment in source.",
            transform="( " + LIVE_ROW + "\n  { \"workunitId\": $r.source, \"model\": \"AndonRequest\", \"id\": $r.id } )", nextNodes=["pubAndon"]),
          N("srcCall", "Andon Call Changed", "dataChanges", "Lab 12's own AndonCall model: raised, acknowledged or resolved.",
            api="Application", type="AndonCall", operations=["Create", "Update", "Delete"], nextNodes=["call"]),
          N("call", "Shape Call Message", "transform", "The same message shape as a request, so one topic serves both.",
            transform="( " + LIVE_ROW + "\n  { \"workunitId\": $r.workunitId, \"model\": \"AndonCall\", \"id\": $r.id } )", nextNodes=["pubAndon"]),
          N("pubAndon", "Publish Andon Change", "publish", "Control panels, the Andon board and the Production Home listen here.",
            topicId=ANDON_TOPIC, bulkPublishing=False, nextNodes=[]),

          N("srcOee", "Shift Ended", "dataChanges",
            "System 01 writes one OEE result for each workunit when its shift ends. A rerun updates the result, so only a new one counts.",
            api="Application", type="OeeShiftResult", operations=["Create"], nextNodes=["ended"]),
          N("ended", "Shape Shift Ended Message", "transform", "Names the shift that ended: a panel still showing it reads the new one.",
            transform="{ \"workunitId\": value.after.workunitId, \"scheduleId\": value.after.scheduleId, \"ended\": true }", nextNodes=["pubShift"]),
          N("srcState", "State History Added", "dataChanges", "MES Core stamps the shift under way on every state change.",
            api="Application", type="WorkunitStateHistory", operations=["Create"], nextNodes=["live"]),
          N("srcOper", "Operator History Added", "dataChanges", "MES Core stamps it on every sign-in and sign-out too.",
            api="Application", type="OperatorHistory", operations=["Create"], nextNodes=["live"]),
          N("live", "Record Is Current?", "when", "Sample history and late entries carry a past shift: they stop here.",
            transform="$exists(value.after.workunitId) and $millis() - $toMillis($moment(value.after.occurAt).toISOString()) < 60000", nextNodes=["under"]),
          N("under", "Shape Shift Message", "transform", "Names the shift under way: a panel already showing it does nothing.",
            transform="{ \"workunitId\": value.after.workunitId, \"scheduleId\": value.after.scheduleId, \"ended\": false }", nextNodes=["pubShift"]),
          N("pubShift", "Publish Shift Change", "publish", "Control panels listen here for their shift label.",
            topicId=SHIFT_TOPIC, bulkPublishing=False, nextNodes=[]),

          N("srcTag", "Wired Tag Changed", "dataChanges", "Edge 05 saves each tag's last value on EdgeTagMap; wiring and unwiring change it too.",
            api="Application", type="EdgeTagMap", operations=["Create", "Update", "Delete"], nextNodes=["tag"]),
          N("tag", "Shape Tag Message", "transform", "The same message shape Edge 05 publishes for state and fault changes.",
            transform="( " + LIVE_ROW + "\n  { \"tagId\": $r.id, \"signal\": $r.signal, \"raw\": $r.lastValue } )", nextNodes=["pubTag"]),
          N("pubTag", "Publish Tag Change", "publish", "The Line Setup page listens here.",
            topicId="mes.lineSetupTag", bulkPublishing=False, nextNodes=[]),
      ], "solution/flows/document", lab="the live screens")

# What an order made is the sum of its good ProductionHistory records. MES Core writes producedQuantity from the counter of
# the current load, which starts at 0 each time the order is loaded, so an order put back in the queue lost its earlier
# runs. This works from the records alone: no loaded order, setup or station is needed, so production that another
# system writes to ProductionHistory counts the same way.
build("mesDevCourseDocOrderTotals", "Document 03 - Order Totals From Production History", "Document",
      "Keeps each order's produced quantity equal to its good production history, and completes the work order when it is made or finished.",
      [
          N("srchist", "Production History Changed", "dataChanges",
            "Every record of units made, whoever writes it: MES Core, a screen or another system.",
            api="Application", type="ProductionHistory", operations=["Create", "Update", "Delete"], nextNodes=["counts"]),
          N("counts", "Order Total Changed?", "when",
            "Only records that belong to an order, and only when the quantity, the scrap flag or the order differs. Any other edit stops here.",
            transform=("( $k := function($r) { $r.workOrderProcessDistributionId ? $string($r.workOrderProcessDistributionId) & \"|\" & $string($r.quantity) & \"|\" & $string($r.scrap = true) : \"\" };\n"
                       "  $k(value.before) != $k(value.after) )"), nextNodes=["idhist"]),
          N("idhist", "Keep Order Ids", "setContext",
            "A record moved to another order changes both. since: from when records are read one by one, the last minute for a new record, all of them for an edit or a delete.",
            transform=("{ \"recount\": true,\n  \"since\": $exists(value.after.id) and $not($exists(value.before.id)) ? $fromMillis($millis() - 60000) : \"1970-01-01T00:00:00.000Z\",\n  \"ids\": [$distinct([value.after.workOrderProcessDistributionId, value.before.workOrderProcessDistributionId][$ != null and $ != \"\"])] }"),
            nextNodes=["lock"]),
          N("srcdist", "Order Finished At A Station", "dataChanges",
            "An order can be finished short of its quantity, and then no further count arrives to complete it.",
            api="Application", type="WorkOrderProcessDistribution", operations=["Update"], nextNodes=["finished"]),
          N("finished", "Just Set To Complete?", "when", "This flow's own quantity updates stop here.",
            transform="value.after.distributionStatusId = \"Complete\" and $not(value.before.distributionStatusId = \"Complete\")", nextNodes=["iddist"]),
          N("iddist", "Keep Finished Order Id", "setContext", "The quantity is already right; only the work order needs a look.",
            transform="{ \"recount\": false, \"ids\": [value.after.id] }", nextNodes=["lock"]),
          N("lock", "Lock Order", "mutexLock", "One change at a time for an order, so an older sum never replaces a newer one.",
            resourceIdTransform="\"orderTotals/\" & $state.context.ids[0]", lockTTLms=30000, lockRetries=100,
            throwErrorWhenLockNotAcquired=True, nextNodes=["try"]),
          N("try", "Try", "tryCatch", "Any error is logged, and the lock is still released.",
            tryNextNodes=["which"], catchNextNodes=["err"]),
          N("which", "Production Changed?", "ifElse", "A finished order skips the sum.",
            transform="$state.context.recount", onTrueNextNodes=["sum"], onFalseNextNodes=["order"]),
          N("sum", "Sum Production History", "query",
            "Adds up all the records each time instead of adding the new one, so a missed, repeated or corrected record can't leave the total wrong. "
            "Fuuz sums on a copy of the database that can be a moment behind, so the newest records are read from the primary, one by one.",
            api="application",
            query=("query ($ids: [String!]!, $since: DateTime!) {\n"
                   "  older: productionHistory(where: { workOrderProcessDistributionId: { _in: $ids }, createdAt: { _lt: $since } }, orderBy: [{ field: workOrderProcessDistributionId, direction: asc }]) {\n"
                   "    edges { node { workOrderProcessDistributionId scrap _aggregate { quantity { sum } } } } }\n"
                   "  newer: productionHistory(where: { workOrderProcessDistributionId: { _in: $ids }, createdAt: { _gte: $since } }, first: 50000, readPreference: primaryPreferred) {\n"
                   "    edges { node { workOrderProcessDistributionId scrap quantity } } }\n"
                   "  workOrderProcessDistribution(where: { id: { _in: $ids } }, readPreference: primaryPreferred) { edges { node { id producedQuantity } } }\n"
                   "}"),
            variablesTransform="{ \"ids\": $state.context.ids, \"since\": $state.context.since }", nextNodes=["totals"]),
          N("totals", "Find Totals To Save", "transform", "Scrap is left out. An order that was deleted, or whose total is already right, is skipped.",
            transform=("(\n  $old := older.edges.node[$not(scrap = true)]; $new := newer.edges.node[$not(scrap = true)];\n"
                       "  { \"payload\": [workOrderProcessDistribution.edges.node.(\n"
                       "    $id := id; $made := $sum([$old[workOrderProcessDistributionId = $id]._aggregate.quantity.sum]) + $sum([$new[workOrderProcessDistributionId = $id].quantity]);\n"
                       "    $abs($made - $sum([producedQuantity])) > 0.000001 ? { \"where\": { \"id\": $id }, \"update\": { \"producedQuantity\": $made } } )] }\n)"),
            nextNodes=["changed"]),
          N("changed", "Anything To Save?", "ifElse", "While an order runs for the first time, MES Core's number is already right.",
            transform="$count(payload) > 0", onTrueNextNodes=["save"], onFalseNextNodes=["order"]),
          N("save", "Save Produced Quantity", "mutate", "Fuuz works out the balance from it.", api="Application",
            mutation="mutation ($payload: [WorkOrderProcessDistributionUpdatePayloadInput!]!) { updateWorkOrderProcessDistribution(payload: $payload) { id } }",
            variablesTransform="$", nextNodes=["order"]),
          N("order", "Get Work Order Now", "query",
            "Read after the total is saved, so when two machines finish an order together, the last one sees both totals.",
            api="application",
            query=("query ($ids: [String!]!) {\n"
                   "  workOrderProcessDistribution(where: { id: { _in: $ids } }, readPreference: primaryPreferred) { edges { node { id workOrderProcess { workOrder {\n"
                   "    id quantity workOrderStatusId\n"
                   "    workOrderProcesses { edges { node { id active workOrderProcessDistributions { edges { node {\n"
                   "      id producedQuantity balanceQuantity distributionStatusId productionSetupOutputs { edges { node { id } } } } } } } } } } } } } }\n"
                   "}"),
            variablesTransform="{ \"ids\": $state.context.ids }", nextNodes=["decide"]),
          N("decide", "Is The Work Order Done?", "transform",
            "Made: every process reached the order quantity, MES Core's own rule. Finished: every process was sent to a station, and nothing of it is "
            "loaded, on hold or waiting. A canceled order is left alone, and one on hold is not finished for you.",
            transform=("(\n  $orders := workOrderProcessDistribution.edges.node.workOrderProcess.workOrder;\n"
                       "  { \"payload\": [$distinct($orders.id).(\n"
                       "    $id := $; $o := $orders[id = $id][0]; $steps := [$o.workOrderProcesses.edges.node[$not(active = false)]];\n"
                       "    $short := $steps[$sum([workOrderProcessDistributions.edges.node.producedQuantity]) < $o.quantity];\n"
                       "    $unsent := $steps[$count(workOrderProcessDistributions.edges) = 0];\n"
                       "    $open := $steps.workOrderProcessDistributions.edges.node[$count(productionSetupOutputs.edges) > 0 or\n"
                       "      ($not(distributionStatusId in [\"Complete\", \"Canceled\"]) and ($not(distributionStatusId = \"Released\") or balanceQuantity > 0))];\n"
                       "    $made := $count($short) = 0;\n"
                       "    $finished := $count($unsent) = 0 and $count($open) = 0 and $not($o.workOrderStatusId = \"Hold\");\n"
                       "    $count($steps) > 0 and $not($o.workOrderStatusId in [\"Complete\", \"Canceled\"]) and ($made or $finished)\n"
                       "      ? { \"where\": { \"id\": $id }, \"update\": { \"workOrderStatusId\": \"Complete\" } } )] }\n)"),
            nextNodes=["done"]),
          N("done", "Work Order Done?", "ifElse", "Usually not yet.",
            transform="$count(payload) > 0", onTrueNextNodes=["complete"], onFalseNextNodes=["unlock"]),
          N("complete", "Complete Work Order", "mutate", "Integration 02 posts an ERP order from this change.", api="Application",
            mutation="mutation ($payload: [WorkOrderUpdatePayloadInput!]!) { updateWorkOrder(payload: $payload) { id } }",
            variablesTransform="$", nextNodes=["unlock"]),
          N("err", "Log Order Total Error", "log", "The next record of the order puts its total right.",
            messageTransform="\"Order total failed for \" & $join($state.context.ids, \", \") & \": \" & $state.lastError.message",
            level="Error", includeContext=True, includePayload=False, nextNodes=["unlock"]),
          N("unlock", "Unlock Order", "mutexUnlock", "Releases the lock on every path.", nextNodes=[]),
      ], "solution/flows/document", lab="the order totals")

# The control panel's LOG OUT row calls this. It does what MES Core's BADGE_OUT does (remove the sign-in, write the
# operator history) but reads employeeFullName as the model field it is: Core 1.0.12 asks for it as a custom field.
build("mesDevCourseScreenBadgeOut", "Screen 03 - Badge Out", "System",
      "Signs one operator out of a workunit from the control panel's sign-out list. The screen calls it with $executeFlow.",
      [
          N("src", "Request", "request", "Called with { id }: the ProductionSetupOperator row to sign out.",
            nextNodes=["q"]),
          N("q", "Get Sign-In", "query", "The sign-in row and its workunit's schedule group and current run.",
            api="application",
            query=("query ($id: String!) { productionSetupOperator(where: { id: { _eq: $id } }, first: 1) { edges { node {\n"
                   "  id userId employeeFullName operatorActivityId workunitId\n"
                   "  workunit { scheduleGroupId currentProductionRunId } } } } }"),
            variablesTransform="{ \"id\": id }", nextNodes=["ctx"]),
          N("ctx", "Keep Sign-In", "mergeContext", "Adds the row to the context as op.",
            transform="{ \"op\": productionSetupOperator.edges[0].node }", nextNodes=["found"]),
          N("found", "Signed In?", "ifElse", "Nothing to do when the row is already gone.",
            transform="$exists($state.context.op.id)", onTrueNextNodes=["del"], onFalseNextNodes=["gone"]),
          N("del", "Remove Sign-In", "mutate", "Deletes the ProductionSetupOperator row, as MES Core's BADGE_OUT does.",
            api="Application",
            mutation="mutation ($payload: [ProductionSetupOperatorDeletePayloadInput!]!) { deleteProductionSetupOperator(payload: $payload) { id } }",
            variablesTransform="{ \"payload\": [{ \"where\": { \"id\": $state.context.op.id } }] }", nextNodes=["hist"]),
          N("hist", "Write Operator History", "mutate", "A Badge Out OperatorHistory row, with the shift's schedule, as MES Core writes it.",
            api="Application",
            mutation="mutation ($payload: [OperatorHistoryCreatePayloadInput!]!) { createOperatorHistory(payload: $payload) { id } }",
            variablesTransform=BADGE_OUT_HISTORY, nextNodes=["ok"]),
          N("ok", "Respond", "response", "Tells the screen it worked.",
            responseTransform="{ \"SUCCESS\": true, \"MESSAGE\": \"Operator badged out\" }", nextNodes=[]),
          N("gone", "Respond Already Out", "response", "The row was already removed.",
            responseTransform="{ \"SUCCESS\": true, \"MESSAGE\": \"Operator was already badged out\" }", nextNodes=[]),
      ], "solution/flows/screen", lab="Lab 2")


# =====================================================================================
# COURSE ADD-ON ON MES CORE (Lab 12): ANDON CALL
# =====================================================================================

ANDON_MOD = "mesDevCourseAndon"
UPD_ANDON = "mutation ($payload: [AndonCallUpdatePayloadInput!]!) { updateAndonCall(payload: $payload) { id status } }"

build("mesDevCourseCoreAndonActions", "Core Ext 01 - Andon Call Actions", "Screen",
      "Raise andon calls from the operator station's call button; acknowledge and resolve them from the andon board.",
      [
          N("src", "Request", "request",
            "Called with { ACTION, workunitId, andonReasonId, comment, userId } or { ACTION, andonCallId, resolutionNote, userId }. Screens pass userId from $metadata.user.id.",
            nextNodes=["ctx"]),
          N("ctx", "Set Context", "setContext", "Keeps the request for every branch.", transform="$", nextNodes=["route"]),
          N("route", "Route Action", "switch", "One branch per action; conditions read the context.",
            branches=[
                {"name": "Raise", "transform": "$state.context.ACTION = \"raise\"", "nextNodes": ["dup"]},
                {"name": "Acknowledge", "transform": "$state.context.ACTION = \"acknowledge\"", "nextNodes": ["ack"]},
                {"name": "Resolve", "transform": "$state.context.ACTION = \"resolve\"", "nextNodes": ["resolve"]},
            ]),
          N("dup", "Already Open?", "query", "One open call per machine and reason: pressing twice doesn't page twice.",
            api="application",
            query=("query ($wu: String!, $reason: String!) { andonCall(where: { workunitId: { _eq: $wu }, andonReasonId: { _eq: $reason }, "
                   "status: { _in: [\"OPEN\", \"ACKNOWLEDGED\"] } }, first: 1) { total } }"),
            variablesTransform="{ \"wu\": $state.context.workunitId, \"reason\": $state.context.andonReasonId }",
            nextNodes=["isdup"]),
          N("isdup", "New Call?", "ifElse", "No open call of this reason on this machine yet.",
            transform="andonCall.total = 0", onTrueNextNodes=["raise"], onFalseNextNodes=["already"]),
          N("already", "Already Called", "snackbar", "Reassures the operator instead of raising a duplicate.",
            messageTransform="\"Help is already on the way for this call\"", variant="info", nextNodes=[]),
          N("raise", "Raise Call", "mutate", "Document flow Core Ext 02 lights the stack light and notifies.",
            api="Application",
            mutation="mutation ($payload: [AndonCallCreatePayloadInput!]!) { createAndonCall(payload: $payload) { id number } }",
            variablesTransform=("{ \"payload\": [{ \"create\": { \"workunitId\": $state.context.workunitId, "
                                "\"andonReasonId\": $state.context.andonReasonId, \"comment\": $state.context.comment, "
                                "\"raisedAt\": $now(), \"raisedByUserId\": $state.context.userId } }] }"),
            nextNodes=["ok"]),
          N("ack", "Acknowledge Call", "mutate", "The model trigger stamps acknowledgedAt and responseSeconds.",
            api="Application", mutation=UPD_ANDON,
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.andonCallId }, \"update\": "
                                "{ \"status\": \"ACKNOWLEDGED\", \"acknowledgedByUserId\": $state.context.userId } }] }"),
            nextNodes=["ok"]),
          N("resolve", "Resolve Call", "mutate", "The model trigger stamps resolvedAt and resolutionSeconds.",
            api="Application", mutation=UPD_ANDON,
            variablesTransform=("{ \"payload\": [{ \"where\": { \"id\": $state.context.andonCallId }, \"update\": "
                                "{ \"status\": \"RESOLVED\", \"resolvedByUserId\": $state.context.userId, "
                                "\"resolutionNote\": $state.context.resolutionNote } }] }"),
            nextNodes=["ok"]),
          N("ok", "Done", "snackbar", "Says exactly what happened, e.g. \"Maintenance call raised\".",
            messageTransform=("( $id := $exists(createAndonCall) ? createAndonCall[0].id : updateAndonCall[0].id;\n"
                              "  $r := $query({ \"statement\": \"query ($id: String!) { andonCall(where: { id: { _eq: $id } }, first: 1) { edges { node { andonReason { name } } } } }\",\n"
                              "                 \"variables\": { \"id\": $id } });\n"
                              "  $r := $r.data ? $r.data : $r;\n"
                              "  $n := $r.andonCall.edges[0].node.andonReason.name;\n"
                              "  $n := $n ? $n : \"Andon\";\n"
                              "  $n & \" call \" & $lookup({ \"raise\": \"raised\", \"acknowledge\": \"acknowledged: help is on the way\",\n"
                              "    \"resolve\": \"resolved\" }, $state.context.ACTION) )"),
            variant="success", nextNodes=["refresh"]),
          N("refresh", "Reload Screen", "navigateReload", "Answers the screen so it reloads its data.", nextNodes=[]),
      ], "solution/core-extension/flows", module=ANDON_MOD, lab="Lab 12")

LIGHT_JS = js(r"""
// Work out what the stack light on this machine should show: the highest-priority open call wins.
// RED/AMBER/BLUE/WHITE steady while OPEN, the same color flashing once ACKNOWLEDGED, OFF when nothing is open.
// Priority and light color live in each MES Core AndonReason's customData.
const wu = $.workunit.edges[0].node;
// MES Core's WorkunitDevice links the workunit to the gateway device that drives its stack light.
const deviceId = ($.workunitDevice.edges[0] || {}).node?.deviceId || null;
// The machine's subscriptions are named by its standard path (demo/plant1/line1/m1 -> demo.plant1.line1.m1.Health.Heartbeat),
// and its MES tags (AndonLight among them) sit next to the heartbeat node.
const edgePath = ($.edgeMachine.edges[0] || {}).node?.edgePath || null;
const hb = edgePath && $.deviceSubscription.edges.map(e => e.node).find(n => n.id === edgePath.split('/').join('.') + '.Health.Heartbeat');
const hbNode = hb && hb.configuration && (hb.configuration.nodes || [])[0];
const info = c => Object.assign({ priority: 99, lightColor: 'WHITE' },
  (c.andonReason && c.andonReason.customData) || {}, { name: c.andonReason ? c.andonReason.name : 'Help' });
const open = $.andonCall.edges.map(e => e.node).sort((a, b) => info(a).priority - info(b).priority);
const top = open[0];
const light = top ? info(top).lightColor + (top.status === 'ACKNOWLEDGED' ? '_FLASH' : '') : 'OFF';
const change = $state.context.change;
// Data change messages carry value.before and value.after (no operation name): a new call has no before.
const isNew = !change.value.before;
const raised = open.find(c => c.id === change.value.after.id);
return {
  deviceId,
  light,
  tagBase: hbNode ? hbNode.replace(/Heartbeat$/, '') : null,
  canWrite: !!deviceId && !!hbNode,
  // What the Andon Calls notification channel's input schema asks for; its email template writes the message.
  notify: isNew && raised ? { callId: raised.id, machine: wu.name, reason: info(raised).name } : null
};
""")

build("mesDevCourseCoreAndonLight", "Core Ext 02 - Andon Light And Notify", "Document",
      "Keeps each machine's stack light in step with its open andon calls and notifies the Andon Calls channel when a call is raised.",
      [
          N("src", "Andon Call Changed", "dataChanges", "Fires when a call is raised, acknowledged or resolved.",
            api="Application", type="AndonCall", operations=["Create", "Update"], nextNodes=["ctx"]),
          N("ctx", "Keep Change", "setContext", "Keeps value.before and value.after for the decision script.",
            transform="{ \"change\": $ }", nextNodes=["q"]),
          N("q", "Get Machine, Device And Open Calls", "query",
            "The workunit, its primary device (MES Core WorkunitDevice) and every call still open on it.",
            api="application",
            query=("query ($wu: String!) {\n"
                   "  workunit(where: { id: { _eq: $wu } }, first: 1) { edges { node { id code name } } }\n"
                   "  workunitDevice(where: { workunitId: { _eq: $wu }, primary: { _eq: true } }, first: 1) { edges { node { deviceId } } }\n"
                   "  edgeMachine(where: { workunitId: { _eq: $wu } }, first: 1) { edges { node { edgePath } } }\n"
                   "  deviceSubscription(where: { id: { _endsWith: \".Health.Heartbeat\" } }, first: 50) { edges { node { id configuration } } }\n"
                   "  andonCall(where: { workunitId: { _eq: $wu }, status: { _in: [\"OPEN\", \"ACKNOWLEDGED\"] } }, first: 50) {\n"
                   "    edges { node { id status andonReason { name customData } } } }\n"
                   "}"),
            variablesTransform="{ \"wu\": value.after.workunitId }", nextNodes=["decide"]),
          N("decide", "Decide Light And Notification", "javascriptTransform",
            "The highest-priority open call sets the light; only a new call sends a notification.", transform=LIGHT_JS,
            nextNodes=["keep"]),
          N("keep", "Keep Decision", "mergeContext", "Both branches below read it from the context.",
            transform="{ \"decision\": $ }", nextNodes=["can", "should"]),
          N("can", "Machine Has A Light?", "when",
            "A workunit with no primary device has no light to drive; the andon board still shows the call.",
            transform="$state.context.decision.canWrite", nextNodes=["light"]),
          N("light", "Set Stack Light", "mutate",
            "Writes AndonLight in the machine's Mes folder with the OPC UA driver's write function (opcuaWrite).",
            api="Application",
            mutation="mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }",
            variablesTransform=("{ \"p\": { \"deviceId\": $state.context.decision.deviceId, \"functionId\": \"opcuaWrite\", \"functionTimeoutSeconds\": 10,\n"
                                "  \"request\": [{ \"nodeId\": $state.context.decision.tagBase & \"AndonLight\",\n"
                                "                \"value\": $state.context.decision.light, \"dataType\": \"String\" }] } }"),
            nextNodes=[]),
          N("should", "New Call?", "when", "Only a new call goes on: an acknowledged or resolved one notifies nobody.",
            transform="$boolean($state.context.decision.notify)", nextNodes=["lock"]),
          N("lock", "Lock Channel", "mutexLock",
            "One notification at a time, so two calls raised at the same moment each get their own. The lock is for the channel, not the call: calls only wait for each other when they share a key.",
            resourceIdTransform="\"notify/andonCalls\"", lockTTLms=120000, lockRetries=1000,
            throwErrorWhenLockNotAcquired=True, nextNodes=["try"]),
          N("try", "Try", "tryCatch", "If the send fails, the catch branch logs it and still releases the lock.",
            tryNextNodes=["domain"], catchNextNodes=["err"]),
          N("err", "Log Notification Failure", "log", "Says which call nobody was told about.",
            messageTransform="\"No notification for andon call \" & $state.context.decision.notify.callId",
            level="Error", includeContext=True, includePayload=True, nextNodes=["unlock"]),
          N("domain", "Get Web Address", "query",
            "The address people open Fuuz at, so the link works in every environment the package is installed in.",
            api="System", query="{ enterprise(first: 1) { edges { node { domain } } } }", variablesTransform="{}",
            nextNodes=["notify"]),
          N("notify", "Notify Responders", "sendNotification",
            "Fuuz emails the channel's recipients. The link opens this call on the andon board.",
            notificationChannelId="andonCalls",
            transform=("[$merge([$state.context.decision.notify, {\n"
                       "  \"link\": \"https://\" & enterprise.edges[0].node.domain & \"/screen/andonBoard?parameters.callId=\" &\n"
                       "    $state.context.decision.notify.callId & \"&tenant=\" & $state.metadata.tenantId }])]"),
            nextNodes=["sentat"]),
          N("sentat", "Keep Send Time", "mergeContext", "When the notification went out, so the check below knows when to stop looking.",
            transform="{ \"sentAt\": $millis() }", nextNodes=["wait"]),
          N("wait", "Wait For The Next Second", "delay",
            "Fuuz numbers a channel's notifications by the second, so the next one waits for a new number.", delay=1100, nextNodes=["sent"]),
          N("sent", "Find This Notification", "query",
            "Fuuz sends notifications in the background and records each one. The call's id is in the link, so it finds this call's own record.",
            api="Application",
            query="query ($id: String!) { notificationCommunication(where: { message: { _contains: $id } }, first: 1) { edges { node { id } } } }",
            variablesTransform="{ \"id\": $state.context.decision.notify.callId }", nextNodes=["isSent"]),
          N("isSent", "Notification Recorded?", "ifElse", "Not yet: wait another second and look again, for up to a minute, so one that is never recorded can't hold up the calls after it.",
            transform="$exists(notificationCommunication.edges[0].node.id) or $millis() - $state.context.sentAt > 60000", onTrueNextNodes=["unlock"], onFalseNextNodes=["wait"]),
          N("unlock", "Unlock Channel", "mutexUnlock", "Lets the next call notify, on every path.", nextNodes=[]),
      ], "solution/core-extension/flows", module=ANDON_MOD, lab="Lab 12")

SCRAP_PARETO = """(
  $names := scrapReason.edges.node;
  $scrap := productionHistoryData.edges.node;
  /* The control panel records the reason picked at SCRAP on the count's SCRAP data record, so fall back to it. */
  $r := productionHistory.edges.node.(
    $id := id;
    $c := $exists(scrapReason.code) ? scrapReason.code :
      $scrap[productionHistoryId = $id].data.data.assemblyScrapReasons.scrapReason.code[0];
    $m := $exists($c) ? $names[code = $c].message[0] : undefined;
    { "quantity": quantity,
      "reason": $exists(scrapReason.message) ? scrapReason.message : $exists($m) ? $m : $exists($c) ? $c : "Unassigned" }
  );
  $total := $count($r) > 0 ? $sum($r.quantity) : 0;
  $g := $count($r) > 0 ? $r{ reason: $sum(quantity) } : {};
  $bars := [$each($g, function($v, $k) { { "reason": $k, "qty": $v } })^(>qty)];
  {
    "total": $total,
    "bars": $total > 0 ? [$map($bars, function($b, $i) { $merge([$b, {
      "pct": $b.qty / $total, "cumPct": $sum($bars[[0..$i]].qty) / $total }]) })] : []
  }
)"""

build("mesDevCourseCoreScrapPareto", "Core Ext 03 - Scrap Pareto", "System",
      "Groups MES Core scrap (ProductionHistory with scrap = true) by scrap reason for one line and time range.",
      [
          N("src", "Request", "request", "Called by the Scrap Pareto screen with $executeFlow and { variables: { from, to, workcenterId } }.",
            nextNodes=["ctx"]),
          N("ctx", "Set Context", "setContext", "Keeps the request: from, to and the line.",
            transform="$exists($.variables) ? $.variables : $", nextNodes=["q"]),
          N("q", "Get Scrap", "query", "MES Core scrap is ProductionHistory with scrap = true; reasons come from ScrapReason or the count's SCRAP data record.", api="application",
            query=("query ($where: ProductionHistoryWhereInput) {\n"
                   "  productionHistory(where: $where, first: 50000) {\n"
                   "    edges { node { id quantity scrapReason { code message } } } }\n"
                   "  productionHistoryData(where: { dataTypeId: { _eq: \"SCRAP\" }, productionHistory: $where }, first: 50000) {\n"
                   "    edges { node { productionHistoryId data } } }\n"
                   "  scrapReason(first: 500) { edges { node { code message } } }\n}"),
            variablesTransform=("(\n  $c := $state.context;\n"
                                "  $from := $c.from ? $c.from : $fromMillis($toMillis($now()) - 7 * 86400000);\n"
                                "  $to := $c.to ? $c.to : $now();\n"
                                "  /* no line picked: every line */\n"
                                "  { \"where\": $merge([{ \"scrap\": { \"_eq\": true }, \"occurAt\": { \"_gte\": $from, \"_lt\": $to } },\n"
                                "      $c.workcenterId ? { \"workunit\": { \"workcenterId\": { \"_eq\": $c.workcenterId } } } : {}]) }\n)"),
            nextNodes=["group"]),
          N("group", "Group By Reason", "transform", "Largest reason first, with each reason's share and the running total.",
            transform=SCRAP_PARETO, nextNodes=["out"]),
          N("out", "Respond", "response", "Returns the bars to the chart.", responseTransform="$", nextNodes=[]),
      ], "solution/core-extension/flows", module=ANDON_MOD, lab="Lab 12b")


# =====================================================================================
# SAMPLE HISTORY: the Course Data flows (Starter package) and Test 01 (Test Data package)
# =====================================================================================

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_history.js")) as fh:
    SAMPLE_JS = js(fh.read())

# Every sample row (ids start with TEST-), so load can skip what exists and reset and remove can delete it all.
SAMPLE_PARTS = """  workunit(where: { workcenterId: { _eq: "LINE1" }, active: { _eq: true } }, first: 50) {
    edges { node { id idealDuration currentStateHistory { id occurAt } } } }
  scheduleEvent(where: { schedule: { scheduleGroupId: { _eq: "PLANT1" } } }, first: 50) {
    edges { node { scheduleId rrule duration } } }
  setting(where: { id: { _eq: "TimeZone" } }, first: 1) { edges { node { defaultValue } } }
  workunitStateHistory(where: { id: { _startsWith: "TEST-" } }, first: 20000) {
    edges { node { id workunitId occurAt endAt } } }
  productionHistory(where: { id: { _startsWith: "TEST-" } }, first: 20000) { edges { node { id occurAt } } }"""
SAMPLE_QUERY = "query {\n" + SAMPLE_PARTS + "\n}"
TEST_QUERY = ("query ($oeeSince: Date!) {\n" + SAMPLE_PARTS + """
  oeeShiftResult(where: { shiftDate: { _gte: $oeeSince } }, first: 2000) { edges { node { id } } }
  andonCall(where: { id: { _startsWith: "TEST-" } }, first: 5000) { edges { node { id status } } }
}""")

# One request, in order: unpoint machines whose sample state is going, delete, create, point at the new states.
SAMPLE_ARGS = """$clear: [WorkunitUpdatePayloadInput!]!, $deleteProduction: [ProductionHistoryDeletePayloadInput!]!,
  $deleteStates: [WorkunitStateHistoryDeletePayloadInput!]!, $states: [WorkunitStateHistoryCreatePayloadInput!]!,
  $close: [WorkunitStateHistoryUpdatePayloadInput!]!,
  $production: [ProductionHistoryCreatePayloadInput!]!, $workunits: [WorkunitUpdatePayloadInput!]!"""
SAMPLE_FIELDS = """  cleared: updateWorkunit(payload: $clear) { id }
  deletedProduction: deleteProductionHistory(payload: $deleteProduction) { id }
  deletedStates: deleteWorkunitStateHistory(payload: $deleteStates) { id }
  closedStates: updateWorkunitStateHistory(payload: $close) { id }
  createWorkunitStateHistory(payload: $states) { id }
  createProductionHistory(payload: $production) { id }"""
SAMPLE_SAVE = "mutation (" + SAMPLE_ARGS + ") {\n" + SAMPLE_FIELDS + "\n  current: updateWorkunit(payload: $workunits) { id }\n}"
TEST_SAVE = ("mutation (" + SAMPLE_ARGS + """,
  $oee: [OeeShiftResultUpsertPayloadInput!]!, $calls: [AndonCallCreatePayloadInput!]!,
  $resolve: [AndonCallUpdatePayloadInput!]!) {
""" + SAMPLE_FIELDS + """
  upsertOeeShiftResult(payload: $oee) { id }
  createAndonCall(payload: $calls) { id }
  updateAndonCall(payload: $resolve) { id }
  current: updateWorkunit(payload: $workunits) { id }
}""")
SAMPLE_VARS = ("  \"clear\": [clear.{ \"where\": { \"id\": $ }, \"update\": { \"currentStateHistoryId\": null } }],\n"
               "  \"deleteProduction\": [deleteProduction.{ \"where\": { \"id\": $ } }],\n"
               "  \"deleteStates\": [deleteStates.{ \"where\": { \"id\": $ } }],\n"
               "  \"close\": [close.{ \"where\": { \"id\": id }, \"update\": { \"endAt\": endAt, \"duration\": duration } }],\n"
               "  \"states\": [states.{ \"create\": $ }],\n"
               "  \"production\": [production.{ \"create\": $ }],\n"
               "  \"workunits\": [workunits.{ \"where\": { \"id\": id }, \"update\": { \"currentStateHistoryId\": currentStateHistoryId } }]")
TEST_VARS = (SAMPLE_VARS + ",\n"
             "  \"oee\": [oee.{ \"where\": { \"id\": id }, \"create\": $, \"update\": $sift($, function($v, $k) { $k != \"id\" }) }],\n"
             "  \"calls\": [calls.{ \"create\": $ }],\n"
             "  \"resolve\": [resolve.{ \"where\": { \"id\": $ }, \"update\": { \"status\": \"RESOLVED\", \"resolutionNote\": \"Back running (test data)\" } }]")
GEN_NOTE = ("A fixed pseudo-random timeline: the same machine and half hour always get the same state, so a run only "
            "adds what's missing. Machines someone ran for real in the last 8 hours keep their current state.")
SAVE_NOTE = ("One request, in order: machines whose sample state goes lose it, sample rows are deleted, ended "
             "states get their end time, new ones are created, and machines point at their new current state.")
DATA_MOD = "mesCourseData"

build("mesCourseDataSampleHistory", "Course Data 01 - Sample History", "System",
      "Loads, extends, resets or removes Line 1's sample history (7 days of machine states, good counts and scrap, ids TEST-) for the Course Data screen.",
      [
          N("src", "Request", "request", "Called by the Course Data screen with { ACTION: load | more | reset | remove }.",
            nextNodes=["ctx"]),
          N("ctx", "Set Options", "setContext", "MES Core history only: learners build OEE results and andon calls in the labs.",
            transform=("{ \"options\": { \"mode\": $lowercase($string(ACTION)) in [\"more\", \"reset\", \"remove\"] ? "
                       "$lowercase($string(ACTION)) : \"load\", \"oee\": false, \"andon\": false } }"),
            nextNodes=["q"]),
          N("q", "Get Line 1 And Sample Records", "query",
            "Line 1's machines and shifts, and every sample row already written.",
            api="application", query=SAMPLE_QUERY, variablesTransform="{}", nextNodes=["gen"]),
          N("gen", "Build Sample History", "javascriptTransform", GEN_NOTE, transform=SAMPLE_JS, nextNodes=["keep"]),
          N("keep", "Keep Summary", "mergeContext", "The answer to the screen, before the mutation replaces the payload.",
            transform="{ \"summary\": summary }", nextNodes=["save"]),
          N("save", "Write Sample History", "mutate", SAVE_NOTE, api="Application", mutation=SAMPLE_SAVE,
            variablesTransform="{\n" + SAMPLE_VARS + "\n}", nextNodes=["log"]),
          N("log", "Log Summary", "log", "One line per run in Data Flow Logs: the action and what it changed.",
            messageTransform="\"Course sample data (\" & $state.context.options.mode & \"): \" & $state.context.summary",
            level="Info", nextNodes=["out"]),
          N("out", "Respond", "response", "The screen shows the summary.",
            responseTransform="{ \"message\": $state.context.summary }", nextNodes=[]),
      ], "solution/course-data/flows", module=DATA_MOD)

build("mesCourseDataFirstLoad", "Course Data 02 - First Load", "System",
      "Loads Line 1's sample history once, a few minutes after the Starter package installs, then turns its own schedule off.",
      [
          N("src", "Every 5 Minutes Until Done", "schedule",
            "Configure the schedule as every 5 minutes. The flow turns the schedule off after its first good run.",
            nextNodes=["ctx"]),
          N("ctx", "Set Options", "setContext", "Load mode: add what's missing.",
            transform="{ \"options\": { \"mode\": \"load\", \"oee\": false, \"andon\": false } }", nextNodes=["q"]),
          N("q", "Get Line 1 And Sample Records", "query", "Line 1's machines and shifts, and every sample row already written.",
            api="application", query=SAMPLE_QUERY, variablesTransform="{}", nextNodes=["gen"]),
          N("gen", "Build Sample History", "javascriptTransform", GEN_NOTE, transform=SAMPLE_JS, nextNodes=["keep"]),
          N("keep", "Keep Summary", "mergeContext", "For the log line at the end.",
            transform="{ \"summary\": summary }", nextNodes=["save"]),
          N("save", "Write Sample History", "mutate", SAVE_NOTE, api="Application", mutation=SAMPLE_SAVE,
            variablesTransform="{\n" + SAMPLE_VARS + "\n}", nextNodes=["sched"]),
          N("sched", "Get My Schedule", "query", "This flow's own schedule.", api="application",
            query=("query { dataFlowSchedule(where: { dataFlowId: { _eq: \"mesCourseDataFirstLoad\" } }, first: 10) "
                   "{ edges { node { id } } } }"),
            variablesTransform="{}", nextNodes=["off"]),
          N("off", "Turn My Schedule Off", "mutate",
            "Runs once: Reset and Remove on the Course Data screen take it from here.", api="Application",
            mutation=("mutation ($p: [DataFlowScheduleUpdatePayloadInput!]!) { updateDataFlowSchedule(payload: $p) { id active } }"),
            variablesTransform="{ \"p\": [dataFlowSchedule.edges.node.{ \"where\": { \"id\": id }, \"update\": { \"active\": false } }] }",
            nextNodes=["log"]),
          N("log", "Log Summary", "log", "One line: what the first load added.",
            messageTransform="\"Course sample data: \" & $state.context.summary", level="Info",
            includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/course-data/flows", module=DATA_MOD)

# Lab records: the rows a lab asks for once its models exist, so nobody runs a script. Equipment (Lab 1) is one
# EdgeMachine row per Line 1 machine; the traced order (Lab 12c) is starter/traceability-seed.json, in its key order.
SEED = json.load(open(os.path.join(OUT, "starter", "seed-data.json")))
TRACE = json.load(open(os.path.join(OUT, "starter", "traceability-seed.json")))
EQUIPMENT = SEED["EdgeMachine"]
LAB_MODELS = {"equipment": ["EdgeMachine"], "traced": ["MaterialLot", "ProductionLot", "MaterialConsumption"]}
lc = lambda m: m[0].lower() + m[1:]
TRACE_QUERY = "query {\n" + "\n".join(
    f"  {m}: {lc(m)}(where: {{ id: {{ _in: {json.dumps([r['id'] for r in rows])} }} }}, first: 100) {{ edges {{ node {{ id }} }} }}"
    for m, rows in TRACE.items()) + "\n}"
TRACE_SAVE = "mutation (" + ", ".join(f"${m}: [{m}CreatePayloadInput!]!" for m in TRACE) + ") {\n" + "\n".join(
    f"  {m}: create{m}(payload: ${m}) {{ id }}" for m in TRACE) + "\n}"
TRACE_MISSING = ("(\n  $have := $;\n  $seed := " + json.dumps(TRACE) + ";\n"
                 "  $missing := $merge($each($seed, function($rows, $m) { { $m: [$rows[$not(id in $lookup($have, $m).edges.node.id)]] } }));\n"
                 "  $added := $sum($each($missing, function($rows) { $count($rows) }));\n"
                 "  $total := $sum($each($seed, function($rows) { $count($rows) }));\n"
                 "  { \"missing\": $missing, \"message\": $added = 0 ? \"The Lab 12c traced order is already loaded (\" & $total & \" records).\" :\n"
                 "    \"Loaded the Lab 12c traced order: added \" & $added & \" of \" & $total & \" records. Trace lot FG-1208-01.\" }\n)")
EQUIP_MISSING = ("(\n  $have := edgeMachine.edges.node.workunitId;\n  $rows := " + json.dumps(EQUIPMENT) + ";\n"
                 "  $add := [$rows[$not(workunitId in $have)]];\n"
                 "  { \"missing\": $add, \"message\": $count($add) = 0 ? \"Line 1's equipment rows are already there (M1 to M4).\" :\n"
                 "    \"Added \" & $count($add) & \" equipment rows: \" & $join($add.workunitId, \", \") & \".\" }\n)")
READY = ("(\n  $d := [dataModel.edges.node[$type(currentDataModelDeploymentId) = \"string\"].name];\n"
         "  { \"ready\": { " + ", ".join(
             f"\"{k}\": " + " and ".join(f"(\"{m}\" in $d)" for m in ms) for k, ms in LAB_MODELS.items()) + " } }\n)")
build("mesCourseDataLabRecords", "Course Data 03 - Lab Records", "System",
      "Says which lab models are deployed, and loads the rows a lab asks for once they are: Line 1's equipment "
      "(EdgeMachine, Lab 1) or the traced order (Lab 12c). Adds only what's missing.",
      [
          N("src", "Request", "request", "Called by the Course Data screen with { ACTION: status | equipment | traced }.",
            nextNodes=["ctx"]),
          N("ctx", "Set Action", "setContext", "status only reports; equipment and traced load rows.",
            transform="{ \"action\": $lowercase($string(ACTION)) }", nextNodes=["models"]),
          N("models", "Get Lab Models", "query", "Which of the lab models exist and are deployed.", api="application",
            query=("query { dataModel(where: { name: { _in: " + json.dumps(sum(LAB_MODELS.values(), [])) + " } }, first: 20) "
                   "{ edges { node { name currentDataModelDeploymentId } } } }"),
            variablesTransform="{}", nextNodes=["ready"]),
          N("ready", "Keep Ready", "mergeContext", "One flag per button: its models are all deployed.",
            transform=READY, nextNodes=["go"]),
          N("go", "Load Something?", "ifElse", "Only when asked to load, and only once the lab's models are deployed.",
            transform=("( $a := $state.context.action; $r := $state.context.ready;\n"
                       "  ($a = \"equipment\" and $r.equipment) or ($a = \"traced\" and $r.traced) )"),
            onTrueNextNodes=["which"], onFalseNextNodes=["why"]),
          N("why", "Say Why Not", "mergeContext", "A status call needs no message; a load before the models exist says what's missing.",
            transform=("( $a := $state.context.action;\n  { \"message\": $a = \"equipment\" ? "
                       "\"Deploy the EdgeMachine model from Lab 1 first.\" : $a = \"traced\" ? "
                       "\"Deploy MaterialLot, ProductionLot and MaterialConsumption from Lab 12c first.\" : \"\" } )"),
            nextNodes=["out"]),
          N("which", "Equipment?", "ifElse", "Equipment or the traced order.",
            transform="$state.context.action = \"equipment\"", onTrueNextNodes=["eqQ"], onFalseNextNodes=["trQ"]),
          N("eqQ", "Get Equipment Rows", "query", "Machines that already have a row, whatever its id.", api="application",
            query="query { edgeMachine(first: 500) { edges { node { id workunitId } } } }",
            variablesTransform="{}", nextNodes=["eqMissing"]),
          N("eqMissing", "Missing Equipment", "mergeContext", "Line 1's rows from starter/seed-data.json, minus machines already there.",
            transform=EQUIP_MISSING, nextNodes=["eqSave"]),
          N("eqSave", "Add Equipment", "mutate", "Only the missing rows.", api="Application",
            mutation="mutation ($p: [EdgeMachineCreatePayloadInput!]!) { createEdgeMachine(payload: $p) { id } }",
            variablesTransform="{ \"p\": [$state.context.missing.{ \"create\": $ }] }", nextNodes=["log"]),
          N("trQ", "Get Traced Order Rows", "query", "Every record of the traced order that already exists, by id.",
            api="application", query=TRACE_QUERY, variablesTransform="{}", nextNodes=["trMissing"]),
          N("trMissing", "Missing Records", "mergeContext", "starter/traceability-seed.json, minus records already there.",
            transform=TRACE_MISSING, nextNodes=["trSave"]),
          N("trSave", "Add Traced Order", "mutate", "One request, in the file's order, so every relation finds its parent.",
            api="Application", mutation=TRACE_SAVE,
            variablesTransform="{\n" + ",\n".join(f"  \"{m}\": [$state.context.missing.{m}.{{ \"create\": $ }}]" for m in TRACE) + "\n}",
            nextNodes=["log"]),
          N("log", "Log Summary", "log", "One line per load in Data Flow Logs.",
            messageTransform="\"Course lab records (\" & $state.context.action & \"): \" & $state.context.message", level="Info",
            includeContext=False, includePayload=False, nextNodes=["out"]),
          N("out", "Respond", "response", "The screen enables its buttons from ready and shows the message.",
            responseTransform="{ \"ready\": $state.context.ready, \"message\": $state.context.message }", nextNodes=[]),
      ], "solution/course-data/flows", module=DATA_MOD)

build("mesDevCourseTestRollingHistory", "Test 01 - Rolling Test History", "System",
      "Every 10 minutes, keeps Line 1's test history current: 7 days of machine states, counts, scrap and andon calls, and 14 days of shift OEE. For test and demo applications only.",
      [
          N("src", "Every 10 Minutes", "schedule",
            "Configure the schedule as every 10 minutes. The first run after the package installs loads the whole history; later runs add the last half hour and drop rows older than 7 days.",
            nextNodes=["ctx"]),
          N("ctx", "Set Options", "setContext", "Load mode, with andon calls and OEE results.",
            transform="{ \"options\": { \"mode\": \"load\", \"oee\": true, \"andon\": true } }", nextNodes=["q"]),
          N("q", "Get Line 1 And Test Records", "query",
            "Line 1's machines and shifts, and the ids of test records already written. Test records have ids that start with TEST-.",
            api="application", query=TEST_QUERY,
            variablesTransform=("( $day := 86400000; $d0 := $floor($millis() / $day) * $day;\n"
                                "  { \"oeeSince\": $fromMillis($d0 - 15 * $day, \"[Y0001]-[M01]-[D01]\") } )"),
            nextNodes=["gen"]),
          N("gen", "Build Missing History", "javascriptTransform", GEN_NOTE, transform=SAMPLE_JS, nextNodes=["any"]),
          N("any", "Anything To Write?", "when", "Most runs have nothing new: the flow stops here.",
            transform="total > 0", nextNodes=["save"]),
          N("save", "Write Test History", "mutate", SAVE_NOTE + " Then OEE, andon calls and calls that ended.",
            api="Application", mutation=TEST_SAVE, variablesTransform="{\n" + TEST_VARS + "\n}", nextNodes=["log"]),
          N("log", "Log Counts", "log", "One line per run that wrote something.",
            messageTransform=("\"Test history: \" & $string($count(createWorkunitStateHistory)) & \" states, \" & "
                              "$string($count(createProductionHistory)) & \" counts, \" & $string($count(upsertOeeShiftResult)) & \" OEE, \" & "
                              "$string($count(createAndonCall)) & \" andon calls\""),
            level="Info", includeContext=False, includePayload=False, nextNodes=[]),
      ], "solution/test-data/flows", module="mesDevCourseTest")


# Optional: Line 1 connected through Ignition (solution/ignition).
ignition_flows.add(build, N)
for fid, name, ftype, nodes, description in line1_screens.flows(N):
    build(fid, name, ftype, description, nodes, ignition_flows.FOLDER, module=ignition_flows.MODULE, lab="the Ignition add-on")
with open(os.path.join(OUT, "solution/ignition/screen-subscriptions.graphql"), "w") as fh:
    fh.write(line1_screens.subscriptions_graphql())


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
