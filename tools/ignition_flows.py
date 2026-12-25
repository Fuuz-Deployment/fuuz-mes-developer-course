"""The Ignition add-on's three flows: Line 1 connected through Ignition and the Fuuz module for Ignition.

Called by flows.py, which writes them to solution/ignition/flows. They use the same signals, topic, tables and rules as
Edge 01 to 03, Document 01 and Core Ext 02, so the MES itself doesn't change. When one of those changes, change its
counterpart here too.
"""
FOLDER, MODULE = "solution/ignition/flows", "ignitionTrainingMes"

# Node key, machine, subscription suffix, tag under [default]demo/plant1/line1/<machine>/
TAGS = [
    ("sub-ignition-demo-plant1-line1-m2-State", "m2", "State", "State"),
    ("sub-ignition-demo-plant1-line1-m2-Mode", "m2", "Mode", "Mode"),
    ("sub-ignition-demo-plant1-line1-m2-Count-Good", "m2", "Count.Good", "Report/Good"),
    ("sub-ignition-demo-plant1-line1-m2-Count-Reject", "m2", "Count.Reject", "Report/Reject"),
    ("sub-ignition-demo-plant1-line1-m2-Fault-Code", "m2", "Fault.Code", "Fault/Code"),
    ("sub-ignition-demo-plant1-line1-m2-Health-Heartbeat", "m2", "Health.Heartbeat", "Report/Heartbeat"),
    ("sub-ignition-demo-plant1-line1-m2-Mes-OrderAck", "m2", "Mes.OrderAck", "Mes/OrderAck"),
    ("sub-ignition-demo-plant1-line1-m2-Snapshot", "m2", "Snapshot", "Report/Snapshot"),
    ("sub-ignition-demo-plant1-line1-m1-State", "m1", "State", "State"),
    ("sub-ignition-demo-plant1-line1-m1-Mode", "m1", "Mode", "Mode"),
    ("sub-ignition-demo-plant1-line1-m1-Count-Good", "m1", "Count.Good", "Report/Good"),
    ("sub-ignition-demo-plant1-line1-m1-Count-Reject", "m1", "Count.Reject", "Report/Reject"),
    ("sub-ignition-demo-plant1-line1-m1-Fault-Code", "m1", "Fault.Code", "Fault/Code"),
    ("sub-ignition-demo-plant1-line1-m1-Health-Heartbeat", "m1", "Health.Heartbeat", "Report/Heartbeat"),
    ("sub-ignition-demo-plant1-line1-m1-Mes-OrderAck", "m1", "Mes.OrderAck", "Mes/OrderAck"),
    ("sub-ignition-demo-plant1-line1-m1-Snapshot", "m1", "Snapshot", "Report/Snapshot"),
    ("sub-ignition-demo-plant1-line1-m4-State", "m4", "State", "State"),
    ("sub-ignition-demo-plant1-line1-m4-Count-Good", "m4", "Count.Good", "Report/Good"),
    ("sub-ignition-demo-plant1-line1-m4-Count-Reject", "m4", "Count.Reject", "Report/Reject"),
    ("sub-ignition-demo-plant1-line1-m4-Snapshot", "m4", "Snapshot", "Report/Snapshot"),
    ("sub-ignition-demo-plant1-line1-m3-State", "m3", "State", "State"),
    ("sub-ignition-demo-plant1-line1-m3-Mode", "m3", "Mode", "Mode"),
    ("sub-ignition-demo-plant1-line1-m3-Count-Good", "m3", "Count.Good", "Report/Good"),
    ("sub-ignition-demo-plant1-line1-m3-Count-Reject", "m3", "Count.Reject", "Report/Reject"),
    ("sub-ignition-demo-plant1-line1-m3-Fault-Code", "m3", "Fault.Code", "Fault/Code"),
    ("sub-ignition-demo-plant1-line1-m3-Health-Heartbeat", "m3", "Health.Heartbeat", "Report/Heartbeat"),
    ("sub-ignition-demo-plant1-line1-m3-Snapshot", "m3", "Snapshot", "Report/Snapshot"),
]

NORMALIZE = r"""/* Ignition tag events to standard signals: the course's Edge 01 for the Fuuz Ignition module.
   Input: { "topic": "...ignitionTagValues.ignition.<standard path>", "value": { "value", "quality", "timestamp", "tagPath" } }.
   Ignition already maps every machine to the standard, so names and words need no translation here.
   Snapshot is "state|mode|fault|heartbeat|rejects|good", repeated every 10 seconds, so the MES always has the current picture.
   It is "LOST|<clock>" while Ignition has no data from the machine: the MES then gets a stop with code 420 (controller fault).
   Output: one standard signal envelope (up to three for a snapshot), or null for bad quality, passing states and anything else. */
(
  $SIGNALS := {
    "State": "STATE", "Mode": "MODE", "Count/Good": "GOOD_COUNT", "Count/Reject": "REJECT_COUNT",
    "Fault/Code": "FAULT", "Health/Heartbeat": "HEARTBEAT", "Mes/OrderAck": "ORDER_ACK", "Snapshot": "SNAPSHOT"
  };
  $NUMERIC := ["GOOD_COUNT", "REJECT_COUNT", "FAULT", "HEARTBEAT"];
  $STABLE := ["STOPPED", "IDLE", "SUSPENDED", "EXECUTE", "ABORTED", "HELD", "COMPLETE"];
  $m := $match(topic, /\.ignitionTagValues\.ignition\.(.+)$/);
  $parts := $exists($m) ? $split($m.groups[0], ".") : [];
  $n := $count($parts);
  $key2 := $n >= 2 ? $parts[$n - 2] & "/" & $parts[$n - 1] : "";
  $sig2 := $lookup($SIGNALS, $key2);
  $signal := $exists($sig2) ? $sig2 : $n >= 1 ? $lookup($SIGNALS, $parts[$n - 1]);
  $suffix := $exists($sig2) ? $key2 : $parts[$n - 1];
  $full := $join($parts, "/");
  $raw := value.value;
  $good := $type(value.quality) = "string" and $contains(value.quality, /^good/i);
  $usable := $exists($signal) and $good and $type($raw) in ["string", "number", "boolean"];
  $value := $not($usable) ? null : $signal in $NUMERIC ? $number($raw) : $signal in ["STATE", "MODE"] ? $uppercase($string($raw)) : $string($raw);
  $path := $substring($full, 0, $length($full) - $length($suffix) - 1);
  $envelope := function($name, $v) {{
    "edgePath": $path,
    "signal": $name,
    "value": $v,
    "timestamp": $now(),
    "source": "EDGE",
    "derived": false,
    "rolloverAt": $name in ["GOOD_COUNT", "REJECT_COUNT"] ? ($contains($full, "/m4/") ? 4294967296 : 2147483648) : null
  }};
  $snap := $signal = "SNAPSHOT" and $usable ? $split($string($raw), "|") : [];
  $not($usable) ? null :
  $signal = "SNAPSHOT" and $snap[0] = "LOST" ? $merge([$envelope("STATE", "STOPPED"), { "faultCode": 420 }]) :
  $signal = "SNAPSHOT" ? (
    $not($count($snap) in [5, 6]) ? null : $append($append(
      /* the reject total */
      [$envelope("REJECT_COUNT", $number($snap[4]))],
      /* the fault travels with the state, so the MES picks the right stop reason */
      $uppercase($snap[0]) in $STABLE ? [$merge([$envelope("STATE", $uppercase($snap[0])), { "faultCode": $number($snap[2]) }])] : []),
      /* the good total, once a minute */
      $count($snap) = 6 and $number($snap[5]) >= 100 and $substring($now(), 17, 1) = "0" ? [$envelope("GOOD_COUNT", $number($snap[5]))] : [])
  ) :
  $signal != "STATE" or $value in $STABLE ? $envelope($signal, $value) : null
)"""

SHAPE_ORDER = r"""(
  $links := [workunitDevice.edges.node];
  $ignition := $links[device.deviceDriverId = "ignition"][0].deviceId;
  $machine := edgeMachine.edges[0].node;
  /* only STANDARD machines have MES tags to write, and a primary device means the course's own flow writes */
  $canWrite := $exists($ignition) and $count($links[primary = true]) = 0 and $machine.integrationProfile = "STANDARD";
  $base := "[default]" & $machine.edgePath & "/";
  $secs := function($d) {(
    $g := $match($d ? $d : "", /PT(?:([\d.]+)H)?(?:([\d.]+)M)?(?:([\d.]+)S)?/)[0].groups;
    $n := function($s) { $s ? $number($s) : 0 };
    $n($g[0]) * 3600 + $n($g[1]) * 60 + $n($g[2])
  )};
  $wo := workOrderProcessDistribution.edges[0].node.workOrderProcess.workOrder;
  { "canWrite": $canWrite and $exists($wo.number), "deviceId": $ignition, "base": $base, "workunitId": $state.context.output.workunitId,
    "number": $string($wo.number), "product": $string($wo.product.code), "ideal": $secs(workunit.edges[0].node.idealDuration) }
)"""

ORDER_QUERY = r"""query ($wu: String!, $dist: String!) {
  workunit(where: { id: { _eq: $wu } }, first: 1) { edges { node { id idealDuration } } }
  workunitDevice(where: { workunitId: { _eq: $wu } }, first: 20) { edges { node { deviceId primary device { deviceDriverId } } } }
  edgeMachine(where: { workunitId: { _eq: $wu } }, first: 1) { edges { node { integrationProfile edgePath } } }
  workOrderProcessDistribution(where: { id: { _eq: $dist } }, first: 1) { edges { node { workOrderProcess { workOrder { number product { code } } } } } }
}"""

LIGHT_QUERY = r"""query ($wu: String!) {
  workunitDevice(where: { workunitId: { _eq: $wu } }, first: 20) { edges { node { deviceId primary device { deviceDriverId } } } }
  edgeMachine(where: { workunitId: { _eq: $wu } }, first: 1) { edges { node { integrationProfile edgePath } } }
  andonCall(where: { workunitId: { _eq: $wu }, status: { _in: ["OPEN", "ACKNOWLEDGED"] } }, first: 50) {
    edges { node { id status andonReason { customData } } } }
}"""

DECIDE_LIGHT = r"""(
  $links := [workunitDevice.edges.node];
  $ignition := $links[device.deviceDriverId = "ignition"][0].deviceId;
  $machine := edgeMachine.edges[0].node;
  /* only STANDARD machines have MES tags to write, and a primary device means the course's own flow writes */
  $canWrite := $exists($ignition) and $count($links[primary = true]) = 0 and $machine.integrationProfile = "STANDARD";
  $base := "[default]" & $machine.edgePath & "/";
  $calls := [andonCall.edges.node.{
    "status": status,
    "priority": $exists(andonReason.customData.priority) ? andonReason.customData.priority : 99,
    "color": $exists(andonReason.customData.lightColor) ? andonReason.customData.lightColor : "WHITE"
  }];
  $top := $sort($calls, function($a, $b) { $a.priority > $b.priority })[0];
  { "canWrite": $canWrite, "deviceId": $ignition, "base": $base, "edgePath": $machine.edgePath,
    "light": $exists($top) ? $top.color & ($top.status = "ACKNOWLEDGED" ? "_FLASH" : "") : "OFF" }
)"""

WRITE_TAGS = "mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }"

PUBLISH = "mutation ($p: [PublishMessagePayloadInput!]!) { publishMessages(payload: $p) { __typename } }"


def add(build, N):
    build("ignitionTrainingEdgeLine1", "Ignition 01 - Standard Signals From Ignition", "Edge",
          "Turns Ignition tag values from Line 1 into the course's standard signals. Installs switched off: select the tag subscriptions, switch off the course's Edge 01, 02 and 03, then switch this one on.",
          [
              N("normalize", "Normalize Ignition Event", "transform",
                "Reads the standard path from the subscription id and drops values with bad quality.",
                transform=NORMALIZE,
                nextNodes=['is-other', 'is-good', 'is-reject']),
              N("publish", "Publish Standard Signal", "mutate",
                "The same topic the course's Edge flows use, so the MES needs no change when a machine moves to Ignition.",
                api="Application",
                mutation=PUBLISH,
                variablesTransform='( $sig := [$][$type($) = "object" and $not(signal in ["GOOD_COUNT", "REJECT_COUNT"])]; { "p": $count($sig) > 0 ? [{ "topic": { "id": "mes.standardSignal" }, "messages": [$map($sig, function($s) { { "value": $s } })] }] : [] } )',
                nextNodes=[]),
              N("is-reject", "Has Rejects?", "ifElse",
                "Only reject totals go on, so nothing empty is sent.",
                transform='$count([$][$type($) = "object" and signal = "REJECT_COUNT"]) > 0',
                onTrueNextNodes=['hold-rejects'],
                onFalseNextNodes=[]),
              N("hold-rejects", "Hold Rejects", "delay",
                "Keeps messages in order: states go first, good counts 1.7 s later and rejects 3.3 s later.",
                delay=3300,
                nextNodes=['publish-rejects']),
              N("publish-rejects", "Publish Rejects", "mutate",
                "Every reject total goes this way, so they stay in order.",
                api="Application",
                mutation=PUBLISH,
                variablesTransform='( $sig := [$][$type($) = "object" and signal = "REJECT_COUNT"]; { "p": $count($sig) > 0 ? [{ "topic": { "id": "mes.standardSignal" }, "messages": [$map($sig, function($s) { { "value": $s } })] }] : [] } )',
                nextNodes=[]),
              N("is-other", "Has Anything But Counts?", "ifElse",
                "States, modes, faults, heartbeats and order acks go straight on.",
                transform='$count([$][$type($) = "object" and $not(signal in ["GOOD_COUNT", "REJECT_COUNT"])]) > 0',
                onTrueNextNodes=['publish'],
                onFalseNextNodes=[]),
              N("is-good", "Has Good Count?", "ifElse",
                "Good totals follow the state.",
                transform='$count([$][$type($) = "object" and signal = "GOOD_COUNT"]) > 0',
                onTrueNextNodes=['hold-good'],
                onFalseNextNodes=[]),
              N("hold-good", "Hold Good Count", "delay",
                "Lets a state sent at the same time go first.",
                delay=1700,
                nextNodes=['publish-good']),
              N("publish-good", "Publish Good Count", "mutate",
                "Every good total goes this way, so they stay in order.",
                api="Application",
                mutation=PUBLISH,
                variablesTransform='( $sig := [$][$type($) = "object" and signal = "GOOD_COUNT"]; { "p": $count($sig) > 0 ? [{ "topic": { "id": "mes.standardSignal" }, "messages": [$map($sig, function($s) { { "value": $s } })] }] : [] } )',
                nextNodes=[]),
              *[N(key, f"{m.upper()} {s.replace('.', ' ')}", "deviceSubscription",
                  f"Select the subscription ignition.demo.plant1.line1.{m}.{s}. It reads [default]demo/plant1/line1/{m}/{tag}.",
                  nextNodes=["normalize"]) for key, m, s, tag in TAGS],
          ], FOLDER, module=MODULE, lab="the Ignition add-on", active=False)

    build("ignitionTrainingOrderDownload", "Ignition 02 - Order Download Through Ignition", "Document",
          "Writes a loaded order to the machine's Ignition tags. Acts only on machines routed through Ignition.",
          [
              N("loaded", "Order Loaded On A Workunit", "dataChanges",
                "The same trigger as Document 01: MES Core's dispatch LOAD creates a ProductionSetupOutput.",
                api="Application",
                type="ProductionSetupOutput",
                operations=['Create'],
                nextNodes=['keep']),
              N("keep", "Keep Setup Output", "setContext",
                "A data change message carries value.before and value.after.",
                transform='{ "output": value.after }',
                nextNodes=['get']),
              N("get", "Get Machine, Devices And Order", "query",
                "All device links, to see which path writes to this machine.",
                api="application",
                query=ORDER_QUERY,
                variablesTransform='{ "wu": $state.context.output.workunitId, "dist": $state.context.output.workOrderProcessDistributionId }',
                nextNodes=['shape']),
              N("shape", "Shape Order", "transform",
                "Ideal duration is ISO 8601, such as PT1.5S; the machine wants seconds.",
                transform=SHAPE_ORDER,
                nextNodes=['job']),
              N("job", "Keep Order", "mergeContext",
                "The writes and the logs read it from the context.",
                transform='{ "job": $ }',
                nextNodes=['route']),
              N("route", "Written Through Ignition?", "ifElse",
                "False for a machine the course's Document 01 writes to, and for one without order tags.",
                transform="$state.context.job.canWrite",
                onTrueNextNodes=['write'],
                onFalseNextNodes=['skip']),
              N("write", "Write Order", "mutate",
                "The order first, on its own: the machine must never see the request before the order. The request goes false here and true in the next write, so every download is a fresh request.",
                api="Application",
                mutation=WRITE_TAGS,
                nextNodes=['written'],
                variablesTransform=r"""{ "p": { "deviceId": $state.context.job.deviceId, "functionId": "ignitionWriteTags", "functionTimeoutSeconds": 15,
  "request": [{ "tagPath": $state.context.job.base & "Mes/OrderReq", "value": false },
    { "tagPath": $state.context.job.base & "Order/Number", "value": $state.context.job.number },
    { "tagPath": $state.context.job.base & "Order/Product", "value": $state.context.job.product },
    { "tagPath": $state.context.job.base & "Order/IdealCycleTime", "value": $state.context.job.ideal }] } }"""),
              N("written", "Order Written?", "ifElse",
                "No request unless every tag took its value.",
                transform="$not($boolean(executeDeviceFunction.error)) and $count([executeDeviceFunction.response]) = 4 and $count([executeDeviceFunction.response][$not($contains($string(quality), /^good/i))]) = 0",
                onTrueNextNodes=['request'],
                onFalseNextNodes=['failed']),
              N("request", "Request Download", "mutate",
                "The machine answers on Mes/OrderAck, which the MES sees as ORDER_ACK.",
                api="Application",
                mutation=WRITE_TAGS,
                nextNodes=['requested'],
                variablesTransform=r"""{ "p": { "deviceId": $state.context.job.deviceId, "functionId": "ignitionWriteTags", "functionTimeoutSeconds": 15,
  "request": [{ "tagPath": $state.context.job.base & "Mes/OrderReq", "value": true }] } }"""),
              N("requested", "Request Written?", "ifElse",
                "Checks the last write too.",
                transform="$not($boolean(executeDeviceFunction.error)) and $count([executeDeviceFunction.response]) = 1 and $count([executeDeviceFunction.response][$not($contains($string(quality), /^good/i))]) = 0",
                onTrueNextNodes=['done'],
                onFalseNextNodes=['failed']),
              N("done", "Log Download", "log",
                "The acknowledgment arrives later, as a signal.",
                messageTransform='"Order " & $state.context.job.number & " downloaded to " & $state.context.job.workunitId & " through Ignition"',
                level="Info",
                includeContext=False,
                includePayload=False,
                nextNodes=[]),
              N("failed", "Log Failed Write", "log",
                "Includes Ignition's answer for each tag.",
                messageTransform='"Order " & $state.context.job.number & " did not reach " & $state.context.job.workunitId & " through Ignition"',
                level="Error",
                includeContext=False,
                includePayload=True,
                nextNodes=[]),
              N("skip", "Log Skipped", "log",
                "Not an Ignition machine.",
                messageTransform='"Order for " & $state.context.job.workunitId & " is not written through Ignition"',
                level="Info",
                includeContext=False,
                includePayload=False,
                nextNodes=[]),
          ], FOLDER, module=MODULE, lab="the Ignition add-on")

    build("ignitionTrainingAndonLight", "Ignition 03 - Andon Light Through Ignition", "Document",
          "Sets a machine's stack light through its Ignition tag. Acts only on machines routed through Ignition.",
          [
              N("changed", "Andon Call Changed", "dataChanges",
                "The same trigger as Core Ext 02: a call is raised, acknowledged or resolved.",
                api="Application",
                type="AndonCall",
                operations=['Create', 'Update'],
                nextNodes=['get']),
              N("get", "Get Machine, Devices And Open Calls", "query",
                "All device links, to see which path drives this light.",
                api="application",
                query=LIGHT_QUERY,
                variablesTransform='{ "wu": value.after.workunitId }',
                nextNodes=['decide']),
              N("decide", "Decide Light", "transform",
                "Core Ext 02's rule: the highest-priority open call sets the color, flashing once acknowledged.",
                transform=DECIDE_LIGHT,
                nextNodes=['job']),
              N("job", "Keep Decision", "setContext",
                "The write and the logs read it from the context.",
                transform='{ "job": $ }',
                nextNodes=['route']),
              N("route", "Written Through Ignition?", "ifElse",
                "False for a machine Core Ext 02 writes to, and for one without a light.",
                transform="$state.context.job.canWrite",
                onTrueNextNodes=['write'],
                onFalseNextNodes=[]),
              N("write", "Set Stack Light", "mutate",
                "One tag, written by Ignition.",
                api="Application",
                mutation=WRITE_TAGS,
                nextNodes=['written'],
                variablesTransform=r"""{ "p": { "deviceId": $state.context.job.deviceId, "functionId": "ignitionWriteTags", "functionTimeoutSeconds": 15,
  "request": [{ "tagPath": $state.context.job.base & "Mes/AndonLight", "value": $state.context.job.light }] } }"""),
              N("written", "Light Written?", "ifElse",
                "Ignition answers with a quality for the tag.",
                transform="$not($boolean(executeDeviceFunction.error)) and $count([executeDeviceFunction.response]) = 1 and $count([executeDeviceFunction.response][$not($contains($string(quality), /^good/i))]) = 0",
                onTrueNextNodes=['done'],
                onFalseNextNodes=['failed']),
              N("done", "Log Light", "log",
                "What the light shows now.",
                messageTransform='"Light on " & $state.context.job.edgePath & " set to " & $state.context.job.light & " through Ignition"',
                level="Info",
                includeContext=False,
                includePayload=False,
                nextNodes=[]),
              N("failed", "Log Failed Write", "log",
                "Includes Ignition's answer.",
                messageTransform='"Light on " & $state.context.job.edgePath & " could not be set to " & $state.context.job.light & " through Ignition"',
                level="Error",
                includeContext=False,
                includePayload=True,
                nextNodes=[]),
          ], FOLDER, module=MODULE, lab="the Ignition add-on")
