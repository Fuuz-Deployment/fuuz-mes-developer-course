"""History and reporting screens on MES Core's data, built for high volume (tools/screens.py helpers).

  python tools/report_screens.py .     writes solution/reports/screens/*.json

Every screen asks the server for one time window at a time (a date range that defaults to a short span), and its
totals and Paretos come from grouped aggregates (_aggregate) computed by the server, so a screen never pulls every
record to count them. Tables ask only for the fields they show.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
_argv, sys.argv = sys.argv, [sys.argv[0], OUT]
_stdout, sys.stdout = sys.stdout, open(os.devnull, "w")
import screens as S  # noqa: E402  (builds the course screens too; their files are unchanged)
sys.stdout, sys.argv = _stdout, _argv
from screens import (T, Screen, box, card, header, rich, section, form, field, select, display, table, col,  # noqa
                     button, grid, kpi, svg, tabs, nav, action_col, MUTED, INK, SUB, GRID, OK_GREEN, AMBER_HEX,
                     RED_HEX, MAINT_HEX, NEUTRAL_HEX, ACCENT_HEX, STATE_TONE)

FOLDER = "solution/reports/screens"


def _save_fresh(self, folder, _save=Screen.save):
    """A column filled by its table's data transform reads the value with $lookup(data, "x") so "x" stays out of
    the query. Listing data.x as the transform's payload makes the cell redraw when a search changes it; without
    it a cell kept its first value (verified: a code turned off still read "On")."""
    for node in self.design.values():
        if node.get("type", {}).get("resolvedName") != "TableColumn":
            continue
        for k in ("data", "style"):
            t = node["props"].get(k)
            if isinstance(t, dict) and "__transform" in t:
                keys = re.findall(r'\$lookup\(data, "([A-Za-z0-9_]+)"\)', t["__transform"])
                if keys:
                    t["__dynamicFields"]["payload"] = sorted(set((t["__dynamicFields"]["payload"] or []) + ["data." + x for x in keys]))
    return _save(self, folder)


Screen.save = _save_fresh
MOD = "/mesCourseReports"


def gq(statement, variables):
    """JSONata: run one GraphQL statement as the signed-in user and return its data."""
    return ("( $g := $query({ \"statement\": " + json.dumps(" ".join(statement.split())) + ", \"variables\": "
            + variables + " }); $exists($g.data) ? $g.data : $g )")


def date_range(s, parent, nid, form_name, path, label, preset, width="300px"):
    """Fuuz's date range input with a relative default (preset = (label, unit, offset, range)). With the filter
    form's table it filters <path> between the two ends; screens read the ends for their own queries."""
    lab, unit, offset, rng = preset
    s.add(parent, nid, "DateRangeInput", padding=8, width=width, height="auto", validation={"required": False},
          uniqueValidationEnabled=False, visible=True, type="datetimeRange", label=label, formElement=form_name,
          additionalFilter={}, dataPath=path, field=path, description="", element="DateRangeInput",
          target={"dataPath": path},
          defaultValue={"data": {"unit": unit, "offset": offset, "range": rng, "base": "startOf"}, "label": lab})


def checkbox(s, parent, nid, form_name, path, label, predicate=None, width="auto"):
    s.add(parent, nid, "Checkbox", padding=8, width=width, height="auto", validation={"required": False},
          uniqueValidationEnabled=False, visible=True, type="checkbox", label=label, formElement=form_name,
          additionalFilter={}, dataPath=path, field=path, description="", element="Checkbox",
          target={"dataPath": f"{path}.{predicate}" if predicate else None}, **({"predicate": predicate} if predicate else {}))


# ------------------------------------------------------------------ shared JSONata

def RANGE(value):
    """JSONata statements that set $from and $to (ISO strings) from a date range input's value, the way Fuuz
    reads it: { data: { unit, offset, range, base } }, base "startOf" (Today, This week, ...) or "now" (a custom
    span such as Previous 7 days). An empty input means the last 24 hours."""
    return ("$rg := " + value + ".data;\n"
            "  $tz := $metadata.settings.TimeZone;\n"
            "  $u := $exists($rg.unit) ? $rg.unit : \"hour\";\n"
            "  $m := $rg.base = \"startOf\" ? $moment().tz($tz).startOf($u) : $moment().tz($tz);\n"
            "  $m := $m.add($exists($rg.offset) ? $rg.offset : -24, $u);\n"
            "  $from := $m.toISOString();\n"
            "  $to := $m.add($exists($rg.range) ? $rg.range : 24, $u).toISOString();\n"
            "  $end := $toMillis($to) > $millis() ? $now() : $to;\n")


def WU_WHERE(f):
    """JSONata: the where clause on a record's workunit for the filter form's Line and Equipment picks."""
    return ("$merge([\n"
            "    $exists(" + f + ".workunit.id) ? { \"workunitId\": { \"_eq\": " + f + ".workunit.id } } : {},\n"
            "    $exists(" + f + ".line.id) ? { \"workunit\": { \"workcenterId\": { \"_eq\": " + f + ".line.id } } } : {}\n  ])")


# MES Core writes a state change as one WorkunitStateHistory record when the state starts and leaves endAt and
# duration empty, so a state lasts until the next change on the same equipment. SEGMENTS turns the changes in a
# window, plus each equipment's state when the window opened (prior), into timed segments, clipped to the window:
# [{ wu, code, state, t, end, ms }].
SEGMENTS = (
    "function($rows, $prior, $from, $end) {(\n"
    "    $f := $toMillis($from); $e := $toMillis($end);\n"
    "    $ids := $distinct($append([], $append($rows.workunitId, $prior.workunitId)));\n"
    "    $reduce($ids, function($acc, $w) {(\n"
    "      $p := $prior[workunitId = $w][0];\n"
    "      $r := $filter($rows, function($x) { $x.workunitId = $w });\n"
    "      $ev := $append(\n"
    "        $exists($p) ? [{ \"wu\": $w, \"state\": $p._aggregate.stateId.last[0], \"t\": $f }] : [],\n"
    "        [$r.{ \"wu\": $w, \"code\": workunit.code, \"state\": stateId, \"t\": $toMillis(occurAt), \"id\": id }]);\n"
    "      $append($acc, [$map($ev, function($v, $i) {(\n"
    "        $n := $i < $count($ev) - 1 ? $ev[$i + 1].t : $e;\n"
    "        $merge([$v, { \"end\": $n, \"ms\": $n - $v.t, \"open\": $i = $count($ev) - 1 and $e > $millis() - 60000 }]) )})])\n"
    "    )}, [])\n  )}")

# Category of a state id (ids match MES Core's case-insensitively: "RUNNING" is state Running).
CAT = ("function($states, $id) { $states[$lowercase(id) = $lowercase($id)][0] }")
DOWN = "[\"Unplanned Downtime\", \"Planned Downtime\", \"Starved\", \"Blocked\"]"
STATES_Q = "states: state(first: 1000) { edges { node { id name color stateCategoryId } } }"
HOURS = "function($ms) { $ms >= 3600000 ? $formatNumber($ms / 3600000, \"#,##0.0\") & \" h\" : $formatNumber($ms / 60000, \"#,##0\") & \" min\" }"
DUR_MS = ("function($d) {( $m := $match($string($d), /P(?:(\\d+)D)?T?(?:(\\d+)H)?(?:(\\d+)M)?(?:([\\d.]+)S)?/)[0];\n"
          "    $exists($m) ? (($number($m.groups[0]) ? $number($m.groups[0]) : 0) * 86400000 + ($number($m.groups[1]) ? $number($m.groups[1]) : 0) * 3600000 +\n"
          "      ($number($m.groups[2]) ? $number($m.groups[2]) : 0) * 60000 + ($number($m.groups[3]) ? $number($m.groups[3]) : 0) * 1000) : 0 )}")


def filter_bar(s, parent, form_name, model, when_path, preset, extra=None, search=None, equipment=True):
    """The filter card every report shares: a date range, line and equipment, then Search. The form is the
    table's filter form, so the table queries the same window; search runs the screen's own totals too."""
    card(s, parent, "filterCard", padding=12)
    form(s, "filterCard", "f", form_name, model, auto=False)
    box(s, "f", "fRow", padding=0, flexWrap=True, alignItems="flex-end", gap="0px 8px")
    date_range(s, "fRow", "fWhen", form_name, when_path, "When", preset, width="260px")
    select(s, "fRow", "fLine", form_name, "line", "Line", "Workcenter", "name", "200px")
    if equipment:
        select(s, "fRow", "fEquip", form_name, "workunit", "Equipment", "Workunit", "code", "180px", predicate="_eq")
    for x in extra or []:
        x("fRow")
    button(s, "fRow", "search", "SearchButton", "Search", search)
    return "f"


def table_note(s, parent, nid, form_name, expr, path):
    """A muted line under a table (a display must sit in a form of its own)."""
    form(s, parent, nid + "Form", form_name, "Workunit", auto=False)
    display(s, nid + "Form", nid, form_name, "", expr, path=path, font="body2")
    s.design[nid]["props"].update(padding=0, labelFontSize="caption")


def keep_shape(s, nid, ratio):
    """A chart box that keeps its drawing's shape at any width (so a phone shows no empty band around it)."""
    s.design[nid]["props"]["height"] = "auto"
    st = s.design[nid]["props"]["style"]
    st["__transform"] = st["__transform"].replace('"backgroundSize": "100% 100%" }', '"backgroundSize": "100% 100%", "width": "100%", "aspectRatio": "' + ratio + '" }')


# The filter form fills in its default range just after the page loads: wait for it, then search.
LOAD = "( $wait(600); $components.SearchButton.fn.execute() )"


# ------------------------------------------------------------------ Production History
# Replaces MES Core's Production History (its route opens this screen): Core's asks for every record in the range
# with each record's inputs, step histories and data attached, which gets slow fast. This one asks for the page of
# fields it shows, newest first, and counts the whole window on the server.
PH_WHERE = ("$merge([{ \"occurAt\": { \"_gte\": $from, \"_lte\": $to } }, " + WU_WHERE("$f") + ",\n"
            "    $exists($f.product.id) ? { \"productId\": { \"_eq\": $f.product.id } } : {},\n"
            "    $f.scrap = true ? { \"scrap\": { \"_eq\": true } } : {}])")
PH_TOTALS = (
    "(\n  $f := $components.PhFilter.data;\n  " + RANGE("$f.occurAt") +
    "  $w := " + PH_WHERE + ";\n"
    "  $d := " + gq("query ($w: ProductionHistoryWhereInput) { productionHistory(where: $w, orderBy: [{ field: scrap, direction: asc }]) "
                    "{ edges { node { scrap _aggregate { id { count } quantity { sum } } } } } }", "{ \"w\": $w }") + ";\n"
    "  $g := $d.productionHistory.edges.node;\n"
    "  $good := $sum($g[scrap != true]._aggregate.quantity.sum);\n"
    "  $bad := $sum($g[scrap = true]._aggregate.quantity.sum);\n"
    "  $components.Screen.fn.setContextValue(\"ph\", { \"records\": $sum($g._aggregate.id.count), \"good\": $good,\n"
    "    \"scrap\": $bad, \"yield\": $good + $bad > 0 ? $good / ($good + $bad) : null });\n"
    "  $components.PhTable.fn.search()\n)")
# The table's query: the same window and picks as the totals, newest first, one page.
PH_PARAMS = ("(\n  $f := $components.PhFilter.data;\n  " + RANGE("$f.occurAt") +
             "  { \"filter\": " + PH_WHERE + ", \"first\": 500, \"orderBy\": [{ \"field\": \"occurAt\", \"direction\": \"desc\" }] }\n)")
PH = "$components.Screen.context.ph"
s = Screen("ProductionHistoryReport", "MES Course Production History", page_load=LOAD)
header(s, "Production History", "Every good and scrap count MES Core recorded, newest first. Pick a time range, then narrow it by line, equipment or product.")
filter_bar(s, "ROOT", "PhFilter", "ProductionHistory", "occurAt", ("Today", "day", 0, 1), extra=[
    lambda r: select(s, r, "fProduct", "PhFilter", "product", "Product", "Product", "name", "220px", predicate="_eq"),
    lambda r: checkbox(s, r, "fScrap", "PhFilter", "scrap", "Scrap only", predicate="_eq")],
    search=[{"type": "transformation", "transformation": PH_TOTALS}])
form(s, "ROOT", "kpis", "PhKpis", "ProductionHistory", auto=False)
grid(s, "kpis", "kpiRow", 4, padding=0, min_cell="150px")
NUM = "function($v) { $exists($v) ? $formatNumber($v, \"#,##0\") : \"-\" }"
kpi(s, "kpiRow", "kRec", "PhKpis", "RECORDS", f"( $n := {NUM}; $n({PH}.records) )", "recText")
kpi(s, "kpiRow", "kGood", "PhKpis", "GOOD UNITS", f"( $n := {NUM}; $n({PH}.good) )", "goodText", OK_GREEN)
kpi(s, "kpiRow", "kScrap", "PhKpis", "SCRAP UNITS", f"( $n := {NUM}; $n({PH}.scrap) )", "scrapText", RED_HEX)
kpi(s, "kpiRow", "kYield", "PhKpis", "YIELD", f"$type({PH}.yield) = \"number\" ? $formatNumber({PH}.yield * 100, \"0.0\") & \"%\" : \"-\"", "yieldText")
card(s, "ROOT", "listCard", flexGrow=True, style={"minHeight": "460px"})
table(s, "listCard", "table", "PhTable", "ProductionHistory", parameters=PH_PARAMS)
s.design["table"]["props"]["query"]["autoLoad"] = False  # Search loads it, with the totals
col(s, "table", "cWhen", "occurAt", "When", "datetime", width=180)
col(s, "table", "cEquip", "workunit.code", "Equipment", width=110)
col(s, "table", "cLine", "workunit.workcenter.name", "Line", width=110)
col(s, "table", "cOrder", "workOrderProcessDistribution.workOrderProcess.workOrder.number", "Order", width=130)
col(s, "table", "cProd", "product.name", "Product", width=200, flex=2)
col(s, "table", "cQty", "quantity", "Quantity", "integer", width=100)
col(s, "table", "cResult", "resultText", "Result", width=100, data="data.scrap = true ? \"Scrap\" : \"Good\"",
    style="{ \"fontWeight\": 700, \"color\": data.scrap = true ? \"" + RED_HEX + "\" : \"" + OK_GREEN + "\" }",
    fields=["scrap"])
col(s, "table", "cReason", "scrapReason.code", "Scrap reason", width=130)
col(s, "table", "cRun", "productionRun.number", "Run", width=110)
col(s, "table", "cWho", "employeeFullName", "Operator", width=160, flex=1)
table_note(s, "listCard", "phNote", "PhNote", f"{PH}.records > 500 ? \"Showing the newest 500 of \" & $formatNumber({PH}.records, \"#,##0\") & \" records. The totals above count them all; narrow the range to see older ones.\" : \"\"", "noteText")
s.save(FOLDER)

#END_PH

def WHO(rel):
    """JSONata over a table row: a user's full name."""
    return f"$trim($join([data.{rel}.firstName, data.{rel}.lastName], \" \"))"


def state_table(s, parent, nid, ename, form_name, ctx, extra="{}", height="540px"):
    """State changes in the filter window, newest first, with how long each lasted. A state lasts until the next
    change on the same equipment: rows come newest first, so a row's end is the nearest row above it with the same
    equipment (the newest one on each is still going)."""
    params = ("(\n  $f := $components." + form_name + ".data;\n  " + RANGE("$f.occurAt") +
              "  { \"filter\": $merge([" + WU_WHERE("$f") + ", { \"occurAt\": { \"_gte\": $from, \"_lte\": $to } }, " + extra + "]),\n"
              "    \"first\": 1000, \"orderBy\": [{ \"field\": \"occurAt\", \"direction\": \"desc\" }] }\n)")
    table(s, parent, nid, ename, "WorkunitStateHistory", parameters=params, height=height)
    q = s.design[nid]["props"]["query"]
    q["autoLoad"] = False
    # Each row lasts until the next state change on its equipment, which a filtered page may not hold (the Downtime
    # table shows stops only). One query gets every change on those equipment since the oldest row, and a map of each
    # change's next change times them all.
    q["dataTransform"] = {"remote": False, "transform": (
        "(\n  $n := edges.node;\n  $wus := $distinct($n.workunitId);\n"
        "  $old := $min($n.$toMillis(occurAt));\n"
        "  $g := $count($n) = 0 ? {} : " + gq("query ($w: WorkunitStateHistoryWhereInput) { workunitStateHistory(where: $w, "
                                             "orderBy: [{ field: occurAt, direction: asc }], first: 50000) { edges { node { id workunitId occurAt } } } }",
                                             "{ \"w\": { \"workunitId\": { \"_in\": $append([], $wus) }, \"occurAt\": { \"_gte\": $fromMillis($old) } } }") + ";\n"
        "  $all := $g.workunitStateHistory.edges.node;\n"
        "  $next := $merge($map($wus, function($w) {(\n"
        "    $r := $append([], $all[workunitId = $w]);\n"
        "    $merge($map($r, function($x, $i) { { $x.id: $i < $count($r) - 1 ? $toMillis($r[$i + 1].occurAt) : null } }))\n"
        "  )}));\n"
        "  $ms := function($d) { $d >= 3600000 ? $formatNumber($d / 3600000, \"0.0\") & \" h\" : "
        "$d >= 60000 ? $formatNumber($d / 60000, \"0\") & \" min\" : $formatNumber($d / 1000, \"0\") & \" s\" };\n"
        "  [$map($n, function($r) {( $e := $lookup($next, $r.id);\n"
        "    $merge([$r, { \"lasted\": $type($e) = \"number\" ? $ms($e - $toMillis($r.occurAt)) : $ms($millis() - $toMillis($r.occurAt)) & \" so far\" }]) )})]\n)")}
    p = nid
    col(s, p, p + "When", "occurAt", "When", "datetime", width=180)
    col(s, p, p + "Equip", "workunit.code", "Equipment", width=110, fields=["workunitId", "workunit.code"])
    col(s, p, p + "State", "state.name", "State", width=170, flex=1, fields=["state.name", "state.color"],
        style="{ \"fontWeight\": 700, \"color\": (" + STATE_TONE + ")(data.state.name) }")
    col(s, p, p + "Cat", "state.stateCategory.name", "Category", width=170)
    col(s, p, p + "Lasted", "lasted", "Lasted", width=120, data="$lookup(data, \"lasted\")", fields=["occurAt"])
    col(s, p, p + "Mode", "mode.name", "Mode", width=130)
    col(s, p, p + "Run", "productionRun.number", "Run", width=110)
    col(s, p, p + "Note", "message", "Note", width=180, flex=1)
    col(s, p, p + "Who", "whoText", "Recorded by", width=160, data=WHO("createdByUser"),
        fields=["createdByUser.firstName", "createdByUser.lastName"])


# ------------------------------------------------------------------ Work Unit History
# Every state change on the equipment (MES Core WorkunitStateHistory) with how long each state lasted, a timeline
# of the window, and the audit trail of edits to the equipment records themselves (WorkunitDataChange).
WH_LOAD = (
    "(\n  $f := $components.WhFilter.data;\n  " + RANGE("$f.occurAt") +
    "  $w := " + WU_WHERE("$f") + ";\n"
    "  $d := " + gq("query ($w: WorkunitStateHistoryWhereInput, $p: WorkunitStateHistoryWhereInput) { "
                    "rows: workunitStateHistory(where: $w, orderBy: [{ field: occurAt, direction: asc }], first: 20000) "
                    "{ total edges { node { id workunitId stateId occurAt workunit { code } } } } "
                    "prior: workunitStateHistory(where: $p, orderBy: [{ field: occurAt, direction: asc }]) "
                    "{ edges { node { workunitId _aggregate { stateId { last } } } } } "
                    "wus: workunit(first: 500) { edges { node { id code } } } " + STATES_Q + " }",
                    "{ \"w\": $merge([$w, { \"occurAt\": { \"_gte\": $from, \"_lte\": $to } }]), "
                    "\"p\": $merge([$w, { \"occurAt\": { \"_lt\": $from } }]) }") + ";\n"
    "  $segs := " + SEGMENTS + ";\n  $cat := " + CAT + ";\n"
    "  $states := $d.states.edges.node;\n"
    "  $codes := $d.wus.edges.node;\n"
    "  $sg := $map($segs($d.rows.edges.node, $d.prior.edges.node, $from, $end), function($g) { $merge([$g,\n"
    "    { \"code\": $codes[id = $g.wu].code, \"cat\": $cat($states, $g.state).stateCategoryId,\n"
    "      \"name\": $cat($states, $g.state).name }]) });\n"
    "  $run := $sum($sg[cat = \"Running\"].ms);\n  $all := $sum($sg.ms);\n"
    "  $dn := $sg[cat in " + DOWN + "];\n"
    "  $components.Screen.fn.setContextValue(\"wh\", { \"from\": $toMillis($from), \"end\": $toMillis($end),\n"
    "    \"segs\": $sg, \"lasted\": $merge($sg[$exists(id)].{ id: { \"ms\": ms, \"open\": open } }), \"changes\": $d.rows.total, \"running\": $all > 0 ? $run / $all : null,\n"
    "    \"down\": $sum($dn.ms), \"stops\": $count($dn[cat = \"Unplanned Downtime\"]) });\n"
    "  $components.WhTable.fn.search()\n)")
WH = "$components.Screen.context.wh"
s = Screen("WorkUnitHistory", "MES Course Work Unit History", page_load=LOAD)
header(s, "Work Unit History", "Every state change on the equipment, how long each state lasted, and who changed the equipment's settings.")
filter_bar(s, "ROOT", "WhFilter", "WorkunitStateHistory", "occurAt", ("Today", "day", 0, 1),
           search=[{"type": "transformation", "transformation": WH_LOAD}])
form(s, "ROOT", "kpis", "WhKpis", "Workunit", auto=False)
grid(s, "kpis", "kpiRow", 4, padding=0, min_cell="150px")
kpi(s, "kpiRow", "kChanges", "WhKpis", "STATE CHANGES", f"$type({WH}.changes) = \"number\" ? $formatNumber({WH}.changes, \"#,##0\") : \"-\"", "chText")
kpi(s, "kpiRow", "kRun", "WhKpis", "RUNNING", f"$type({WH}.running) = \"number\" ? $formatNumber({WH}.running * 100, \"0\") & \"% of the time\" : \"-\"", "runText", OK_GREEN)
kpi(s, "kpiRow", "kDown", "WhKpis", "DOWN", f"( $h := {HOURS}; $type({WH}.down) = \"number\" ? $h({WH}.down) : \"-\" )", "downText", RED_HEX)
kpi(s, "kpiRow", "kStops", "WhKpis", "UNPLANNED STOPS", f"$type({WH}.stops) = \"number\" ? $formatNumber({WH}.stops, \"#,##0\") : \"-\"", "stopText")
# Timeline: one lane per equipment across the window, each state in its color.
card(s, "ROOT", "tlCard", padding=16)
section(s, "tlCard", "tlTitle", "Timeline", "Each lane is one piece of equipment; color is the state it was in.")
TIMELINE = (
    "(\n  $h := " + WH + "; $tone := " + STATE_TONE + ";\n"
    "  $lanes := $distinct($h.segs.code)^($);\n  $n := $count($lanes);\n"
    "  $W := 1000; $L := 60; $span := ($h.end - $h.from) > 0 ? ($h.end - $h.from) : 1;\n"
    "  $p := $n > 0 ? $min([30, 172 / $n]) : 30; $bh := $p * 0.76;\n"
    "  $x := function($t) { $L + ($W - $L - 10) * ($t - $h.from) / $span };\n"
    "  $tz := $metadata.settings.TimeZone;\n"
    "  \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 200' width='100%' height='100%' font-family='Roboto,sans-serif'>\" &\n"
    "  ($n = 0 ? \"<text x='500' y='90' text-anchor='middle' font-size='14' fill='" + SUB + "'>No state changes in this range.</text>\" :\n"
    "  $join($map($lanes, function($c, $i) {(\n"
    "    \"<text x='0' y='\" & ($i * $p + $bh / 2 + 5) & \"' font-size='13' font-weight='700' fill='" + INK + "'>\" & $c & \"</text>\" &\n"
    "    $join($h.segs[code = $c].(\"<rect x='\" & $x(t) & \"' y='\" & ($i * $p) & \"' width='\" & $max([$x(end) - $x(t), 0.6]) & \"' height='\" & $bh & \"' fill='\" & $tone(name) & \"'><title>\" & name & \"</title></rect>\"))\n"
    "  )})) &\n"
    "  $join([0, 0.25, 0.5, 0.75, 1].(\"<text x='\" & $x($h.from + $ * $span) & \"' y='194' font-size='12' text-anchor='\" & ($ = 0 ? \"start\" : $ = 1 ? \"end\" : \"middle\") & \"' fill='" + SUB + "'>\" & $moment($fromMillis($h.from + $ * $span)).tz($tz).format(\"ddd h:mm A\") & \"</text>\"))) &\n"
    "  \"</svg>\"\n)")
svg(s, "tlCard", "timeline", TIMELINE, "230px", "whTimeline")
s.design["timeline"]["props"]["style"]["__dynamicFields"]["context"].append("components.Screen.context.wh")
keep_shape(s, "timeline", "5 / 1")
card(s, "ROOT", "listCard", flexGrow=True, padding=12)
t_state, t_audit = tabs(s, "listCard", "whTabs", "WhTabs", ["State changes", "Setting changes"], height="600px")
state_table(s, t_state, "whTable", "WhTable", "WhFilter", "wh", height="540px")
# Setting changes: Fuuz keeps a data change record for every create, update and delete on Workunit.
AUD_PARAMS = ("(\n  $f := $components.WhFilter.data;\n  " + RANGE("$f.occurAt") +
              "  { \"filter\": $merge([{ \"changedAt\": { \"_gte\": $from, \"_lte\": $to } },\n"
              "      $exists($f.workunit.id) ? { \"documentId\": { \"_eq\": $f.workunit.id } } : {},\n"
              "      $exists($f.line.id) ? { \"document\": { \"workcenterId\": { \"_eq\": $f.line.id } } } : {}]),\n"
              "    \"first\": 500, \"orderBy\": [{ \"field\": \"changedAt\", \"direction\": \"desc\" }] }\n)")
table(s, t_audit, "audTable", "WhAuditTable", "WorkunitDataChange", parameters=AUD_PARAMS, height="540px")
s.design["audTable"]["props"]["query"]["dataTransform"] = {"remote": False, "transform": (
    "$append([], [edges.node.$merge([$, { \"fields\": $join($distinct($append($append($keys(difference.added), $keys(difference.updated)), $keys(difference.deleted)))[$not($ in [\"updatedAt\", \"updatedByUserId\", \"createdAt\", \"createdByUserId\", \"_trace\", \"id\", \"currentStateHistoryId\"])], \", \") }])][fields != \"\"])")}
col(s, "audTable", "aWhen", "changedAt", "When", "datetime", width=180)
col(s, "audTable", "aEquip", "document.code", "Equipment", width=140)
col(s, "audTable", "aOp", "operation", "Change", width=110)
col(s, "audTable", "aFields", "fields", "Fields changed", width=260, flex=2, data="$lookup(data, \"fields\")", fields=["difference"])
col(s, "audTable", "aWho", "whoText", "Changed by", width=180, data=WHO("changedByUser"), fields=["changedByUser.firstName", "changedByUser.lastName"])
s.design["whTabs"]["props"]["onChange"] = None
# The setting-changes table loads with the rest when Search runs.
s.design["filterCard"]  # noqa
WH_SEARCH = WH_LOAD.replace("$components.WhTable.fn.search()\n)", "$components.WhTable.fn.search();\n  $components.WhAuditTable.fn.search()\n)")
s.design["search"]["props"]["action"] = [{"type": "transformation", "transformation": WH_SEARCH}]
s.save(FOLDER)

# ------------------------------------------------------------------ Downtime
# Paretos by reason and by equipment, a daily trend, and MTTR / MTBF as ISO 22400-2 defines them: MTTR is the mean
# time to restore after a failure (unplanned downtime / number of failures), MTBF the mean operating time between
# failures (running time / number of failures). Stops come from MES Core's state history, timed as Work Unit History
# times them, and every number covers only the time inside the window.
DT_CATS = ("($f.planned = true ? [\"Unplanned Downtime\", \"Planned Downtime\", \"Starved\", \"Blocked\"] : "
           "[\"Unplanned Downtime\", \"Starved\", \"Blocked\"])")
CAT_COLOR = ("{ \"Unplanned Downtime\": \"" + RED_HEX + "\", \"Planned Downtime\": \"" + MAINT_HEX + "\", "
             "\"Starved\": \"" + AMBER_HEX + "\", \"Blocked\": \"" + NEUTRAL_HEX + "\" }")
DT_LOAD = WH_LOAD.replace("$components.WhFilter.data", "$components.DtFilter.data").replace(
    "  $run := $sum($sg[cat = \"Running\"].ms);\n  $all := $sum($sg.ms);\n"
    "  $dn := $sg[cat in " + DOWN + "];\n"
    "  $components.Screen.fn.setContextValue(\"wh\", { \"from\": $toMillis($from), \"end\": $toMillis($end),\n"
    "    \"segs\": $sg, \"lasted\": $merge($sg[$exists(id)].{ id: { \"ms\": ms, \"open\": open } }), \"changes\": $d.rows.total, \"running\": $all > 0 ? $run / $all : null,\n"
    "    \"down\": $sum($dn.ms), \"stops\": $count($dn[cat = \"Unplanned Downtime\"]) });\n"
    "  $components.WhTable.fn.search()\n)",
    "  $cats := " + DT_CATS + ";\n"
    "  $dn := $sg[cat in $cats];\n  $fail := $sg[cat = \"Unplanned Downtime\"];\n"
    "  $run := $sum($sg[cat = \"Running\"].ms);\n"
    "  $pareto := function($o) {(\n"
    "    $rows := $each($o, function($v, $k) { { \"label\": $k, \"ms\": $sum($v.ms), \"n\": $count($v) } })^(>ms);\n"
    "    $tot := $sum($rows.ms);\n"
    "    $map($rows, function($r, $i) { $merge([$r, { \"cum\": $tot > 0 ? $sum($rows[[0..$i]].ms) / $tot : 0 }]) }) )};\n"
    "  $byName := $count($dn) > 0 ? $pareto($dn{ name: [$] }) : [];\n"
    "  $byEquip := $count($dn) > 0 ? $pareto($dn{ code: [$] }) : [];\n"
    "  $day := function($t) { $moment($fromMillis($t)).tz($tz).format(\"YYYY-MM-DD\") };\n"
    "  $days := $count($dn) > 0 ? $each($dn{ $day(t): [$] }, function($v, $k) { { \"day\": $k,\n"
    "    \"label\": $moment($k).format(\"ddd D\"), \"cats\": $v{ cat: $sum(ms) }, \"ms\": $sum($v.ms) } })^(day) : [];\n"
    "  $components.Screen.fn.setContextValue(\"dt\", {\n"
    "    \"down\": $sum($dn.ms), \"stops\": $count($dn), \"failures\": $count($fail),\n"
    "    \"mttr\": $count($fail) > 0 ? $sum($fail.ms) / $count($fail) : null,\n"
    "    \"mtbf\": $count($fail) > 0 ? $run / $count($fail) : null,\n"
    "    \"lasted\": $merge($sg[$exists(id)].{ id: { \"ms\": ms, \"open\": open } }),\n"
    "    \"byName\": $byName, \"byEquip\": $byEquip, \"days\": $days, \"cats\": $cats });\n"
    "  $components.DtTable.fn.search()\n)")
assert "DtTable" in DT_LOAD
DT = "$components.Screen.context.dt"
s = Screen("DowntimeReport", "MES Course Downtime", page_load=LOAD)
header(s, "Downtime", "Where the line loses time: stops by reason and by equipment, day by day, with MTTR and MTBF (ISO 22400).")
filter_bar(s, "ROOT", "DtFilter", "WorkunitStateHistory", "occurAt", ("Previous 7 days", "day", -7, 7),
           extra=[lambda r: checkbox(s, r, "fPlanned", "DtFilter", "planned", "Include planned stops")],
           search=[{"type": "transformation", "transformation": DT_LOAD}])
s.design["fWhen"]["props"]["defaultValue"]["data"]["base"] = "now"
form(s, "ROOT", "kpis", "DtKpis", "Workunit", auto=False)
grid(s, "kpis", "kpiRow", 5, padding=0, min_cell="150px")
kpi(s, "kpiRow", "kDown", "DtKpis", "DOWNTIME", f"( $h := {HOURS}; $type({DT}.down) = \"number\" ? $h({DT}.down) : \"-\" )", "downText", RED_HEX)
kpi(s, "kpiRow", "kStops", "DtKpis", "STOPS", f"$type({DT}.stops) = \"number\" ? $formatNumber({DT}.stops, \"#,##0\") : \"-\"", "stopText")
kpi(s, "kpiRow", "kMttr", "DtKpis", "MTTR", f"( $h := {HOURS}; $type({DT}.mttr) = \"number\" ? $h({DT}.mttr) : \"-\" )", "mttrText")
kpi(s, "kpiRow", "kMtbf", "DtKpis", "MTBF", f"( $h := {HOURS}; $type({DT}.mtbf) = \"number\" ? $h({DT}.mtbf) : \"-\" )", "mtbfText")
kpi(s, "kpiRow", "kTop", "DtKpis", "TOP REASON", f"$count({DT}.byName) > 0 ? {DT}.byName[0].label : \"-\"", "topText")


def pareto_svg(path, empty):
    """JSONata: a Pareto of hours per label (bars, biggest first) with the running share as a line. Drawn 600 wide,
    about the width of its card on a desktop, so its text stays near its real size."""
    return (
        "(\n  $b := " + path + "[[0..7]];\n  $n := $count($b);\n"
        "  $top := $n > 0 ? $max($b.ms) / 3600000 : 1; $top := $top > 0 ? $top : 1;\n"
        "  $bw := $n > 0 ? 500 / $n : 500; $w := $min([$bw * 0.66, 56]);\n"
        "  $y := function($v) { 236 - 206 * $v };\n"
        "  $cx := function($i) { 52 + $i * $bw + $bw / 2 };\n"
        "  $pts := $join($map($b, function($p, $i) { $string($cx($i)) & \",\" & $string($y($p.cum)) }), \" \");\n"
        "  $cut := function($t, $k) { $length($t) > $k ? $substring($t, 0, $k - 1) & \"\u2026\" : $t };\n"
        "  \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 300' width='100%' height='100%' font-family='Roboto,sans-serif'>\" &\n"
        "  $join([0, 0.5, 1].(\"<line x1='48' x2='556' y1='\" & $y($) & \"' y2='\" & $y($) & \"' stroke='" + GRID + "' stroke-width='0.5'/>\" &\n"
        "    \"<text x='562' y='\" & ($y($) + 4) & \"' font-size='11' fill='" + SUB + "'>\" & $string($ * 100) & \"%</text>\" &\n"
        "    \"<text x='44' y='\" & ($y($) + 4) & \"' text-anchor='end' font-size='11' fill='" + SUB + "'>\" & $formatNumber($ * $top, \"0.#\") & \" h</text>\")) &\n"
        "  ($n = 0 ? \"<text x='300' y='140' text-anchor='middle' font-size='15' fill='" + SUB + "'>" + empty + "</text>\" :\n"
        "  $join($map($b, function($p, $i) {(\n"
        "    $x := $cx($i) - $w / 2; $h := 206 * ($p.ms / 3600000) / $top;\n"
        "    $words := $split($string($p.label), \" \"); $k := $bw > 70 ? 12 : 9;\n"
        "    \"<rect x='\" & $x & \"' y='\" & (236 - $h) & \"' width='\" & $w & \"' height='\" & $max([$h, 1]) & \"' rx='3' fill='\" & "
        "($i = 0 ? \"#C9C9C9\" : \"#7A7A7A\") & \"'><title>\" & $p.label & \": \" & $formatNumber($p.ms / 3600000, \"0.0\") & \" h, \" & $p.n & \" stops</title></rect>\" &\n"
        "    \"<text x='\" & $cx($i) & \"' y='\" & (230 - $h) & \"' text-anchor='middle' font-size='12' font-weight='700' fill='" + INK + "'>\" & "
        "$formatNumber($p.ms / 3600000, \"0.0\") & \"</text>\" &\n"
        "    \"<text x='\" & $cx($i) & \"' y='254' text-anchor='middle' font-size='11' fill='" + INK + "'>\" & $cut($words[0], $k) & \"</text>\" &\n"
        "    \"<text x='\" & $cx($i) & \"' y='268' text-anchor='middle' font-size='11' fill='" + INK + "'>\" & $cut($join($words[[1..9]], \" \"), $k) & \"</text>\" &\n"
        "    \"<text x='\" & $cx($i) & \"' y='284' text-anchor='middle' font-size='10' fill='" + SUB + "'>\" & $p.n & \" stops</text>\"\n  )})) &\n"
        "  \"<polyline points='\" & $pts & \"' fill='none' stroke='" + ACCENT_HEX + "' stroke-width='2.5'/>\" &\n"
        "  $join($map($b, function($p, $i) { \"<circle cx='\" & $cx($i) & \"' cy='\" & $y($p.cum) & "
        "\"' r='4' fill='" + ACCENT_HEX + "'/>\" }))) &\n  \"</svg>\"\n)")


grid(s, "ROOT", "charts", 2, padding=0, min_cell="min(100%, 420px)")
for nid, title, hint, path in (("byReason", "By reason", "Hours lost per stop reason, biggest first. The line is the running share of all downtime.", DT + ".byName"),
                               ("byEquip", "By equipment", "Hours lost per piece of equipment.", DT + ".byEquip")):
    card(s, "charts", nid + "Card", padding=16)
    section(s, nid + "Card", nid + "Title", title, hint)
    svg(s, nid + "Card", nid, pareto_svg(path, "No downtime in this range."), "320px", nid + "Svg")
    s.design[nid]["props"]["style"]["__dynamicFields"]["context"].append("components.Screen.context.dt")
    # Keep the chart's own 2:1 shape at any card width, so a phone shows no empty band above and below it.
    s.design[nid]["props"]["height"] = "auto"
    st = s.design[nid]["props"]["style"]
    st["__transform"] = st["__transform"].replace('"backgroundSize": "100% 100%" }', '"backgroundSize": "100% 100%", "width": "100%", "aspectRatio": "2 / 1" }')
card(s, "ROOT", "trendCard", padding=16)
section(s, "trendCard", "trendTitle", "Day by day", "Hours lost each day, split by kind of stop.")
TREND_SVG = (
    "(\n  $d := " + DT + ".days; $n := $count($d); $cc := " + CAT_COLOR + "; $cats := " + DT + ".cats;\n"
    "  $top := $n > 0 ? $max($d.ms) / 3600000 : 1; $top := $top > 0 ? $top : 1;\n"
    "  $bw := $n > 0 ? 860 / $n : 860; $w := $min([$bw * 0.6, 60]);\n"
    "  \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 260' width='100%' height='100%' font-family='Roboto,sans-serif'>\" &\n"
    "  $join($map($cats, function($c, $i) { \"<rect x='\" & (80 + $i * 190) & \"' y='4' width='12' height='12' rx='2' fill='\" & $lookup($cc, $c) & \"'/>\" &\n"
    "    \"<text x='\" & (98 + $i * 190) & \"' y='15' font-size='12' fill='" + SUB + "'>\" & $c & \"</text>\" })) &\n"
    "  ($n = 0 ? \"<text x='510' y='130' text-anchor='middle' font-size='16' fill='" + SUB + "'>No downtime in this range.</text>\" :\n"
    "  $join($map($d, function($p, $i) {(\n"
    "    $x := 80 + $i * $bw + ($bw - $w) / 2;\n"
    "    $stack := $reduce($cats, function($acc, $c) {(\n"
    "      $h := 190 * ($exists($lookup($p.cats, $c)) ? $lookup($p.cats, $c) : 0) / 3600000 / $top;\n"
    "      { \"y\": $acc.y - $h, \"svg\": $acc.svg & ($h > 0 ? \"<rect x='\" & $x & \"' y='\" & ($acc.y - $h) & \"' width='\" & $w & \"' height='\" & $h & \"' fill='\" & $lookup($cc, $c) & \"'><title>\" & $c & \": \" & $formatNumber($lookup($p.cats, $c) / 3600000, \"0.0\") & \" h</title></rect>\" : \"\") } )}, { \"y\": 230, \"svg\": \"\" });\n"
    "    $stack.svg & \"<text x='\" & ($x + $w / 2) & \"' y='\" & ($stack.y - 6) & \"' text-anchor='middle' font-size='12' font-weight='700' fill='" + INK + "'>\" & $formatNumber($p.ms / 3600000, \"0.0\") & \"</text>\" &\n"
    "    \"<text x='\" & ($x + $w / 2) & \"' y='250' text-anchor='middle' font-size='12' fill='" + SUB + "'>\" & $p.label & \"</text>\"\n  )}))) &\n  \"</svg>\"\n)")
svg(s, "trendCard", "trend", TREND_SVG, "240px", "dtTrend")
s.design["trend"]["props"]["style"]["__dynamicFields"]["context"].append("components.Screen.context.dt")
keep_shape(s, "trend", "1000 / 260")
card(s, "ROOT", "listCard", padding=12)
section(s, "listCard", "listTitle", "Stops", "Each stop in the window, newest first.")
state_table(s, "listCard", "dtTable", "DtTable", "DtFilter", "dt", height="480px",
            extra="{ \"state\": { \"stateCategoryId\": { \"_in\": " + DT_CATS + " } } }")
s.save(FOLDER)

# ------------------------------------------------------------------ Production Runs
# One row per MES Core production run (a run starts when an order is started on a piece of equipment and ends when
# it is unloaded), or per order on a piece of equipment: good, scrap, yield, how long it took, the rate, and the
# downtime inside it. Downtime comes from the state history, timed as Work Unit History times it.
#
# JSONata used by both tables' data transforms: given spans [{ key, wu, start, end }], the milliseconds each spent in
# a stop state. One query for every state change on those equipment from the earliest start, plus the state each was
# in at that moment.
DOWN_IN = (
    "function($spans) {(\n"
    "    $wus := $distinct($spans.wu); $old := $min($spans.start);\n"
    "    $d := $count($spans) = 0 ? {} : " + gq(
        "query ($w: WorkunitStateHistoryWhereInput, $p: WorkunitStateHistoryWhereInput) { "
        "rows: workunitStateHistory(where: $w, orderBy: [{ field: occurAt, direction: asc }], first: 50000) "
        "{ edges { node { id workunitId stateId occurAt } } } "
        "prior: workunitStateHistory(where: $p, orderBy: [{ field: occurAt, direction: asc }]) "
        "{ edges { node { workunitId _aggregate { stateId { last } } } } } " + STATES_Q + " }",
        "{ \"w\": { \"workunitId\": { \"_in\": $append([], $wus) }, \"occurAt\": { \"_gte\": $fromMillis($old) } }, "
        "\"p\": { \"workunitId\": { \"_in\": $append([], $wus) }, \"occurAt\": { \"_lt\": $fromMillis($old) } } }") + ";\n"
    "    $segs := " + SEGMENTS + ";\n    $cat := " + CAT + "; $states := $d.states.edges.node;\n"
    "    $sg := $segs($d.rows.edges.node, $d.prior.edges.node, $fromMillis($old), $now())[$cat($states, state).stateCategoryId in " + DOWN + "];\n"
    "    $merge($map($spans, function($p) { { $p.key: $sum($append(0, $sg[wu = $p.wu].$max([0, $min([end, $p.end]) - $max([t, $p.start])]))) } }))\n"
    "  )}")
FMT = ("$tm := function($x) { $moment($x).tz($metadata.settings.TimeZone).format(\"MMM D, h:mm A\") }; $t := $tm;\n  "
       "$h := function($d) { $d >= 3600000 ? $formatNumber($d / 3600000, \"0.0\") & \" h\" : $formatNumber($d / 60000, \"0\") & \" min\" };\n"
       "  $pct := function($v) { $exists($v) ? $formatNumber($v * 100, \"0.0\") & \"%\" : \"\" };\n")
RUN_WHERE = ("$merge([" + WU_WHERE("$f") + ", { \"startAt\": { \"_lte\": $to } },\n"
             "      { \"_or\": [{ \"endAt\": { \"_gte\": $from } }, { \"endAt\": { \"_isNull\": true } }] }])")
RUN_PARAMS = ("(\n  $f := $components.RunFilter.data;\n  " + RANGE("$f.when") +
              "  { \"filter\": " + RUN_WHERE + ", \"first\": 500, \"orderBy\": [{ \"field\": \"startAt\", \"direction\": \"desc\" }] }\n)")
RUN_ROWS = (
    "(\n  $n := edges.node;\n  " + FMT +
    "  $spans := $n.{ \"key\": id, \"wu\": workunitId, \"start\": $toMillis(startAt), \"end\": $exists(endAt) ? $toMillis(endAt) : $millis() };\n"
    "  $down := (" + DOWN_IN + ")($append([], $spans));\n"
    "  $o := $count($n) = 0 ? {} : " + gq("query ($w: ProductionHistoryWhereInput) { productionHistory(where: $w, orderBy: [{ field: productionRunId, direction: asc }]) "
                                          "{ edges { node { productionRunId workOrderProcessDistribution { workOrderProcess { workOrder { number } } } } } } }",
                                          "{ \"w\": { \"productionRunId\": { \"_in\": $append([], $n.id) } } }") + ";\n"
    "  $orders := $o.productionHistory.edges.node{ productionRunId: $distinct(workOrderProcessDistribution.workOrderProcess.workOrder.number) };\n"
    "  [$map($n, function($r) {(\n"
    "    $ms := ($exists($r.endAt) ? $toMillis($r.endAt) : $millis()) - $toMillis($r.startAt);\n"
    "    $g := $exists($r.produced) ? $r.produced : 0; $x := $exists($r.scrap) ? $r.scrap : 0;\n"
    "    $dn := $lookup($down, $r.id);\n"
    "    $merge([$r, { \"startText\": $t($r.startAt), \"endText\": $exists($r.endAt) ? $t($r.endAt) : \"Running\", \"lastedText\": $h($ms),\n"
    "      \"yieldText\": $g + $x > 0 ? $pct($g / ($g + $x)) : \"\",\n"
    "      \"rateText\": $ms >= 600000 ? $formatNumber($g / ($ms / 3600000), \"#,##0\") & \" / h\" : \"\",\n"
    "      \"downText\": $exists($dn) ? $h($dn) & ($ms >= 600000 ? \" (\" & $pct($dn / $ms) & \")\" : \"\") : \"\",\n"
    "      \"ordersText\": $join($append([], $lookup($orders, $r.id)), \", \") }]) )})]\n)")
DIST_PARAMS = ("(\n  $f := $components.RunFilter.data;\n  " + RANGE("$f.when") +
               "  { \"filter\": $merge([" + WU_WHERE("$f") + ", { \"productionHistories\": { \"_some\": { \"occurAt\": { \"_gte\": $from, \"_lte\": $to } } } }]),\n"
               "    \"first\": 500, \"orderBy\": [{ \"field\": \"updatedAt\", \"direction\": \"desc\" }] }\n)")
DIST_ROWS = (
    "(\n  $n := edges.node;\n  " + FMT +
    "  $p := $count($n) = 0 ? {} : " + gq("query ($w: ProductionHistoryWhereInput) { productionHistory(where: $w, orderBy: [{ field: workOrderProcessDistributionId, direction: asc }]) "
                                          "{ edges { node { workOrderProcessDistributionId scrap _aggregate { quantity { sum } occurAt { minimum maximum } } } } } }",
                                          "{ \"w\": { \"workOrderProcessDistributionId\": { \"_in\": $append([], $n.id) } } }") + ";\n"
    "  $agg := $p.productionHistory.edges.node;\n"
    "  $tot := $map($n, function($r) {(\n"
    "    $a := $agg[workOrderProcessDistributionId = $r.id];\n"
    "    { \"key\": $r.id, \"wu\": $r.workunitId, \"good\": $sum($append(0, $a[scrap != true]._aggregate.quantity.sum)), \"scrap\": $sum($append(0, $a[scrap = true]._aggregate.quantity.sum)),\n"
    "      \"start\": $min($a._aggregate.occurAt.minimum.$toMillis($)), \"end\": $max($a._aggregate.occurAt.maximum.$toMillis($)) } )});\n"
    "  $down := (" + DOWN_IN + ")($append([], $tot[$exists(start)]));\n"
    "  [$map($n, function($r, $i) {(\n"
    "    $t := $tot[key = $r.id][0]; $ms := $exists($t.start) ? $t.end - $t.start : 0;\n"
    "    $dn := $lookup($down, $r.id);\n"
    "    $merge([$r, { \"goodN\": $t.good, \"scrapN\": $t.scrap, \"firstAt\": $exists($t.start) ? $fromMillis($t.start) : null,\n"
    "      \"firstText\": $exists($t.start) ? $tm($fromMillis($t.start)) : \"\", \"lastedText\": $h($ms),\n"
    "      \"yieldText\": $t.good + $t.scrap > 0 ? $pct($t.good / ($t.good + $t.scrap)) : \"\",\n"
    "      \"planText\": $r.quantity > 0 ? $pct($t.good / $r.quantity) : \"\",\n"
    "      \"rateText\": $ms >= 600000 ? $formatNumber($t.good / ($ms / 3600000), \"#,##0\") & \" / h\" : \"\",\n"
    "      \"downText\": $exists($dn) ? $h($dn) : \"\" }]) )})]\n)")
RUN_TOTALS = (
    "(\n  $f := $components.RunFilter.data;\n  " + RANGE("$f.when") +
    "  $d := " + gq("query ($w: ProductionRunWhereInput) { productionRun(where: $w) { edges { node { _aggregate { id { count } produced { sum } scrap { sum } } } } } }",
                    "{ \"w\": " + RUN_WHERE + " }") + ";\n"
    "  $a := $d.productionRun.edges[0].node._aggregate;\n"
    "  $g := $a.produced.sum ? $a.produced.sum : 0; $x := $a.scrap.sum ? $a.scrap.sum : 0;\n"
    "  $components.Screen.fn.setContextValue(\"runs\", { \"runs\": $a.id.count ? $a.id.count : 0, \"good\": $g, \"scrap\": $x,\n"
    "    \"yield\": $g + $x > 0 ? $g / ($g + $x) : null });\n"
    "  $components.RunTable.fn.search();\n  $components.OrderTable.fn.search()\n)")
RN = "$components.Screen.context.runs"
s = Screen("ProductionRunReport", "MES Course Production Runs", page_load=LOAD)
header(s, "Production Runs", "Each production run and each order on its equipment: good, scrap, yield, how long it took, the rate it ran at, and the downtime inside it.")
filter_bar(s, "ROOT", "RunFilter", "ProductionRun", "when", ("Previous 7 days", "day", -7, 7),
           search=[{"type": "transformation", "transformation": RUN_TOTALS}])
s.design["fWhen"]["props"]["defaultValue"]["data"]["base"] = "now"
s.design["fWhen"]["props"]["target"] = {"dataPath": None}  # the tables build their own filters from it
form(s, "ROOT", "kpis", "RunKpis", "Workunit", auto=False)
grid(s, "kpis", "kpiRow", 4, padding=0, min_cell="150px")
kpi(s, "kpiRow", "kRuns", "RunKpis", "RUNS", f"( $n := {NUM}; $n({RN}.runs) )", "runsText")
kpi(s, "kpiRow", "kGood", "RunKpis", "GOOD UNITS", f"( $n := {NUM}; $n({RN}.good) )", "goodText", OK_GREEN)
kpi(s, "kpiRow", "kScrap", "RunKpis", "SCRAP UNITS", f"( $n := {NUM}; $n({RN}.scrap) )", "scrapText", RED_HEX)
kpi(s, "kpiRow", "kYield", "RunKpis", "YIELD", f"$type({RN}.yield) = \"number\" ? $formatNumber({RN}.yield * 100, \"0.0\") & \"%\" : \"-\"", "yieldText")
card(s, "ROOT", "listCard", flexGrow=True, padding=12)
t_runs, t_orders = tabs(s, "listCard", "runTabs", "RunTabs", ["By run", "By order"], height="600px")


def computed(tbl, nid, path, label, width, fields, flex=False, fmt="text"):
    """A column filled by the table's data transform (never queried by its own path)."""
    col(s, tbl, nid, path, label, fmt, width=width, data="$lookup(data, \"" + path + "\")", fields=fields, flex=flex)


table(s, t_runs, "runTable", "RunTable", "ProductionRun", parameters=RUN_PARAMS, height="540px")
s.design["runTable"]["props"]["query"]["autoLoad"] = False
s.design["runTable"]["props"]["query"]["dataTransform"] = {"remote": False, "transform": RUN_ROWS}
col(s, "runTable", "rNum", "number", "Run", width=100, fields=["number", "workunitId"])
col(s, "runTable", "rEquip", "workunit.code", "Equipment", width=96)
computed("runTable", "rOrders", "ordersText", "Orders", 120, ["id"], flex=1)
computed("runTable", "rStart", "startText", "Started", 126, ["startAt"])
computed("runTable", "rEnd", "endText", "Ended", 126, ["endAt"])
computed("runTable", "rLasted", "lastedText", "Duration", 90, ["startAt", "endAt"])
col(s, "runTable", "rGood", "produced", "Good", "integer", width=80)
col(s, "runTable", "rScrap", "scrap", "Scrap", "integer", width=70)
computed("runTable", "rYield", "yieldText", "Yield", 76, ["produced", "scrap"])
computed("runTable", "rRate", "rateText", "Rate", 90, ["produced"])
computed("runTable", "rDown", "downText", "Downtime", 124, ["id"])
table(s, t_orders, "orderTable", "OrderTable", "WorkOrderProcessDistribution", parameters=DIST_PARAMS, height="540px")
s.design["orderTable"]["props"]["query"]["autoLoad"] = False
s.design["orderTable"]["props"]["query"]["dataTransform"] = {"remote": False, "transform": DIST_ROWS}
col(s, "orderTable", "oOrder", "workOrderProcess.workOrder.number", "Order", width=120, fields=["workOrderProcess.workOrder.number", "workunitId"])
col(s, "orderTable", "oProd", "workOrderProcess.workOrder.product.name", "Product", width=120, flex=1)
col(s, "orderTable", "oEquip", "workunit.code", "Equipment", width=96)
col(s, "orderTable", "oStatus", "distributionStatus.name", "Status", width=96)
col(s, "orderTable", "oPlan", "quantity", "Planned", "integer", width=84)
computed("orderTable", "oGood", "goodN", "Good", 80, ["id"], fmt="integer")
computed("orderTable", "oScrap", "scrapN", "Scrap", 70, ["id"], fmt="integer")
computed("orderTable", "oYield", "yieldText", "Yield", 76, ["id"])
computed("orderTable", "oPct", "planText", "Of plan", 80, ["quantity"])
computed("orderTable", "oLasted", "lastedText", "Duration", 86, ["id"])
computed("orderTable", "oRate", "rateText", "Rate", 86, ["id"])
computed("orderTable", "oDown", "downText", "Downtime", 96, ["id"])
s.save(FOLDER)

# ------------------------------------------------------------------ Equipment Devices
# Replaces MES Core's Work Unit Device Map: which gateway device each piece of equipment reads its tags from.
# Core's add and edit send the picked records whole (and the line filter asks for a field that doesn't exist), so
# this one builds each create and update from the ids, and names a mapping <equipment>-<device> as Core's seed does.
def sel_field(label, path, model, label_path, required=True):
    return {"label": label, "dataPath": path, "field": path, "element": "SelectInput", "type": "select",
            "api": "Application", "dataModel": model, "labelField": label_path, "labelPath": label_path,
            "additionalFields": ["id", label_path], "selectFields": [label_path], "target": {"dataPath": path + "Id"},
            "linkTarget": None, "query": {"fields": [path + ".id", path + "." + label_path]},
            "uniqueValidationEnabled": False, "validation": {"required": required}, "description": ""}


def plain_field(label, path, element="TextInput", kind="text"):
    return {"label": label, "dataPath": path, "field": path, "element": element, "type": kind,
            "uniqueValidationEnabled": False, "validation": {"required": False}, "description": ""}


MAP_FIELDS = [plain_field("Tag prefix or number (optional)", "number"), plain_field("Primary device for this equipment", "primary", "Checkbox", "checkbox")]
MAP_ROW = "$components.Screen.context.mapRow"
MAP_SEARCH = {"type": "transformation", "remote": False, "transformation": "$components.MapTable.fn.search()"}
MAP_PARAMS = ("(\n  $f := $components.MapFilter.data;\n"
              "  { \"filter\": $merge([" + WU_WHERE("$f") + ",\n"
              "      $exists($f.device.id) ? { \"deviceId\": { \"_eq\": $f.device.id } } : {}]),\n"
              "    \"first\": 500, \"orderBy\": [{ \"field\": \"workunitId\", \"direction\": \"asc\" }] }\n)")
s = Screen("EquipmentDeviceMap", "MES Course Equipment Devices", page_load=LOAD)
header(s, "Equipment Devices", "Which gateway device each piece of equipment reads its tags from. Add a mapping, change its device, or remove it.")
card(s, "ROOT", "filterCard", padding=12)
form(s, "filterCard", "f", "MapFilter", "WorkunitDevice", auto=False)
box(s, "f", "fRow", padding=0, flexWrap=True, alignItems="flex-end", gap="0px 8px")
select(s, "fRow", "fLine", "MapFilter", "line", "Line", "Workcenter", "name", "200px")
select(s, "fRow", "fEquip", "MapFilter", "workunit", "Equipment", "Workunit", "code", "180px")
select(s, "fRow", "fDevice", "MapFilter", "device", "Device", "Device", "name", "220px")
button(s, "fRow", "search", "SearchButton", "Search", [MAP_SEARCH])
button(s, "fRow", "add", "AddButton", "Add mapping", [
    {"type": "form", "title": "Map equipment to a device", "submitIcon": "plus", "fields": [
        sel_field("Equipment", "workunit", "Workunit", "code"), sel_field("Device", "device", "Device", "name")] + MAP_FIELDS},
    {"type": "mutation", "api": "Application",
     "mutation": "mutation ($payload: [WorkunitDeviceCreatePayloadInput!]!) { mutation: createWorkunitDevice(payload: $payload) { id } }",
     "transforms": {"pre": ("{ \"payload\": [{ \"create\": { \"id\": data.workunitId & \"-\" & data.deviceId, \"workunitId\": data.workunitId,\n"
                            "  \"deviceId\": data.deviceId, \"primary\": data.primary = true, \"number\": $exists(data.number) and data.number != \"\" ? data.number : null } }] }")},
     "message": T("\"Mapped \" & data.mutation[0].id & \".\"", "addMsg")},
    MAP_SEARCH], color="secondary")
card(s, "ROOT", "listCard", flexGrow=True, padding=12)
table(s, "listCard", "mapTable", "MapTable", "WorkunitDevice", parameters=MAP_PARAMS, height="560px")
s.design["mapTable"]["props"]["query"]["autoLoad"] = False
col(s, "mapTable", "mEquip", "workunit.code", "Equipment", width=120, fields=["workunit.code", "workunit.id", "workunitId", "deviceId", "primary", "number", "device.id", "device.name"])
col(s, "mapTable", "mName", "workunit.name", "Name", width=180, flex=1)
col(s, "mapTable", "mLine", "workunit.workcenter.name", "Line", width=150)
col(s, "mapTable", "mDevice", "device.name", "Device", width=200)
col(s, "mapTable", "mPrimary", "primaryText", "Primary", width=100, data="data.primary = true ? \"Yes\" : \"No\"", fields=["primary"])
col(s, "mapTable", "mNumber", "number", "Tag prefix or number", width=180)
REMEMBER = {"type": "transformation", "remote": False,
            "transformation": "( $components.Screen.fn.setContextValue(\"mapRow\", $$.rowData); $$.rowData )"}
S.menu_col(s, "mapTable", "mMenu", [
    {"title": "Change device", "action": [
        REMEMBER,
        {"type": "form", "title": "Change the device", "submitIcon": "check", "transforms": {"pre": "$exists(rowData) ? rowData : $exists(id) ? $ : " + MAP_ROW},
         "fields": [sel_field("Device", "device", "Device", "name")] + MAP_FIELDS},
        {"type": "mutation", "api": "Application",
         "mutation": "mutation ($payload: [WorkunitDeviceUpdatePayloadInput!]!) { mutation: updateWorkunitDevice(payload: $payload) { id } }",
         "transforms": {"pre": ("{ \"payload\": [{ \"where\": { \"id\": data.id }, \"update\": { \"deviceId\": data.deviceId,\n"
                                "  \"primary\": data.primary = true, \"number\": $exists(data.number) and data.number != \"\" ? data.number : null } }] }")},
         "message": T("\"Updated \" & data.mutation[0].id & \".\"", "editMsg")},
        MAP_SEARCH]},
    {"title": "Remove mapping", "action": [
        REMEMBER,
        {"type": "confirmation", "buttonColor": "error",
         "message": T("( $r := $exists(rowData) ? rowData : $; \"Remove the mapping from \" & $r.workunit.code & \" to \" & $r.device.name & \"? Its tags stop reaching this equipment.\" )", "rmMsg")},
        {"type": "mutation", "api": "Application",
         "mutation": "mutation ($payload: [WorkunitDeviceDeletePayloadInput!]!) { mutation: deleteWorkunitDevice(payload: $payload) { id } }",
         "transforms": {"pre": "{ \"payload\": [{ \"where\": { \"id\": $exists(rowData.id) ? rowData.id : $exists(data.id) ? data.id : id } }] }"},
         "message": T("\"Removed \" & data.mutation[0].id & \".\"", "rmDone")},
        MAP_SEARCH]}])
s.save(FOLDER)

# ------------------------------------------------------------------ Scrap and Defect Codes
# Replaces MES Core's Scrap & Defect Workunits Mapping: which scrap reasons and defects an operator can pick on each
# piece of equipment (the control panel offers only these). Pick equipment on the left; every code shows whether it
# is on, and one tap turns it on or off. Allow all, clear all, or copy another piece of equipment's codes.
EQ = "$metadata.urlParameters.id"
SD_PATH = "/mesCourseReports/scrapDefectCodes/"


def mut(name, kind, payload):
    """JSONata: run one Application mutation (payload: JSONata for its payload list)."""
    return ("$query({ \"statement\": \"mutation ($p: [" + kind + "!]!) { r: " + name + "(payload: $p) { id } }\", \"variables\": { \"p\": $append([], " + payload + ") } })")


SD_REFRESH = "$components.ReasonTable.fn.search(); $components.DefectTable.fn.search(); $components.EqTable.fn.search()"
ON_Q = gq("query ($w: String) { r: workunitScrapReason(where: { workunitId: { _eq: $w } }, first: 500) { edges { node { scrapReasonId } } } "
          "d: workunitDefect(where: { workunitId: { _eq: $w } }, first: 500) { edges { node { defectId } } } }", "{ \"w\": $wu }")


def toggle(model, key):
    """One tap flips a code on this equipment: off if it's on, on if it's off (read fresh, so a stale row can't
    double-create)."""
    kind = "WorkunitScrapReason" if model == "reason" else "WorkunitDefect"
    q = "workunitScrapReason" if model == "reason" else "workunitDefect"
    body = ("  $row := $$.rowData; $wu := " + EQ + "; $id := $wu & \"-\" & $row.id;\n"
            "  $has := " + gq("query ($id: String) { m: " + q + "(where: { id: { _eq: $id } }) { edges { node { id } } } }", "{ \"id\": $id }") + ";\n"
            "  $r := $count($has.m.edges) > 0 ? " + mut("delete" + kind, kind + "DeletePayloadInput", "{ \"where\": { \"id\": $id } }") +
            " : " + mut("upsert" + kind, kind + "UpsertPayloadInput",
                        "{ \"where\": { \"id\": $id }, \"create\": { \"id\": $id, \"workunitId\": $wu, \"" + key + "\": $row.id }, \"update\": { \"workunitId\": $wu } }") + ";\n"
            "  $exists($r.errors) ? $showAlertDialog($r.errors[0].message, { \"title\": \"Couldn't save\" }) : (" + SD_REFRESH + ")\n")
    return [{"type": "transformation", "remote": False, "transformation": "(\n" + body + ")"}]


def set_all(source):
    """Make the equipment's codes match a list: every code (all), none (clear), or another equipment's (copy)."""
    return ("(\n  $wu := " + EQ + ";\n"
            "  $all := " + gq("{ r: scrapReason(first: 500) { edges { node { id } } } d: defect(first: 500) { edges { node { id } } } }", "{}") + ";\n"
            "  $cur := " + ON_Q + ";\n"
            "  $want := " + source + ";\n"
            "  $rOn := $append([], $cur.r.edges.node.scrapReasonId); $dOn := $append([], $cur.d.edges.node.defectId);\n"
            "  $rWant := $append([], $want.r); $dWant := $append([], $want.d);\n"
            "  $a := " + mut("upsertWorkunitScrapReason", "WorkunitScrapReasonUpsertPayloadInput",
                             "$rWant[$not($ in $rOn)].{ \"where\": { \"id\": $wu & \"-\" & $ }, \"create\": { \"id\": $wu & \"-\" & $, \"workunitId\": $wu, \"scrapReasonId\": $ }, \"update\": { \"workunitId\": $wu } }") + ";\n"
            "  $b := " + mut("deleteWorkunitScrapReason", "WorkunitScrapReasonDeletePayloadInput",
                             "$rOn[$not($ in $rWant)].{ \"where\": { \"id\": $wu & \"-\" & $ } }") + ";\n"
            "  $c := " + mut("upsertWorkunitDefect", "WorkunitDefectUpsertPayloadInput",
                             "$dWant[$not($ in $dOn)].{ \"where\": { \"id\": $wu & \"-\" & $ }, \"create\": { \"id\": $wu & \"-\" & $, \"workunitId\": $wu, \"defectId\": $ }, \"update\": { \"workunitId\": $wu } }") + ";\n"
            "  $d := " + mut("deleteWorkunitDefect", "WorkunitDefectDeletePayloadInput",
                             "$dOn[$not($ in $dWant)].{ \"where\": { \"id\": $wu & \"-\" & $ } }") + ";\n"
            "  $e := $append($append($append($a.errors, $b.errors), $c.errors), $d.errors);\n"
            "  $count($e) > 0 ? $showAlertDialog($e[0].message, { \"title\": \"Couldn't save\" }) : (" + SD_REFRESH + ")\n)")


ALL_SRC = "{ \"r\": $all.r.edges.node.id, \"d\": $all.d.edges.node.id }"
NONE_SRC = "{ \"r\": [], \"d\": [] }"
COPY_SRC = ("( $o := " + gq(
    "query ($w: String) { r: workunitScrapReason(where: { workunitId: { _eq: $w } }, first: 500) { edges { node { scrapReasonId } } } "
    "d: workunitDefect(where: { workunitId: { _eq: $w } }, first: 500) { edges { node { defectId } } } }", "{ \"w\": $from }") +
    "; { \"r\": $o.r.edges.node.scrapReasonId, \"d\": $o.d.edges.node.defectId } )")

def fresh(nid, keys):
    """A computed column's transforms re-run when these computed keys change (they stay out of the query)."""
    for k in ("data", "style"):
        if k in s.design[nid]["props"]:
            s.design[nid]["props"][k]["__dynamicFields"]["payload"] = keys


s = Screen("ScrapDefectCodes", "MES Course Scrap and Defect Codes")
header(s, "Scrap and Defect Codes", "Which scrap reasons and defects an operator can pick on each piece of equipment. Pick equipment, then turn codes on or off.")
card(s, "ROOT", "codeCard", padding=12)
form(s, "codeCard", "pick", "PickForm", "Workunit", auto=False)
box(s, "pick", "pickRow", padding=0, flexWrap=True, alignItems="center", justifyContent="space-between", gap="8px")
display(s, "pickRow", "pickName", "PickForm", "",
        "$exists(" + EQ + ") ? " + EQ + " & \": what an operator can pick\" : \"Pick equipment on the left\"", path="pickText", font="h6")
s.design["pickName"]["props"].update(padding=0, width="auto")
box(s, "pickRow", "pickActs", padding=0, flexWrap=True, gap="0px")
grid(s, "ROOT", "sdRow", 3, padding=0, min_cell="min(100%, 340px)", alignItems="stretch")
card(s, "sdRow", "eqCard", padding=12)
section(s, "eqCard", "eqTitle", "Equipment", "How many codes each has. Open one to change them.")
table(s, "eqCard", "eqTable", "EqTable", "Workunit", height="520px",
      parameters="{ \"first\": 500, \"orderBy\": [{ \"field\": \"code\", \"direction\": \"asc\" }] }")
s.design["eqTable"]["props"]["query"]["dataTransform"] = {"remote": False, "transform": (
    "(\n  $n := edges.node; $sel := " + EQ + ";\n"
    "  $m := " + gq("{ r: workunitScrapReason(first: 5000) { edges { node { workunitId } } } d: workunitDefect(first: 5000) { edges { node { workunitId } } } }", "{}") + ";\n"
    "  [$map($n, function($w) { $merge([$w, { \"reasonsN\": $count($m.r.edges.node[workunitId = $w.id]), \"defectsN\": $count($m.d.edges.node[workunitId = $w.id]),\n"
    "    \"pickText\": $w.id = $sel ? \"Showing\" : \"\" }]) })]\n)")}
col(s, "eqTable", "eCode", "code", "Code", width=80, fields=["code", "id"],
    style="data.id = " + EQ + " ? { \"color\": \"" + ACCENT_HEX + "\", \"fontWeight\": 700 } : {}")
col(s, "eqTable", "eName", "workcenter.name", "Line", width=70, flex=1)
col(s, "eqTable", "eCounts", "countText", "Scrap / defects", width=124, data="$string($lookup(data, \"reasonsN\")) & \" / \" & $string($lookup(data, \"defectsN\"))", fields=["id"])
fresh("eCounts", ["data.reasonsN", "data.defectsN"])
S.action_col(s, "eqTable", "eOpen", "", [{"title": "Show this equipment's codes", "icon": "arrow-right",
             "action": nav("\"" + SD_PATH + "\" & $$.rowData.id")}], width=48)

NO_EQ = "$not($exists(" + EQ + "))"
button(s, "pickActs", "allBtn", "AllowAllButton", "Allow all", [{"type": "transformation", "remote": False, "transformation": set_all(ALL_SRC)}], disabled=NO_EQ, color="secondary")
button(s, "pickActs", "clearBtn", "ClearAllButton", "Clear all", [
    {"type": "confirmation", "buttonColor": "error",
     "message": T("\"Turn off every scrap reason and defect on \" & " + EQ + " & \"? Operators can't record scrap there until you turn some back on.\"", "clrMsg")},
    {"type": "transformation", "remote": False, "transformation": set_all(NONE_SRC)}], disabled=NO_EQ, color="secondary")
button(s, "pickActs", "copyBtn", "CopyButton", "Copy from equipment", [
    {"type": "form", "title": "Copy codes from", "submitIcon": "check", "fields": [sel_field("Equipment", "workunit", "Workunit", "code")]},
    {"type": "transformation", "remote": False, "transformation": (
        "( $from := $exists($$.data.workunitId) ? $$.data.workunitId : $exists($$.workunitId) ? $$.workunitId : $$.data.workunit.id;\n"
        "  $not($exists($from)) ? $showAlertDialog(\"Pick the equipment to copy from.\", { \"title\": \"Nothing copied\" }) :\n"
        "  $from = " + EQ + " ? null : " + set_all(COPY_SRC) + " )")}], disabled=NO_EQ, color="secondary")
ON_COL = ("( $on := $lookup(data, \"on\"); $on = true ? { \"color\": \"" + OK_GREEN + "\", \"fontWeight\": 700 } : { \"color\": \"" + NEUTRAL_HEX + "\" } )")
for kind, model, key, code_desc, ename, tid in [("reason", "ScrapReason", "scrapReasonId", "message", "ReasonTable", "reasonTable"),
                                                 ("defect", "Defect", "defectId", "name", "DefectTable", "defectTable")]:
    card(s, "sdRow", tid + "Box", padding=12)
    section(s, tid + "Box", tid + "Title", "Scrap reasons" if kind == "reason" else "Defects")
    table(s, tid + "Box", tid, ename, model, height="520px",
          parameters="{ \"first\": 500, \"orderBy\": [{ \"field\": \"code\", \"direction\": \"asc\" }] }")
    rel = "workunitScrapReasons" if kind == "reason" else "workunitDefects"
    s.design[tid]["props"]["query"]["dataTransform"] = {"remote": False, "transform": (
        "(\n  $wu := " + EQ + "; $wu := $exists($wu) ? $wu : \"-\";\n"
        "  $on := " + gq("query ($w: String) { m: " + ("workunitScrapReason" if kind == "reason" else "workunitDefect") +
                         "(where: { workunitId: { _eq: $w } }, first: 500) { edges { node { " + key + " } } } }", "{ \"w\": $wu }") + ";\n"
        "  $ids := $append([], $on.m.edges.node." + key + ");\n"
        "  [$map(edges.node, function($c) { $merge([$c, { \"on\": $c.id in $ids, \"onText\": $wu = \"-\" ? \"\" : ($c.id in $ids ? \"On\" : \"Off\") }]) })]\n)")}
    col(s, tid, tid + "Code", "code", "Code", width=90, fields=["code", "id"])
    col(s, tid, tid + "Desc", code_desc, "Description", width=100, flex=1)
    col(s, tid, tid + "On", "onText", "Allowed", width=92, data="$lookup(data, \"onText\")", fields=["id"], style=ON_COL)
    fresh(tid + "On", ["data.onText", "data.on"])
    S.action_col(s, tid, tid + "Flip", "", [{"title": "Turn on or off for this equipment", "icon": "toggle-on",
                 "action": toggle(kind, key)}], width=48)
s.save(FOLDER)


# ------------------------------------------------------------------ Production Home (the floor's home page)
# The same page as the Solution's Production Home (tools/screens.py build_home), shipped with the learner package
# under its own id. MES Core's Production Homepage route opens it (install.REPLACES), and the operator and supervisor
# roles open on it, so the floor lands on every piece of equipment live instead of an empty search.
# Screen names are unique in an application, so this one is named apart from the Solution's (and a learner's own
# Lab 4 build); its route is titled Production Home, which is what the Fuuz banner shows.
S.build_home("MesCourseProductionHome", "MES Course Production Home", FOLDER, S.HOME_PURPOSE)
