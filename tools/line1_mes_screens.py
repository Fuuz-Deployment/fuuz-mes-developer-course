"""Five more Line 1 screens in Fuuz: Alarms, Shift, Work Orders, Call for Help and Ignition Connection.

line1_screens.py builds them with its own helpers (kit). What Ignition knows arrives as on the first two screens. What the MES
knows is read when a screen opens and again when the MES announces a change, so nothing here reads on a schedule.
"""
import json
import line1_screens as L

SHIFT_FLOW, ACTIONS = "ignitionTrainingShiftSoFar", "mesDevCourseCoreAndonActions"
ALARMS, SHIFT, ORDERS, HELP, CONNECTION = "IgnitionAlarms", "IgnitionShift", "IgnitionWorkOrders", "IgnitionCallForHelp", "IgnitionConnection"
BASE = "/ignitionTrainingMes"
HELP_PATH = BASE + "/help"
UNITS = '["M1", "M2", "M3", "M4"]'

ROUTES = [("ignitionAlarmsRoute", "Line 1 Alarms", BASE + "/alarms", "ignitionAlarms", True),
          ("ignitionShiftRoute", "Line 1 Shift", BASE + "/shift", "ignitionShift", True),
          ("ignitionWorkOrdersRoute", "Line 1 Work Orders", BASE + "/orders", "ignitionWorkOrders", True),
          ("ignitionCallForHelpRoute", "Line 1 Call For Help", HELP_PATH, "ignitionCallForHelp", True),
          ("ignitionCallForHelpOneRoute", "Line 1 Call For Help", HELP_PATH + "/:id", "ignitionCallForHelp", False),
          ("ignitionConnectionRoute", "Ignition Connection", BASE + "/connection", "ignitionConnection", True)]

# ---------- the shift flow ----------
RULES = """query { scheduleEvent(where: { schedule: { scheduleGroupId: { _eq: "PLANT1" } } }, first: 200) {
  edges { node { rrule duration schedule { name } } } }
  setting(where: { id: { _eq: "TimeZone" } }, first: 1) { edges { node { defaultValue } } } }"""
WINDOW_JS = """// The shift under way. A rule holds its start as the plant's clock time: DTSTART:20260101T060000Z is 6:00 AM at the plant.
const tz = (((($.setting || {}).edges || [])[0] || {}).node || {}).defaultValue || 'UTC';
const clock = new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric',
  day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric' });
function zoneOffset(t) {  // how far the plant's clock is ahead of UTC at time t, in milliseconds
  const p = {};
  clock.formatToParts(new Date(t)).forEach(x => { p[x.type] = +x.value; });
  return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - Math.floor(t / 1000) * 1000;
}
function startOn(day, time) {  // the moment the plant's clock shows this time on this date
  const wall = Date.parse(day + 'T' + time + 'Z');
  return wall - zoneOffset(wall - zoneOffset(wall));
}
function seconds(d) {  // ISO 8601 duration such as PT8H
  const m = /PT(?:([\\d.]+)H)?(?:([\\d.]+)M)?(?:([\\d.]+)S)?/.exec(d || '') || [];
  return (+(m[1] || 0)) * 3600 + (+(m[2] || 0)) * 60 + (+(m[3] || 0));
}
const now = Date.now();
let found = null;
for (const ev of $.scheduleEvent.edges.map(e => e.node)) {
  const rule = typeof ev.rrule === 'string' ? ev.rrule : JSON.stringify(ev.rrule);
  const m = /DTSTART[^:]*:\\d{8}T(\\d{2})(\\d{2})(\\d{2})/.exec(rule);
  if (!m) continue;
  for (const back of [0, 1]) {  // started today or yesterday (night shift)
    const t = now - back * 86400000;
    const day = new Date(t + zoneOffset(t)).toISOString().slice(0, 10);
    const start = startOn(day, m[1] + ':' + m[2] + ':' + m[3]);
    const end = start + seconds(ev.duration) * 1000;
    if (start <= now && now < end) found = { name: ev.schedule.name, start, end };
  }
}
return { found: found !== null, tz, now, name: found ? found.name : '', start: found ? found.start : now, end: found ? found.end : now };
"""
HISTORY = """query ($m: [String!], $from: DateTime!, $since: DateTime!) {
  workunit(where: { id: { _in: $m } }, first: 10) { edges { node { id idealDuration
    currentStateHistory { occurAt state { name stateCategoryId } } } } }
  workunitStateHistory(where: { workunitId: { _in: $m }, _or: [{ occurAt: { _gte: $since } }, { endAt: { _gt: $from } }] },
    orderBy: [{ field: occurAt, direction: asc }], first: 5000) {
    edges { node { workunitId occurAt endAt state { name stateCategoryId } } } }
  productionHistory(where: { workunitId: { _in: $m }, occurAt: { _gte: $from } }, first: 50) {
    edges { node { workunitId scrap _aggregate { quantity { sum } } } } }
}"""
SHIFT_JS = """// The same rules as the MES's own shift result (System 01), which is worked out only once a shift has ended.
const w = $state.context.shift;
const span = w.end - w.start;
const time = t => new Intl.DateTimeFormat('en-US', { timeZone: w.tz, hour: 'numeric', minute: '2-digit' }).format(new Date(t));
const seconds = d => {
  const m = /PT(?:([\\d.]+)H)?(?:([\\d.]+)M)?(?:([\\d.]+)S)?/.exec(d || '') || [];
  return (+(m[1] || 0)) * 3600 + (+(m[2] || 0)) * 60 + (+(m[3] || 0));
};
const rows = name => (($[name] || {}).edges || []).map(e => e.node);
const kind = c => c === 'Running' ? 'run' : c === 'Unplanned Downtime' ? 'stop' : c === 'Starved' || c === 'Blocked' ? 'wait'
  : c === 'Planned Downtime' || c === 'Idle' ? 'quiet' : 'none';
const machines = {}, stops = [];
for (const u of rows('workunit')) {
  // the history up to the state the machine is in now: nothing can start after that one
  const c = u.currentStateHistory;
  const at = c ? Date.parse(c.occurAt) : Infinity;
  const states = rows('workunitStateHistory').filter(s => s.workunitId === u.id)
    .map(s => ({ from: Date.parse(s.occurAt), to: s.endAt ? Date.parse(s.endAt) : null, state: s.state || {} }))
    .filter(s => s.from < at).sort((a, b) => a.from - b.from);
  if (c) states.push({ from: at, to: null, state: c.state || {} });
  const spent = {}, mine = {}, strip = [];
  let done = w.start;
  const mark = (k, a, b) => { if (b > a) strip.push({ kind: k, from: 100 * (a - w.start) / span, to: 100 * (b - w.start) / span }); };
  states.forEach((s, i) => {
    // a state ends at its own end or where the next one starts, whichever comes first
    const a = Math.max(s.from, w.start), b = Math.min(s.to || w.now, states[i + 1] ? states[i + 1].from : w.now, w.now);
    if (b <= a) return;
    const cat = s.state.stateCategoryId;
    spent[cat] = (spent[cat] || 0) + (b - a) / 1000;
    if (cat !== 'Running' && cat !== 'Planned Downtime') {
      const m = mine[s.state.name] || (mine[s.state.name] = { machine: u.id, reason: s.state.name, times: 0, minutes: 0 });
      m.times += 1; m.minutes += (b - a) / 60000;
    }
    mark('none', done, a); mark(kind(cat), a, b);
    done = b;
  });
  mark('none', done, w.now);
  stops.push(...Object.values(mine));
  const units = scrap => rows('productionHistory').filter(p => p.workunitId === u.id && !!p.scrap === scrap)
    .reduce((t, p) => t + (((p._aggregate || {}).quantity || {}).sum || 0), 0);
  const good = units(false), scrap = units(true), run = spent.Running || 0;
  const planned = (w.now - w.start) / 1000 - (spent['Planned Downtime'] || 0);
  const availability = planned > 0 ? Math.min(1, run / planned) : null;
  // the MES books units only while an order is loaded: with no units there is no performance, quality or OEE
  const performance = good + scrap > 0 && run > 0 ? Math.min(1, seconds(u.idealDuration) * (good + scrap) / run) : null;
  const quality = good + scrap > 0 ? good / (good + scrap) : null;
  machines[u.id.toLowerCase()] = { good, scrap, availability, performance, quality,
    oee: performance === null || availability === null ? null : availability * performance * quality,
    downMinutes: Math.max(0, planned - run) / 60, strip };
}
stops.sort((a, b) => b.minutes - a.minutes);
return { ok: true, found: true, name: w.name, asOf: time(w.now), axis: [time(w.start), time(w.start + span / 2), time(w.end)],
  machines, stops: stops.slice(0, 8) };
"""


def shift_nodes(N):
    return [
        N("src", "Asked By The Shift Screen", "request", "Called when the screen opens, and when the MES announces a change.", nextNodes=["try"]),
        N("try", "Try", "tryCatch", "If the MES can't answer, the screen says so.", tryNextNodes=["rules"], catchNextNodes=["none"]),
        N("rules", "Get Shift Schedules", "query", "Each schedule event holds a daily rule, in plant time, and a duration.", api="Application", query=RULES,
          variablesTransform="{}", nextNodes=["window"]),
        N("window", "Find The Shift Under Way", "javascriptTransform", "The plant's clock decides, also after the clocks change.", transform=WINDOW_JS, nextNodes=["keep"]),
        N("keep", "Keep The Shift", "setContext", "The next query replaces the payload.", transform='{ "shift": $ }', nextNodes=["any"]),
        N("any", "Is A Shift Under Way?", "ifElse", "Between shifts there is nothing to work out.", transform="found", onTrueNextNodes=["data"], onFalseNextNodes=["between"]),
        N("between", "No Shift Now", "transform", "The screen says that no shift is under way.", transform='{ "ok": true, "found": false }', nextNodes=["answer"]),
        N("data", "Get States And Units", "query", "A state that began before the shift is cut off at its start.", api="Application", query=HISTORY,
          variablesTransform=f'{{ "m": {UNITS}, "from": $fromMillis($state.context.shift.start), "since": $fromMillis($state.context.shift.start - 86400000) }}', nextNodes=["work"]),
        N("work", "Work Out The Shift So Far", "javascriptTransform", "Availability, performance, quality and the time in each state, up to now.", transform=SHIFT_JS, nextNodes=["answer"]),
        N("none", "No Answer", "transform", "The screen says that the MES didn't answer.", transform='{ "ok": false }', nextNodes=["answer"]),
        N("answer", "Respond", "response", "Gives the figures to the screen.", responseTransform="$", nextNodes=[])]


# ---------- screens ----------
MES = "$components.Screen.context.mes"
CONNECTION_Q = " ".join("""query ($m: [String!]) {
  workunit(where: { id: { _in: $m } }, first: 10) { edges { node { id currentStateHistory { state { name } } } } }
  edgeMachine(where: { id: { _in: $m } }, first: 10) { edges { node { id edgeState updatedAt } } } }""".split())


def build(screens, folder, k):
    T, calc = screens.T, L.calc

    def start(sid, title, purpose, mes=None, reload=None, ms=5000, topics=None):
        """mes: what fills the screen's mes value. reload: more to run when the MES announces a change."""
        fill = f'$components.Screen.fn.setContextValue("mes", {mes})' if mes else ""
        s = screens.Screen(sid, title, page_load=f"( {k.opened}; {fill} )" if mes else k.opened)
        steps = "; ".join(x for x in (fill, reload) if x)
        if steps:
            s.extra_live.append((sid, screens.subscription(topics or screens.WORKUNIT_TOPIC, screens.throttled(sid, f"( {steps} )", ms, settle=1000))))
        screens.header(s, title, purpose)
        return s

    def area(s, parent="ROOT", nid="valuesForm"):
        screens.box(s, parent, nid + "Area", "column", padding=0, gap="0px", flexGrow=False, flexShrink=False, height="auto")
        k.bare_form(s, nid + "Area", nid, "ValuesForm")
        screens.box(s, nid, "stack", "column", padding=0, gap="16px")
        return "stack"

    def name_cell(s, parent, nid, name, width="170px"):
        screens.box(s, parent, nid + "NameBox", padding=0, width=width, flexWrap=False)
        screens.rich(s, nid + "NameBox", nid + "Name", [(name, 16, ["BOLD"])], width="auto")

    def chip_cell(s, parent, nid, m, width="120px"):
        screens.box(s, parent, nid + "Slot", padding=0, width=width, flexWrap=False)
        k.chip(s, nid + "Slot", nid, m)

    # ---------- Alarms ----------
    s = start(ALARMS, "Line 1 Alarms", "What needs attention now, and why each machine last stopped.")
    k.alarms(s, area(s))
    screens.card(s, "stack", "machines", gap="16px")
    screens.section(s, "machines", "machinesTitle", "Machines")
    for m, name in L.MACHINES:
        q, row = f'"{m}"', m + "Row"
        screens.box(s, "machines", row, padding=0, gap="16px")
        name_cell(s, row, m, name)
        chip_cell(s, row, m + "State", q)
        k.show(s, row, m + "Since", "State changed", calc(q, (
            f'$at := {L.ROW % ("$m", "State")}.since;\n  $not($live) ? $none : $type($at) = "number" ? {L.AGE} : "Unknown"')), font="body1")
        # the last reason stays in the controller after a restart, so it is history while the machine runs
        k.show(s, row, m + "Last", "Reject bin" if m == "m4" else "Last stop reason",
               calc(q, '$live ? ($bin ? "Full" : "OK") : $none') if m == "m4" else
               calc(q, f'$v := {L.value("$m", "Fault/Text")}; $live ? ($type($v) = "string" and $v != "" ? $v : "None yet") : $none'), font="body1")
        s.design[m + "LastCell"]["props"]["style"] = {"minWidth": "220px", "flex": "3 1 220px"}
    k.values_table(s)
    s.save(folder)

    # ---------- Shift ----------
    ask = f'( $r := $executeFlow("{SHIFT_FLOW}", {{}}); $exists($r.ok) ? $r : $exists($r.data.ok) ? $r.data : {{ "ok": false }} )'
    s = start(SHIFT, "Line 1 Shift", "The shift under way, from the MES. It updates when a machine changes state or units are booked.", ask,
              "$components.ShiftResults.fn.search()", 30000, screens.WORKUNIT_TOPIC + screens.COUNT_TOPIC)
    area(s)
    wait = f'$not($exists({MES}.ok))'
    screens.card(s, "stack", "now", gap="4px")
    k.show(s, "now", "shiftName", None, f'{wait} ? "Loading" : $not({MES}.ok) ? "The MES didn\'t answer" : {MES}.found ? {MES}.name & " shift so far" : "No shift is under way"')
    k.show(s, "now", "shiftAsOf", None, f'{MES}.found ? {MES}.axis[0] & " to " & {MES}.axis[2] & ". Shown as of " & {MES}.asOf & "." : " "', font="body2")
    no_shift = T(f"$not({MES}.found = true)", "noShift")
    screens.box(s, "now", "key", padding=0, gap="20px", style={"marginTop": "8px"}, hidden=no_shift)
    for nid, text, fill in (("Run", "Running", "#C9C9C9"), ("Stop", "Stopped", "#FF9890"), ("Wait", "Starved or blocked", "#FFD04D"), ("Quiet", "Planned stop or idle", "#4A4A4A"), ("None", "No record", None)):
        screens.box(s, "key", "key" + nid, padding=0, gap="6px", width="auto", flexWrap=False)
        screens.box(s, "key" + nid, "swatch" + nid, padding=0, width="16px", height="16px", style=T(
            f'{{ "width": "16px", "height": "16px", "borderRadius": "4px", "border": "1px solid " & "#5A5A5A", "background": "{fill or "transparent"}" }}', "swatch" + nid))
        screens.rich(s, "key" + nid, "keyText" + nid, [(text, 13, [])], width="auto")
    figures = [("Oee", "OEE so far", "oee", "0%"), ("Availability", "Availability", "availability", "0%"),
               ("Performance", "Performance", "performance", "0%"), ("Quality", "Quality", "quality", "0.0%")]
    for m, name in L.MACHINES:
        mine = f"{MES}.machines.{m}"
        screens.card(s, "stack", m, gap="12px", hidden=no_shift)
        screens.box(s, m, m + "Row", padding=0, gap="16px")
        name_cell(s, m + "Row", m, name)
        chip_cell(s, m + "Row", m + "State", f'"{m}"')
        for f, label, path, picture in figures:
            k.show(s, m + "Row", m + f, label, f'$type({mine}.{path}) = "number" ? $formatNumber({mine}.{path}, "{picture}") : "No units yet"' if path != "availability"
                   else f'$type({mine}.{path}) = "number" ? $formatNumber({mine}.{path}, "{picture}") : "None yet"')
        k.show(s, m + "Row", m + "Down", "Not running", f'$type({mine}.downMinutes) = "number" ? $formatNumber($round({mine}.downMinutes), "#,##0") & " min" : "None yet"')
        k.show(s, m + "Row", m + "Units", "Booked to orders", f'$type({mine}.good) = "number" ? $formatNumber({mine}.good, "#,##0") & " good, " & $formatNumber({mine}.scrap, "#,##0") & " rejected" : "None yet"', font="body1")
        s.design[m + "UnitsCell"]["props"]["style"] = {"minWidth": "200px", "flex": "2 1 200px"}
        screens.box(s, m, m + "Strip", padding=0, height="22px", style=T(
            f'( $c := {{ "run": "#C9C9C9", "stop": "#FF9890", "wait": "#FFD04D", "quiet": "#4A4A4A", "none": "transparent" }};\n'
            f'  $s := [{mine}.strip.( $lookup($c, kind) & " " & $string($round(from, 2)) & "% " & $string($round(to, 2)) & "%" )];\n'
            '  { "height": "22px", "borderRadius": "4px", "border": "1px solid " & "#5A5A5A",\n'
            '    "backgroundImage": $count($s) > 0 ? "linear-gradient(to right, " & $join($s, ", ") & ", transparent " & $string($round('
            f'{mine}.strip[-1].to, 2)) & "% 100%)" : "none" }} )', m + "StripStyle"))
        screens.box(s, m, m + "Clock", padding=0, flexWrap=False, justifyContent="space-between", style={"marginTop": "-8px"})
        for i in range(3):
            k.show(s, m + "Clock", f"{m}Clock{i}", None, f'{MES}.found ? {MES}.axis[{i}] : " "', font="caption", grow=False)
    screens.card(s, "stack", "stops", gap="8px", hidden=no_shift)
    screens.section(s, "stops", "stopsTitle", "Where the time went")
    for i in range(8):
        one, row = f"{MES}.stops[{i}]", f"stop{i}"
        screens.box(s, "stops", row, padding=0, gap="16px", hidden=T(f"$not($exists({one}.machine))", row + "Hidden"))
        k.show(s, row, row + "Machine", None if i else "Machine", f'$lookup({json.dumps({m.upper(): n for m, n in L.MACHINES})}, {one}.machine)', font="body1")
        k.show(s, row, row + "Reason", None if i else "Reason", f"{one}.reason", font="body1")
        k.show(s, row, row + "Times", None if i else "Times", f"$string({one}.times)", font="body1")
        k.show(s, row, row + "Minutes", None if i else "Minutes", f'$formatNumber({one}.minutes, "#,##0.0")', font="body1")
    screens.box(s, "stops", "noStops", padding=0, hidden=T(f"$exists({MES}.stops[0].machine)", "noStopsHidden"))
    screens.rich(s, "noStops", "noStopsText", [("No stops this shift.", 14, [])])
    screens.card(s, "ROOT", "finished", gap="8px")
    screens.section(s, "finished", "finishedTitle", "Last finished shifts")
    screens.table(s, "finished", "results", "ShiftResults", "OeeShiftResult", height="320px",
                  parameters=f'{{ "filter": {{ "workunitId": {{ "_in": {UNITS} }} }}, "orderBy": [{{ "field": "windowStart", "direction": "desc" }}], "first": 12 }}')
    screens.col(s, "results", "rStart", "windowStart", "Started", "datetime", 170)
    screens.col(s, "results", "rShift", "schedule.name", "Shift", width=110)
    screens.col(s, "results", "rMachine", "workunit.name", "Machine", width=160, flex=True)
    for path, label in (("oee", "OEE"), ("availability", "Availability"), ("performance", "Performance"), ("quality", "Quality")):
        screens.col(s, "results", "r" + path, path, label, width=115, data=f'$type(data.{path}) = "number" ? $formatNumber(data.{path}, "0%") : "None"')
    screens.col(s, "results", "rGood", "goodCount", "Good units", "integer", 110)
    screens.col(s, "results", "rScrap", "scrapCount", "Rejects", "integer", 100)
    k.values_table(s)
    s.save(folder)

    # ---------- Work Orders ----------
    s = start(ORDERS, "Line 1 Work Orders", "What the line is making, what comes next, and the order each machine received through Ignition.",
              reload="$components.LoadedOrders.fn.search(); $components.ReleasedOrders.fn.search()", ms=5000, topics=screens.WORKUNIT_TOPIC + screens.COUNT_TOPIC)
    screens.card(s, "ROOT", "loaded", gap="8px")
    screens.section(s, "loaded", "loadedTitle", "Running now", "From the MES. An operator starts and ends orders on the control panel.")
    screens.table(s, "loaded", "loadedTable", "LoadedOrders", "ProductionSetupOutput", height="230px", parameters=(
        f'{{ "filter": {{ "workunitId": {{ "_in": {UNITS} }}, "workOrderProcessDistributionId": {{ "_isNull": false }} }}, "first": 20 }}'))
    WO = "workOrderProcessDistribution.workOrderProcess.workOrder."
    screens.col(s, "loadedTable", "lMachine", "workunit.name", "Machine", width=160, flex=True)
    screens.col(s, "loadedTable", "lOrder", WO + "number", "Work order", width=180)
    screens.col(s, "loadedTable", "lProduct", WO + "product.code", "Product", width=130)
    screens.col(s, "loadedTable", "lQuantity", "quantity", "Ordered", "integer", 110)
    screens.col(s, "loadedTable", "lProduced", "produced", "Good units", "integer", 110)
    screens.col(s, "loadedTable", "lScrapped", "scrapped", "Rejects", "integer", 100)
    area(s)
    screens.card(s, "stack", "received", gap="16px")
    screens.section(s, "received", "receivedTitle", "In the machines now", "Read back from Ignition. Fuuz sends an order to the filler and the capper when it is loaded.")
    for m, name in L.MACHINES[:2]:
        q, row = f'"{m}"', m + "Row"
        screens.box(s, "received", row, padding=0, gap="16px")
        name_cell(s, row, m, name)
        chip_cell(s, row, m + "State", q)
        k.show(s, row, m + "Order", "Order", L.words(q, "Order/Number"), font="body1")
        k.show(s, row, m + "Product", "Product", L.words(q, "Order/Product"), font="body1")
    screens.card(s, "ROOT", "released", gap="8px")
    screens.section(s, "released", "releasedTitle", "Released, not started")
    screens.table(s, "released", "releasedTable", "ReleasedOrders", "WorkOrderProcessDistribution", height="260px", parameters=(
        f'{{ "filter": {{ "workunitId": {{ "_in": {UNITS} }}, "distributionStatusId": {{ "_eq": "Released" }} }}, '
        '"orderBy": [{ "field": "dispatchSequence", "direction": "asc" }], "first": 50 }'))
    screens.col(s, "releasedTable", "eMachine", "workunit.name", "Machine", width=160, flex=True)
    screens.col(s, "releasedTable", "eOrder", "workOrderProcess.workOrder.number", "Work order", width=180)
    screens.col(s, "releasedTable", "eProduct", "workOrderProcess.workOrder.product.code", "Product", width=130)
    screens.col(s, "releasedTable", "eQuantity", "quantity", "Ordered", "integer", 110)
    screens.col(s, "releasedTable", "eProduced", "producedQuantity", "Already made", "integer", 120)
    k.values_table(s)
    s.save(folder)

    # ---------- Call For Help ----------
    s = start(HELP, "Line 1 Call For Help", "Call from a machine, then follow the call. Its stack light in Ignition follows too.")
    PICK = L.PICK
    k.picker(s)
    refresh = "(\n  $components.LineCalls.fn.loadData();\n  $components.OpenCalls.fn.search()\n)"
    is_open = '"status": { "_in": ["OPEN", "ACKNOWLEDGED"] }'
    wanted = f'{{ "filter": {{ "workunitId": {{ "_in": {UNITS} }}, {is_open} }}, "orderBy": [{{ "field": "raisedAt", "direction": "asc" }}], "first": 50 }}'
    screens.form(s, "ROOT", "lineCalls", "LineCalls", "AndonCall", live=True, fields=["id", "status", "andonReasonId", "workunitId"], parameters=wanted, primary=True)
    s.design["lineCalls"]["props"]["query"].update(dataPath="edges", dataTransform={"transform": '{ "loaded": true, "open": [edges.node] }', "remote": True})
    s.design["lineCallsBox"]["props"].update(height="0px", style={"height": "0px", "overflow": "hidden", "marginTop": "-16px"})   # it only holds data
    screens.card(s, "ROOT", "reasonCard", gap="12px")
    screens.section(s, "reasonCard", "reasonTitle", "What do you need?")
    CALL = f"$components.LineCalls.data.open[andonReasonId = $card.data.id and workunitId = $uppercase({PICK})][0]"
    s.add("reasonCard", "reasons", "Cards", "HelpReasons", query={
        "api": "Application", "model": "AndonReason", "query": None, "dataPath": "edges", "autoLoad": True,
        "dataTransform": {"transform": "[edges.node]^(customData.priority)", "remote": True}, "dataSubscription": {"enabled": False},
        "fields": ["id", "name", "customData"], "parameters": '{ "filter": { "active": { "_eq": true } }, "first": 20 }'},
        padding=0, margin=0, flexDirection="row", flexWrap=True, alignItems="stretch", justifyContent="flex-start", height="auto", hidden=False,
        width=screens.CARD_W4, flexGrow=False, shadow=False, borderRadius=0, gap="16px")
    s.add("reasons", "reason", "ActionButton", "HelpReason", margin=0, buttonColor="secondary", customTextSize=16,
          icon={"icon": None, "color": None, "variant": None, "size": None}, width="100%", height="72px", hidden=False, useIconButton=False,
          disableHover=False, disableRipple=False, title="Call for help",
          disabled=T(f"$exists({CALL}) or $not($components.LineCalls.data.loaded = true)", "reasonDisabled"),
          text=T(f'( $c := {CALL}; $card.data.name & ($c.status = "ACKNOWLEDGED" ? ": help is on the way" : $exists($c) ? ": called" : "") )', "reasonText"),
          action=[{"type": "flow", "flowId": ACTIONS, "transforms": {"pre": (
              f'{{ "ACTION": "raise", "workunitId": $uppercase({PICK}), "andonReasonId": $card.data.id, "comment": "Raised from the Line 1 screens", "userId": $metadata.user.id }}')}},
                  {"type": "transformation", "transformation": refresh}])
    area(s)
    screens.card(s, "stack", "lights", gap="12px")
    screens.section(s, "lights", "lightsTitle", "Stack lights in Ignition now", "The filler and the capper have a stack light that Fuuz sets.")
    screens.box(s, "lights", "lightRow", padding=0, gap="16px")
    for m, name in L.MACHINES[:2]:
        k.show(s, "lightRow", m + "Light", name, L.light(f'"{m}"'))
    screens.card(s, "ROOT", "callsCard", gap="12px")
    screens.section(s, "callsCard", "callsTitle", "Open calls on this line")
    screens.box(s, "callsCard", "noCalls", padding=0, hidden=T("$not($components.LineCalls.data.loaded = true) or $count($components.LineCalls.data.open) > 0", "noCallsHidden"))
    screens.rich(s, "noCalls", "noCallsText", [("No open calls.", 14, [])])
    s.add("callsCard", "calls", "Cards", "OpenCalls", query={
        "api": "Application", "model": "AndonCall", "query": None, "dataPath": "edges", "autoLoad": True, "readPreference": "primaryPreferred",
        "dataTransform": {"transform": None, "remote": True}, "dataSubscription": screens.live_sub("AndonCall", "OpenCalls"),
        "fields": ["id", "number", "status", "raisedAt", "workunit.name", "andonReason.name"], "parameters": wanted},
        padding=0, margin=0, flexDirection="row", flexWrap=True, alignItems="stretch", justifyContent="flex-start", width=screens.CARD_W3,
        height="auto", hidden=False, flexGrow=False, shadow=False, borderRadius=0, gap="16px")
    screens.card(s, "calls", "call", padding=16, gap="8px", width="100%", style=T(
        '{ "borderLeft": "6px solid " & ($card.data.status = "ACKNOWLEDGED" ? "#FFD04D" : "#FF9890") }', "callStyle"))
    ago = '( $at := $toMillis($card.data.raisedAt); $type($at) = "number" ? ' + L.AGE + ' : "just now" )'
    screens.drawn_text(s, "call", "callText", screens.HTML_LINE('$card.data.andonReason.name & " at " & $card.data.workunit.name', 18, 500) + " & " + screens.HTML_LINE(
        f'"Call " & $string($card.data.number) & ", raised " & {ago}', 14, top=4) + " & " + screens.HTML_LINE(
        '$card.data.status = "ACKNOWLEDGED" ? "Help is on the way" : "Waiting for someone"', 14, top=2), 74, clock=60000)
    screens.box(s, "call", "callActs", padding=0, justifyContent="flex-end")
    screens.button(s, "callActs", "ackButton", "AckButton", "Acknowledge", screens.call_flow(
        ACTIONS, '{ "ACTION": "acknowledge", "andonCallId": $card.data.id, "userId": $metadata.user.id }', refresh),
        disabled='$card.data.status != "OPEN"', color="secondary", height="44px")
    screens.button(s, "callActs", "resolveButton", "ResolveButton", "Resolve", [{"type": "form", "title": "What was done?", "fields": [
        {"label": "What was done", "dataPath": "resolutionNote", "field": "resolutionNote", "element": "TextInput", "type": "text",
         "uniqueValidationEnabled": False, "validation": {"required": True}, "description": ""}], "submitIcon": "check"}] + screens.call_flow(
        ACTIONS, '{ "ACTION": "resolve", "andonCallId": $card.data.id, "resolutionNote": data.resolutionNote, "userId": $metadata.user.id }', refresh),
        color="secondary", height="44px")
    k.values_table(s)
    s.save(folder)

    # ---------- Ignition Connection ----------
    ask = (f'( $r := $query({{ "statement": {json.dumps(CONNECTION_Q)}, "variables": {{ "m": {UNITS} }} }}); $r := $exists($r.data) ? $r.data : $r;\n'
           '  { "units": [$r.workunit.edges.node], "edges": [$r.edgeMachine.edges.node] } )')
    s = start(CONNECTION, "Ignition Connection", "Whether tag values are arriving, and what each side knows.", ask, ms=5000, topics=screens.WORKUNIT_TOPIC + screens.COUNT_TOPIC)
    area(s)
    rows = '$components.LineValues.data[id != "loaded"]'
    total = sum(len(L.TAGS[m]) for m, _ in L.MACHINES)
    link = (f'(\n  $rows := [{rows}]; $newest := $max($rows.ms); $quiet := $type($newest) = "number" ? $millis() - $newest : null;\n'
            '  $loaded := $exists($components.LineValues.data[id = "loaded"]) or $millis() - $components.Screen.context.openedAt > 20000;\n'
            f'  $on := $type($quiet) = "number" and $quiet < {L.STALE};\n  %s\n)')
    screens.card(s, "stack", "link", gap="12px")
    screens.box(s, "link", "linkRow", padding=0, gap="16px")
    screens.box(s, "linkRow", "linkChip", padding=0, width="auto", flexWrap=False, style=k.ticking(link % (
        '$bad := $loaded and $not($on);\n  { "padding": "4px 12px", "borderRadius": "999px", "border": "1px solid " & ($bad ? "#FF9890" : "#5A5A5A"), "background": $bad ? "#3D1513" : "transparent" }'), "linkChipStyle"))
    screens.display(s, "linkChip", "linkState", "ValuesForm", " ", link % '$on ? "Connected" : $loaded ? "No data" : "Loading"', path="linkState", font="body2", width="auto", clock=k.tick)
    s.design["linkState"]["props"].update(padding=0, labelPosition={"id": "null", "label": "None"})
    k.show(s, "linkRow", "linkLast", "Last value from Ignition", link % (
        '$type($quiet) != "number" ? ($loaded ? "None yet" : "Loading") : $quiet < 60000 ? $string($floor($quiet / 1000)) & " s ago" : $string($floor($quiet / 60000)) & " min ago"'))
    k.show(s, "linkRow", "linkTags", "Tags with a good value", link % f'$not($on) ? ($loaded ? "No data" : "Loading") : $string($count($rows[good = true and id in [{L.PATHS}]])) & " of {total}"')
    screens.card(s, "stack", "sides", gap="16px")
    screens.section(s, "sides", "sidesTitle", "What each side knows", "The MES runs a few seconds behind the machine.")
    for m, name in L.MACHINES:
        q, row = f'"{m}"', m + "Row"
        unit, edge = f'{MES}.units[id = "{m.upper()}"]', f'{MES}.edges[id = "{m.upper()}"]'
        none = f'($exists({MES}.units) ? "No record" : "Loading")'
        count = lambda c: f'$type({edge}.edgeState.counts.{c}) = "number" ? $formatNumber({edge}.edgeState.counts.{c}, "#,##0") : {none}'
        screens.box(s, "sides", row, padding=0, gap="16px")
        name_cell(s, row, m, name)
        k.show(s, row, m + "Here", "State in Ignition", calc(q, "$word"), font="body1")
        k.show(s, row, m + "There", "State in the MES", f'$exists({unit}.currentStateHistory.state.name) ? {unit}.currentStateHistory.state.name : {none}', font="body1")
        k.show(s, row, m + "GoodHere", "Good in Ignition", L.number(q, "Report/Good"), font="body1")
        k.show(s, row, m + "GoodThere", "Good in the MES", count("GOOD_COUNT"), font="body1")
        k.show(s, row, m + "RejectHere", "Rejects in Ignition", L.number(q, "Report/Reject"), font="body1")
        k.show(s, row, m + "RejectThere", "Rejects in the MES", count("REJECT_COUNT"), font="body1")
        k.show(s, row, m + "Heard", "MES updated", f'( $at := $toMillis({edge}.updatedAt); $type($at) = "number" ? {L.AGE} : {none} )', font="body1")
    k.values_table(s)
    s.save(folder)
