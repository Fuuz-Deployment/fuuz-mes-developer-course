"""The Line 1 screens built in Fuuz: the same machines as the Ignition project line1, for the Ignition add-on.

How a value gets to the screen, with no timer and no query on a schedule:

  Ignition tag -> Fuuz gateway -> flow "Ignition 04" (type Screen, runs while the screen is open) -> LineValues table -> elements

When a screen opens, the same flow calls "Ignition 05" to read every tag once, because Ignition sends a value only when it changes.
Flow "Ignition 06" checks and writes what someone sends back. It writes FromFuuz memory tags, never the machine.
"""
from types import SimpleNamespace

LIVE, READ, WRITE = "ignitionTrainingLiveLine1", "ignitionTrainingReadLine1", "ignitionTrainingWriteMachine"
OVERVIEW, MACHINE = "IgnitionLineOverview", "IgnitionMachine"
OVERVIEW_PATH, MACHINE_PATH = "/ignitionTrainingMes/line1", "/ignitionTrainingMes/machine"
LINE = "demo/plant1/line1/"
MACHINES = [("m1", "M1 Filler"), ("m2", "M2 Capper"), ("m3", "M3 Case Packer"), ("m4", "M4 Checkweigher")]
LOW, HIGH, LONGEST = 100, 600, 100   # what may be sent: units a minute, characters
STALE = 30000   # ms without a snapshot before a machine shows "No data": Ignition sends one every 10 seconds

COMMON = ["State", "Report/Snapshot", "Report/Good", "Report/Reject", "Report/Speed", "FromFuuz/SpeedTarget", "FromFuuz/Message"]
STANDARD = ["Mode", "Rate/SetSpeed", "Fault/Code", "Fault/Text", "Flow/Starved", "Flow/Blocked"]
PACKML = ["Order/Number", "Order/Product", "Mes/AndonLight"]
TAGS = {"m1": COMMON + STANDARD + PACKML, "m2": COMMON + STANDARD + PACKML, "m3": COMMON + STANDARD,
        "m4": COMMON + ["Report/Weight", "Raw/NominalWeight", "Raw/RejectBinFull"]}
# subscriptions module 11 already makes, by tag; the others are new
HAVE = {"State", "Mode", "Fault/Code", "Report/Snapshot", "Report/Good", "Report/Reject"}


def subscription_name(machine, tag):
    return f"ignition.demo.plant1.line1.{machine}.{tag.replace('/', '.')}"


def new_subscriptions():
    return [(m, t, 5 if t.startswith("Report/") else 1) for m, _ in MACHINES for t in TAGS[m] if t not in HAVE]


def subscriptions_graphql():
    """The learner's file: the subscriptions the screens need on top of the add-on's own 27."""
    rows = new_subscriptions()
    subs = "\n".join(
        f'    {{ create: {{ id: "{subscription_name(m, t)}", name: "{subscription_name(m, t)}", deviceGatewayDeviceId: "YOUR_GATEWAY_DEVICE_ID",\n'
        f'      deviceSubscriptionTypeId: "ignitionTagValues", updateFrequencySeconds: {seconds}, publishLocalOnly: false,\n'
        f'      configuration: {{ tagPath: "[default]{LINE}{m}/{t}", storeAndForward: false, continuousValues: false }} }} }}' for m, t, seconds in rows)
    return f"""# The {len(rows)} tag subscriptions for the Line 1 screens in Fuuz. Run subscriptions.graphql first: the screens use its 27 too.
# Replace YOUR_GATEWAY_DEVICE_ID, then run this once in the API Explorer.
mutation {{
  createDeviceSubscription(payload: [
{subs}
  ]) {{ id }}
}}
"""


# ---------- flows ----------
SHAPE = f"""/* A second of tag events in, one row for each tag out. The last value of a tag wins.
   Each event is {{ "topic", "value": {{ "value", "quality", "timestamp", "tagPath" }} }}. */
(
  $events := $reduce($, $append, []);
  $all := [$events[$contains($string(value.tagPath), "{LINE}")].(
    $at := value.timestamp;
    $good := $contains($string(value.quality), /^good/i);
    {{ "id": $substringAfter(value.tagPath, "{LINE}"), "good": $good, "value": $good ? value.value : null,
      "since": $type($at) = "number" ? $at : $type($at) = "string" ? $toMillis($at) : $millis(), "ms": $millis() }}
  )];
  $byTag := $all{{ id: $[-1] }};
  {{ "rows": $count($all) > 0 ? [$each($byTag, function($v) {{ $v }})] : [] }}
)"""

FIND = """query { workunitDevice(where: { workunitId: { _in: ["M1", "M2", "M3", "M4"] }, device: { deviceDriverId: { _eq: "ignition" } } }, first: 1) { edges { node { deviceId } } } }"""
CALL = "mutation ($p: ExecuteDeviceFunctionPayloadInput!) { executeDeviceFunction(payload: $p) { response error } }"
PATHS = ", ".join(f'"{m}/{t}"' for m, _ in MACHINES for t in TAGS[m])
READ_VARS = f"""{{ "p": {{ "deviceId": workunitDevice.edges[0].node.deviceId, "functionId": "ignitionReadTags", "functionTimeoutSeconds": 15,
  "request": [[{PATHS}].{{ "tagPath": "[default]{LINE}" & $ }}] }} }}"""
FIRST = """(
  $answer := $exists(rows) ? $ : data;
  { "rows": $append([{ "id": "loaded", "good": true, "value": true, "ms": $millis() }], [$answer.rows.$merge([$, { "ms": $millis() }])]) }
)"""
ROWS = f"""/* One row for each tag, in the same shape as the live values. */
{{ "rows": [executeDeviceFunction.response.tags.(
  $at := timestamp;
  $good := $contains($string(quality), /^good/i);
  {{ "id": $substringAfter(tagPath, "{LINE}"), "good": $good, "value": $good ? value : null,
    "since": $type($at) = "number" ? $at : $type($at) = "string" ? $toMillis($at) : null }}
)] }}"""

CHECK = f"""/* Fuuz decides what may be written, so every screen gets the same limits. */
(
  $speed := $type(speedTarget) = "number" ? speedTarget : null;
  $text := $exists(message) and message != null ? $string(message) : "";
  $problem := $not(machine in ["m1", "m2", "m3", "m4"]) ? "Pick a machine first." :
    $speed = null or $speed < {LOW} or $speed > {HIGH} ? "Enter a speed target from {LOW} to {HIGH} units a minute." :
    $length($text) > {LONGEST} ? "Keep the message to {LONGEST} characters." : "";
  {{ "ok": $problem = "", "message": $problem, "machine": machine, "speed": $speed, "text": $text }}
)"""
WRITE_VARS = f"""{{ "p": {{ "deviceId": workunitDevice.edges[0].node.deviceId, "functionId": "ignitionWriteTags", "functionTimeoutSeconds": 15,
  "request": [{{ "tagPath": "[default]{LINE}" & $state.context.job.machine & "/FromFuuz/SpeedTarget", "value": $state.context.job.speed }},
    {{ "tagPath": "[default]{LINE}" & $state.context.job.machine & "/FromFuuz/Message", "value": $state.context.job.text }}] }} }}"""
ANSWER = """(
  $answers := [executeDeviceFunction.response];
  $good := $count($answers[$contains($string(quality), /^good/i)]);
  $not($boolean(executeDeviceFunction.error)) and $count($answers) = 2 and $good = 2
    ? { "ok": true, "message": "Ignition took the speed target and the message." }
    : { "ok": false, "message": "Ignition didn't take the values. Check the Ignition connection, then try again." }
)"""


SILENT = '{ "ok": false, "message": "Ignition didn\'t answer. When the machine shows live values again, look under In Ignition now before you send again." }'


EVERY_TAG = {"deviceSubscription": {"id": "#", "name": "#", "label": "#"}}


def live_nodes(N, source=None):
    """source: the device and gateway to listen to. Empty in the package, because each app has its own.
    The subscription is # (all of the device's subscriptions). The designer's list doesn't offer #, so the package brings it."""
    return [
        N("opened", "Screen Opened", "request", "Runs once, when a Line 1 screen opens.", nextNodes=["first"]),
        N("first", "Read Every Tag Once", "executeFlow", "Ignition sends a value only when it changes, so the first values are read.", flowId=READ, payloadTransform="{}", nextNodes=["stamp"]),
        N("stamp", "Shape The First Values", "transform", "Adds when they arrived, and one row that tells the screen the first read is done.", transform=FIRST, nextNodes=["show"]),
        N("tags", "Line 1 Tags", "deviceSubscription", "Select your Ignition device, then its gateway. Keep # in Device Subscription: it means every subscription of that device. It listens only while the screen is open.",
          **{**EVERY_TAG, **(source or {})}, nextNodes=["collect"]),
        N("collect", "Collect For One Second", "collect", "Redraws the screen once a second at most, however fast the tags change.",
          batchCount=1000, batchTimeMs=1000, payloadCombinationStrategy="index", contextCombinationStrategy="first", nextNodes=["shape"]),
        N("shape", "Newest Of Each Tag", "transform", "Turns the tag events into rows: the tag, its value and when Ignition set it. A value with bad quality is left empty.",
          transform=SHAPE, nextNodes=["any"]),
        N("any", "Any Line 1 Values?", "ifElse", "Other tags on the same gateway are left out.", transform="$count(rows) > 0", onTrueNextNodes=["show"], onFalseNextNodes=[]),
        N("show", "Update The Screen", "changeTableData", "Puts the rows in the screen's LineValues table. Every element that reads them redraws. Nothing is saved.",
          screenElementTransform='"LineValues"', action="upsertRows", rowsTransform="rows", nextNodes=[])]


def read_nodes(N):
    return [
        N("src", "Asked By The Screen", "request", "Called once when a Line 1 screen opens.", nextNodes=["try"]),
        N("try", "Try", "tryCatch", "If Ignition doesn't answer, the screen still opens and says so.", tryNextNodes=["find"], catchNextNodes=["none"]),
        N("find", "Find The Ignition Device", "query", "The device that Line 1's machines were linked to in module 12.", api="Application", query=FIND, variablesTransform="{}", nextNodes=["read"]),
        N("read", "Read The Tags", "mutate", "One request for every tag the screens show.", api="Application", mutation=CALL, variablesTransform=READ_VARS, nextNodes=["rows"]),
        N("rows", "Shape The Rows", "transform", "The same row shape as the live values.", transform=ROWS, nextNodes=["answer"]),
        N("none", "No Values", "transform", "The screen shows No data for every machine.", transform='{ "rows": [] }', nextNodes=["answer"]),
        N("answer", "Respond", "response", "Gives the rows to the screen.", responseTransform='{ "rows": rows }', nextNodes=[])]


def write_nodes(N):
    return [
        N("src", "Values To Send", "request", "Called with { machine, speedTarget, message }.", nextNodes=["check"]),
        N("check", "Check Limits", "transform", "Nothing reaches Ignition unless it passes here.", transform=CHECK, nextNodes=["keep"]),
        N("keep", "Keep The Request", "setContext", "The next steps need it after the query.", transform='{ "job": $ }', nextNodes=["allowed"]),
        N("allowed", "Within Limits?", "ifElse", "A refused request goes straight back with its reason.", transform="ok", onTrueNextNodes=["try"], onFalseNextNodes=["answer"]),
        N("try", "Try", "tryCatch", "If Ignition doesn't answer, the screen says so in plain words.", tryNextNodes=["find"], catchNextNodes=["silent"]),
        N("find", "Find The Ignition Device", "query", "The device that Line 1's machines were linked to in module 12.", api="Application", query=FIND, variablesTransform="{}", nextNodes=["write"]),
        N("write", "Write To Ignition", "mutate", "Two memory tags in the machine's FromFuuz folder. The machine itself isn't changed.", api="Application",
          mutation=CALL, variablesTransform=WRITE_VARS, nextNodes=["result"]),
        N("result", "Check Quality", "transform", "A write counts only when Ignition gives both tags good quality.", transform=ANSWER, nextNodes=["answer"]),
        N("silent", "No Answer", "transform", "The connection to Ignition is down, or the device isn't linked.", transform=SILENT, nextNodes=["answer"]),
        N("answer", "Respond", "response", "Tells the screen what happened.", responseTransform='{ "ok": ok, "message": message }', nextNodes=[])]


def flows(N):
    """Ignition 04 to 07: id, name, type, nodes, description."""
    import line1_mes_screens
    return [
        (LIVE, "Ignition 04 - Live Line 1 Values", "Screen", live_nodes(N),
         "Sends each Ignition tag change to the open Line 1 screens. Nothing is saved, and nothing runs on a timer."),
        (READ, "Ignition 05 - Read Line 1 Once", "System", read_nodes(N),
         "Reads the Line 1 tags once, when a Line 1 screen opens."),
        (WRITE, "Ignition 06 - Send To A Machine Screen", "System", write_nodes(N),
         "Checks a speed target and a message, then writes them to the machine's FromFuuz tags in Ignition."),
        (line1_mes_screens.SHIFT_FLOW, "Ignition 07 - Shift So Far", "System", line1_mes_screens.shift_nodes(N),
         "Works out the shift under way for Line 1 from the MES's state and production history. Nothing is saved."),
    ]


# ---------- screens ----------
ROW = '$components.LineValues.data[id = %s & "/%s"]'
WORDS = '{ "EXECUTE": "Running", "HELD": "Held", "ABORTED": "Aborted", "STOPPED": "Stopped", "IDLE": "Idle", "SUSPENDED": "Suspended" }'


def value(m, tag):
    return (ROW % (m, tag)) + ".value"


def defs(m):
    """What the expressions on both screens share. m is a JSONata expression for the machine's folder, such as "m1"."""
    return (f'$m := {m};\n  $snap := {ROW % ("$m", "Report/Snapshot")};\n'
            '  $live := $snap.good = true and $type($snap.ms) = "number" and $not($contains($string($snap.value), /^LOST/)) and $millis() - $snap.ms < %d;\n' % STALE
            + '  $loaded := $live or $exists($components.LineValues.data[id = "loaded"]) or $millis() - $components.Screen.context.openedAt > 20000;\n'
            '  $none := $loaded ? "No data" : "Loading";\n'
            + f'  $state := {value("$m", "State")};\n'
            f'  $fault := {value("$m", "Fault/Code")} > 0 and $state != "EXECUTE" ? {value("$m", "Fault/Text")} : "";\n'
            '  $fault := $type($fault) = "string" ? $fault : "";\n'
            f'  $bin := {value("$m", "Raw/RejectBinFull")} = true;\n'
            '  $problem := $not($live) ? ($loaded ? "No data from Ignition" : "") : $state = "ABORTED" ? "Aborted" & ($fault != "" ? ": " & $fault : "") :\n'
            '    $fault != "" ? $fault : $state = "HELD" ? "Held" : $bin ? "Reject bin full" : "";\n'
            f'  $word := $not($live) ? $none : ( $w := $lookup({WORDS}, $string($state)); $exists($w) ? $w : "Unknown" );\n')


def calc(m, result):
    return "(\n  " + defs(m) + "  " + result + "\n)"


def number(m, tag, unit="", picture="#,##0"):
    return calc(m, f'$v := {value("$m", tag)}; $live and $type($v) = "number" ? $formatNumber($v, "{picture}") & "{unit}" : $none')


def words(m, tag, empty="None"):
    return calc(m, f'$v := {value("$m", tag)}; $live and $exists($v) and $v != null ? ($string($v) = "" ? "{empty}" : $string($v)) : $none')


def light(m):
    """The stack light in words: RED_FLASH reads "Red, flashing"."""
    return calc(m, f'$v := {value("$m", "Mes/AndonLight")}; $c := $split($string($v), "_");\n'
                   '  $live and $type($v) = "string" and $v != "" ? $uppercase($substring($c[0], 0, 1)) & $lowercase($substring($c[0], 1)) & ($count($c) > 1 ? ", flashing" : "") : $none')


def yes_no(m, tag, yes="Yes", no="No"):
    return calc(m, f'$v := {value("$m", tag)}; $live and $type($v) = "boolean" ? ($v ? "{yes}" : "{no}") : $none')


AGE = ('( $min := $floor(($millis() - $at) / 60000); $min < 1 ? "just now" : $min < 60 ? $string($min) & " min ago" : '
       '$min < 1440 ? $string($floor($min / 60)) & " h " & $string($min % 60) & " min ago" : $string($floor($min / 1440)) & " days ago" )')
TICK = 5000   # works the text out again from values already on the screen, so a machine that goes quiet turns to "No data"


# the machine a screen shows: the button pressed last, or the one in the address
PICK = ('( $id := $components.Screen.context.machine ? $components.Screen.context.machine : $lowercase($string($metadata.urlParameters.id)); '
        '$id in ["m1", "m2", "m3", "m4"] ? $id : "m1" )')


def build(screens, folder):
    """Writes the screens' designs to folder."""
    T = screens.T

    def bare_form(s, parent, nid, name, transform="{}", **over):
        s.add(parent, nid, "Form", name, query={"api": "Application", "query": None, "dataPath": "edges[0]", "dataTransform": {"transform": transform, "remote": False},
              "dataSubscription": {"enabled": False}, "autoLoad": True, "fields": ["id"], "disableDataChangeIndicator": True}, blockNavigationWhenDirty=False,
              enableConfirmOnDataChanged=False, **{"flexGrow": False, "flexShrink": False, "height": "auto", **over})

    def ticking(expression, key):
        return {**T(expression, key), "__refreshInterval": TICK}

    def show(s, parent, nid, label, expression, font="h6", width="auto", grow=True):
        screens.box(s, parent, nid + "Cell", "column", padding=0, gap="0px", width=width, flexGrow=grow, style={"minWidth": "110px", "flex": "1 1 110px"} if grow else {})
        screens.display(s, nid + "Cell", nid, "ValuesForm", label, expression, path=nid, font=font, clock=TICK)
        s.design[nid]["props"].update(padding=0, labelFontSize="caption")
        if not label:
            s.design[nid]["props"].update(label=" ", labelPosition={"id": "null", "label": "None"})

    def chip(s, parent, nid, m):
        """The state in words. Color only marks a problem: red for no data or an abort, amber for a hold or a wait."""
        screens.box(s, parent, nid + "Chip", padding=0, width="auto", flexWrap=False, style=ticking(calc(m, (
            '$bad := $loaded and $not($live) or $state = "ABORTED"; $warn := $state in ["HELD", "SUSPENDED"];\n'
            '  { "padding": "4px 12px", "borderRadius": "999px", "border": "1px solid " & ($bad ? "#FF9890" : $warn ? "#FFD04D" : "#5A5A5A"),\n'
            '    "background": $bad ? "#3D1513" : $warn ? "#3A2E05" : "transparent" }')), nid + "ChipStyle"))
        screens.display(s, nid + "Chip", nid, "ValuesForm", " ", calc(m, "$word"), path=nid, font="body2", width="auto", clock=TICK)
        s.design[nid]["props"].update(padding=0, labelPosition={"id": "null", "label": "None"})

    def values_table(s):
        """Holds the values. It has no height, so it isn't seen: open it in the designer to see the rows."""
        screens.box(s, "ROOT", "valuesBox", "column", padding=0, gap="0px", height="0px", style={"height": "0px", "overflow": "hidden", "marginTop": "-16px"})
        s.add("valuesBox", "values", "Table", "LineValues", margin=0, width="100%", height="1", flexGrow=False, query={
            "api": "Application", "query": None, "dataPath": "edges", "dataTransform": {"transform": '{ "edges": [] }', "remote": False},
            "dataSubscription": {"enabled": False}, "autoLoad": False, "fields": ["id"], "disableDataChangeIndicator": True, "filterPredicate": {}},
            selectable="none", showToolPanels=False, showStatusBar=False, enableGrouping=False, enableCharts=False, showColumnMenu=False, hideTableHeader=False, tableName=" ")
        for f, label in (("id", "Tag"), ("value", "Value"), ("good", "Good quality"), ("since", "Set at"), ("ms", "Received at")):
            screens.col(s, "values", "v" + f.capitalize(), f, label)
        s.design["ROOT"]["props"].update(screenDataFlowIds=[LIVE], pageLoadDataFlowIds=[LIVE])

    def alarms(s, parent):
        """What needs attention now, one row for each machine that has something."""
        screens.card(s, parent, "alarms", gap="8px")
        screens.section(s, "alarms", "alarmsTitle", "Active alarms")
        for m, name in MACHINES:
            q = f'"{m}"'
            screens.box(s, "alarms", m + "Alarm", padding=12, gap="16px", borderRadius=6, hidden=ticking(calc(q, '$problem = ""'), m + "AlarmHidden"), style=ticking(calc(q, (
                '$red := $not($live) or $state = "ABORTED" or $fault != "";\n'
                '  { "background": $red ? "#3D1513" : "#3A2E05", "boxShadow": "inset 4px 0 0 " & ($red ? "#FF9890" : "#FFD04D") }')), m + "AlarmStyle"))
            show(s, m + "Alarm", m + "AlarmText", name, calc(q, "$problem"), font="body1")
            # the fault code stays after a restart, so the same fault again keeps its old time: the state change is then the later one
            show(s, m + "Alarm", m + "AlarmAge", "Started", calc(q, (
                f'$at := $not($live) ? $snap.ms : $fault != "" ? $max([{ROW % ("$m", "Fault/Code")}.since, {ROW % ("$m", "State")}.since]) : $bin ? {ROW % ("$m", "Raw/RejectBinFull")}.since : {ROW % ("$m", "State")}.since;\n'
                f'  $type($at) = "number" ? {AGE} : "Unknown"')), font="body1")
        none = "(\n  $none := function($k) {" + calc("$k", '$problem = ""') + '};\n  $none("m1") and $none("m2") and $none("m3") and $none("m4")\n)'
        screens.box(s, "alarms", "noAlarms", padding=0, hidden=ticking("$not(" + none + ")", "noAlarmsHidden"))
        screens.rich(s, "noAlarms", "noAlarmsText", [("No active alarms on Line 1.", 14, [])])

    def picker(s):
        """One button for each machine."""
        screens.box(s, "ROOT", "picker", padding=0, gap="8px")
        for m, name in MACHINES:
            screens.box(s, "picker", m + "Pick", padding=0, width="auto", style=T(
                '{ "borderBottom": "3px solid " & (' + PICK + f' = "{m}" ? "#FF9804" : "transparent") }}', m + "PickStyle"))
            screens.button(s, m + "Pick", m + "Button", m.upper() + "Button", name,
                           [{"type": "transformation", "transformation": f'$components.Screen.fn.setContextValue("machine", "{m}")'}], color="secondary", height="44px")

    opened = '$components.Screen.fn.setContextValue("openedAt", $millis())'

    # ---------- Line 1 Overview ----------
    s = screens.Screen(OVERVIEW, "Line 1 Overview", page_load=opened)
    screens.header(s, "Line 1 overview", "Live from Ignition: what each machine is doing now, and what needs attention.")
    bare_form(s, "ROOT", "valuesForm", "ValuesForm")
    screens.box(s, "valuesForm", "stack", "column", padding=0, gap="16px")
    # four to a row on a desktop, two on a tablet, one on a phone
    screens.grid(s, "stack", "machines", 4, min_cell="min(calc(50% - 8px), calc((1100px - 100%) * 999)), calc((600px - 100%) * 999)", padding=0)
    for m, name in MACHINES:
        q = f'"{m}"'
        screens.card(s, "machines", m, gap="12px")
        screens.box(s, m, m + "Head", padding=0, flexWrap=False, justifyContent="space-between")
        screens.rich(s, m + "Head", m + "Name", [(name, 18, ["BOLD"])], width="auto")
        chip(s, m + "Head", m + "State", q)
        screens.box(s, m, m + "Counts", padding=0, gap="12px", alignItems="flex-start")
        show(s, m + "Counts", m + "Good", "Good units", number(q, "Report/Good"))
        show(s, m + "Counts", m + "Reject", "Rejects", number(q, "Report/Reject"))
        show(s, m + "Counts", m + "Speed", "Units a minute", number(q, "Report/Speed"))
        screens.button(s, m, m + "Open", m.upper() + "OpenButton", "Open " + name,
                       [{"type": "transformation", "transformation": f'$navigateTo("{MACHINE_PATH}/{m}")'}], color="secondary", height="44px")
    alarms(s, "stack")
    values_table(s)
    s.save(folder)

    # ---------- Machine ----------
    kind = lambda *ids: T("$not(" + PICK + " in [" + ", ".join(f'"{i}"' for i in ids) + "])", "kind" + "".join(ids))
    s = screens.Screen(MACHINE, "Line 1 Machine", page_load=opened)
    screens.header(s, "Line 1 machine", "One machine, live from Ignition. What you send appears on the operator's Ignition screen.")
    picker(s)
    # a form stretches to fill the page, which would leave a gap above the send card: the box keeps it to its own height
    screens.box(s, "ROOT", "valuesArea", "column", padding=0, gap="0px", flexGrow=False, flexShrink=False, height="auto")
    bare_form(s, "valuesArea", "valuesForm", "ValuesForm")
    screens.box(s, "valuesForm", "stack", "column", padding=0, gap="16px")

    def group(nid, title, hidden=False, parent="stack"):
        screens.card(s, parent, nid, gap="12px", hidden=hidden)
        screens.section(s, nid, nid + "Title", title)
        screens.box(s, nid, nid + "Row", padding=0, gap="16px", alignItems="flex-start")
        return nid + "Row"

    screens.card(s, "stack", "now", gap="12px")
    screens.box(s, "now", "nowRow", padding=0, gap="16px")
    chip(s, "nowRow", "state", PICK)
    show(s, "nowRow", "fault", "Needs attention", calc(PICK, '$problem = "" ? "Nothing" : $problem'), font="body1")
    screens.button(s, "nowRow", "helpButton", "HelpButton", "Call for help",
                   [{"type": "transformation", "transformation": f'$navigateTo("/ignitionTrainingMes/help/" & {PICK})'}], color="secondary", height="44px")
    row = group("production", "Production")
    show(s, row, "good", "Good units", number(PICK, "Report/Good"))
    show(s, row, "reject", "Rejects", number(PICK, "Report/Reject"))
    show(s, row, "speed", "Units a minute", number(PICK, "Report/Speed"))
    for nid, label, expression in (("setSpeed", "Set speed, units a minute", number(PICK, "Rate/SetSpeed")),
                                   ("mode", "Mode", calc(PICK, f'$v := $string({value("$m", "Mode")}); $live and $v != "" ? $substring($v, 0, 1) & $lowercase($substring($v, 1)) : $none')),
                                   ("starved", "Waiting for units", yes_no(PICK, "Flow/Starved")), ("blocked", "Blocked ahead", yes_no(PICK, "Flow/Blocked"))):
        show(s, row, nid, label, expression)
        s.design[nid + "Cell"]["props"]["hidden"] = kind("m1", "m2", "m3")
    row = group("order", "Work order", kind("m1", "m2"))
    show(s, row, "orderNumber", "Order", words(PICK, "Order/Number"))
    show(s, row, "product", "Product", words(PICK, "Order/Product"))
    show(s, row, "light", "Stack light", light(PICK))
    row = group("weight", "Weight", kind("m4"))
    show(s, row, "lastWeight", "Last weight, g", number(PICK, "Report/Weight", picture="#,##0.0"))
    show(s, row, "nominal", "Nominal weight, g", number(PICK, "Raw/NominalWeight"))
    show(s, row, "bin", "Reject bin", yes_no(PICK, "Raw/RejectBinFull", "Full", "OK"))
    row = group("fromFuuz", "In Ignition now")
    show(s, row, "sentSpeed", "Speed target, units a minute", calc(PICK, f'$v := {value("$m", "FromFuuz/SpeedTarget")}; $live and $type($v) = "number" ? ($v = 0 ? "None yet" : $formatNumber($v, "#,##0")) : $none'))
    show(s, row, "sentText", "Message", words(PICK, "FromFuuz/Message", "None yet"))

    screens.card(s, "ROOT", "send", gap="8px")
    screens.section(s, "send", "sendTitle", "Send to the operator", f"A speed target from {LOW} to {HIGH} units a minute, and a short message. The operator decides: the machine's speed doesn't change by itself.")
    bare_form(s, "send", "sendForm", "SendForm")
    screens.box(s, "sendForm", "sendRow", padding=0, gap="8px", alignItems="flex-end")
    screens.field(s, "sendRow", "speedTarget", "IntegerInput", "SendForm", "speedTarget", "Speed target", width="180px", required=True)
    screens.field(s, "sendRow", "message", "TextInput", "SendForm", "message", "Message", width="360px")
    D = "$components.SendForm.data."
    screens.button(s, "sendRow", "sendButton", "SendButton", "Send to operator", [{"type": "transformation", "transformation": (
        f'(\n  $r := $executeFlow("{WRITE}", {{ "machine": {PICK}, "speedTarget": {D}speedTarget, "message": {D}message }});\n'
        '  $a := $exists($r.message) ? $r : $r.data;\n'
        '  $addNotificationMessage($exists($a.message) ? $a.message : "Fuuz gave no answer. Try again.", '
        '{ "severity": $a.ok = true ? "success" : "warning", "snackbar": true })\n)')}],
        disabled="true", height="44px")
    # nothing to send to while the machine shows No data
    s.design["sendButton"]["props"]["disabled"] = ticking(calc(PICK, f'$not($live and $type({D}speedTarget) = "number")'), "sendButtonDisabled")
    values_table(s)
    s.save(folder)

    import line1_mes_screens
    line1_mes_screens.build(screens, folder, SimpleNamespace(bare_form=bare_form, ticking=ticking, show=show, chip=chip, values_table=values_table,
                                                             alarms=alarms, picker=picker, opened=opened, tick=TICK))


ROUTES = [("ignitionLineOverviewRoute", "Line 1 Overview", OVERVIEW_PATH, "ignitionLineOverview", True),
          ("ignitionMachineRoute", "Line 1 Machine", MACHINE_PATH, "ignitionMachine", True),
          ("ignitionMachineOneRoute", "Line 1 Machine", MACHINE_PATH + "/:id", "ignitionMachine", False)]
