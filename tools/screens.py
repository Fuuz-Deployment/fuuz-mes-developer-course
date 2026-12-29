"""Generate Fuuz screen (Craft.js flat node map) files for the course reference app.

Element props follow the MES Core package export (platform 2025.11):
- Form and Table queries carry `parameters` as a JSONata string ({ filter, orderBy, first });
- tables take their filter form by name (filterFormName) and default sort by column element name;
- filter inputs write to `target.dataPath` with a predicate, edit inputs leave target.dataPath null;
- selects bind the relation object (dataPath "product", value { id, code }), with dataModel and labelPath;
- buttons are ActionButtons whose action steps call flows ({ type: "flow", flowId, transforms.pre }),
  then reload tables or forms with fn.search() / fn.loadData();
- static text is a RichText element (Draft.js blocks); dynamic text is a DisplayText with a data transform.
"""
import copy, hashlib, json, os, re, sys

import line1_screens

OUT = sys.argv[1]
CANVAS = {"Screen", "Container", "Form", "Table", "Cards", "EmbeddedWebpage"}
DISPLAY = {"TableColumn": "Column", "RichText": "Text", "SelectInput": "Select", "ActionButton": "Action Button",
           "DisplayText": "Display Text", "TextInput": "Text Input", "IntegerInput": "Integer Input",
           "DateTimeInput": "Date Time Input", "DateInput": "Date Input", "ProgressBar": "Progress Bar",
           "ScreenWidget": "Screen Widget", "EmbeddedWebpage": "Webpage", "TabBar": "Tabs"}
INPUT_TYPES = {"TextInput": "text", "IntegerInput": "integer", "DateTimeInput": "datetime", "DateInput": "date",
               "SelectInput": "select", "DisplayText": "display", "ProgressBar": "progressBar"}


def T(expr, key=""):
    """Transform object, as the screen designer saves it."""
    context = sorted(set(re.sub(r"\.fn\..*$", "", m.lstrip("$"))
                         for m in re.findall(r"\$(?:components|metadata)(?:\.[A-Za-z0-9_]+)+", expr)))
    return {"__transform": expr, "__dynamicFields": {"payload": None, "context": context},
            "__cacheKey": key, "__remote": False}


def row_T(expr, key):
    """A transform over the element's own row or form data (data.<path>), listed as payload fields."""
    payload = sorted(set(re.findall(r"\bdata(?:\.[A-Za-z0-9_]+)+", expr)))
    return {"__transform": expr, "__dynamicFields": {"payload": payload, "context": []}, "__cacheKey": key,
            "__remote": False}


# Light theme. Course colors are the kit's dark-theme values, chosen to read on Fuuz's dark paper. On the light
# theme they wash out (pastel text on white) or turn into dark slabs under dark text. When a screen is saved, every
# color in a style, border or display transform becomes a choice on the user's theme: the dark value as designed,
# or its light-theme partner below (the kit's light status colors, pale tints for the dark tints and surfaces).
THEME_LIGHT = {
    "#5ED67C": "#1E7A3A", "#FFD04D": "#8A5A00", "#FF9890": "#B3261E", "#FFA060": "#C35822", "#C9C9C9": "#6B6B6B",
    "#E0E0E0": "#212121", "#9E9E9E": "#616161", "#B5B5B5": "#5F5F5F", "#A8A8A8": "#6E6E6E", "#5A5A5A": "#BDBDBD", "#4A4A4A": "#D6D6D6",
    "#2B2B2B": "#EEEEEE", "#303030": "#F5F5F5", "#222222": "#FAFAFA", "#3A3A3A": "#E0E0E0", "#2E2E2E": "#F0F0F0",
    "#7A7A7A": "#9A9A9A", "#333333": "#EEEEEE", "#14301C": "#E3F4E8", "#3A2E05": "#FFF3D1", "#3D1513": "#FDE4E1", "#3A1D08": "#FFE9D9"}
# The theme Fuuz is drawing in. The user setting ThemeMode is Dark, Light or System, and System (every new application's
# default) follows the device, which a screen reads as $metadata.device.themeMode. Testing the setting alone put the
# dark palette on the light page for every new user on a light-mode computer.
IS_LIGHT = ("($tmSet := $lowercase($string($metadata.settings.ThemeMode)); "
            "($tmSet = \"dark\" or $tmSet = \"light\" ? $tmSet : "
            "($lowercase($string($metadata.device.themeMode)) = \"dark\" ? \"dark\" : \"light\")) = \"light\")")
# The same answer as a word, for a page inside a frame, which can't read Fuuz's theme: "light" or "dark".
THEME_WORD = "(" + IS_LIGHT + " ? \"light\" : \"dark\")"
THEME_CONTEXT = ["metadata.device.themeMode", "metadata.settings.ThemeMode"]
THEMED_PROPS = ("style", "color", "border", "borderLeft", "background", "transform", "visualizationParameters")
_HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")


def _swap_expr(expr):
    """JSONata: each palette color in expr becomes (light ? partner : color)."""
    def pick(h):
        return "(" + IS_LIGHT + " ? \"" + THEME_LIGHT[h.upper()] + "\" : \"" + h + "\")"
    # A color that is a whole string literal, then one inside a longer double-quoted literal (SVG, CSS text).
    expr = re.sub(r'"(#[0-9A-Fa-f]{6})"', lambda m: pick(m.group(1)) if m.group(1).upper() in THEME_LIGHT else m.group(0), expr)
    return _HEX.sub(lambda m: ('" & ' + pick(m.group(0)) + ' & "') if m.group(0).upper() in THEME_LIGHT else m.group(0), expr)


def _themed(v):
    if isinstance(v, dict) and "__transform" in v:
        if not any(h.upper() in THEME_LIGHT for h in _HEX.findall(v["__transform"])):
            return v
        v = dict(v, __transform=_swap_expr(v["__transform"]))
        dyn = dict(v.get("__dynamicFields") or {})
        dyn["context"] = sorted(set((dyn.get("context") or []) + THEME_CONTEXT))
        v["__dynamicFields"] = dyn
        return v
    if isinstance(v, (dict, str)) and any(h.upper() in THEME_LIGHT for h in _HEX.findall(json.dumps(v))):
        return _themed(T(json.dumps(v)))
    return v


def theme_swap(design):
    for node in design.values():
        p = node["props"]
        for k in THEMED_PROPS:
            if k in p:
                p[k] = _themed(p[k])



class Screen:
    def __init__(self, name, title, page_load=None, widget=False):
        self.name, self.title, self.widget = name, title, widget
        self.counts = {}
        self.extra_live = []  # (name, subscription): listeners beyond the one an element's own query carries
        props = {"padding": 16, "gap": "16px", "margin": 0, "flexDirection": "column", "flexWrap": False,
                 "alignItems": "stretch",
                 "justifyContent": "flex-start", "width": "100%", "height": "100%", "hidden": False,
                 "flexGrow": False, "shadow": False, "borderRadius": 0, "flowsDelay": 0, "removeOuterMargin": False}
        if page_load:
            props["pageLoadAction"] = page_load
        self.design = {"ROOT": {
            "type": {"resolvedName": "Screen"}, "isCanvas": True, "props": props, "displayName": "Screen",
            "custom": {"elementName": "Screen", "elementCounts": self.counts},
            "parent": None, "hidden": False, "nodes": [], "linkedNodes": {}}}

    def add(self, parent, nid, kind, element_name=None, **props):
        display = DISPLAY.get(kind, kind)
        self.counts[display] = self.counts.get(display, 0) + 1
        ename = element_name or f"{kind}{self.counts[display]}"
        if kind == "Cards":
            # Cards default to blocking navigation when "dirty", and the displays on a card write their values into
            # it, so every card counts as edited: leaving the page or switching a tab would ask to discard changes.
            props.setdefault("blockNavigationWhenDirty", False)
        self.design[nid] = {"type": {"resolvedName": kind}, "isCanvas": kind in CANVAS, "props": props,
                            "displayName": display, "custom": {"elementName": ename}, "parent": parent,
                            "hidden": False, "nodes": [], "linkedNodes": {}}
        self.design[parent]["nodes"].append(nid)
        return ename

    def split_live(self):
        """Move each live subscription off the element it reloads and onto a small form of its own.

        Fuuz takes what a subscription's valueTransform returns as the element's new data. An element that reloads
        itself in that transform and returns its own `data` shows the new record for a moment and then goes back to
        the one it had when the message arrived. A separate listener's return value only touches the listener."""
        live = [n for n in self.design.values()
                if isinstance(n["props"].get("query"), dict) and n["props"]["query"].get("dataSubscription", {}).get("enabled")]
        if not live and not self.extra_live:
            return
        gap_ = self.design["ROOT"]["props"].get("gap") or "0px"
        box(self, "ROOT", "liveListeners", "column", padding=0, gap="0px", height="0px",
            style={"height": "0px", "overflow": "hidden", "marginTop": "-" + gap_})
        subs = []
        for node in live:
            q = node["props"]["query"]
            subs.append((node["custom"]["elementName"], q["dataSubscription"]))
            q["dataSubscription"] = {"enabled": False}
        for name, sub in subs + self.extra_live:
            self.add("liveListeners", "listen" + name, "Form", "Listen" + name, height="0px", flexGrow=False,
                     flexShrink=False, blockNavigationWhenDirty=False, enableConfirmOnDataChanged=False, query={
                         "api": "Application", "model": "Workunit", "query": None, "dataPath": "edges[0]",
                         "dataTransform": {"transform": None, "remote": True}, "dataSubscription": sub, "autoLoad": True,
                         "fields": ["id"], "parameters": "{ \"first\": 1 }", "disableDataChangeIndicator": True})
            key = re.search(r'"liveMsg(\w+)"', sub["valueTransform"]).group(1)
            box(self, "liveListeners", "tick" + name, padding=0, height="0px", flexGrow=False)
            self.design["tick" + name]["props"]["style"] = live_tick(key)

    def save(self, folder):
        self.split_live()
        # Fuuz Containers apply their gap prop only in grid layout; flex layout ignores it. Carry the gap into the
        # container's style so flex rows and columns space their children too.
        for node in self.design.values():
            p = node["props"]
            name = node["type"]["resolvedName"]
            if name in ("Container", "Screen") and p.get("layout", "flex") != "grid" and p.get("gap"):
                st = p.get("style")
                if isinstance(st, dict) and "__transform" not in st:
                    p["style"] = dict(st, gap=p["gap"])
        theme_swap(self.design)
        write_screen(folder, self.name, self.title, self.design)


def write_screen(folder, name, title, design):
    d = os.path.join(OUT, folder)
    os.makedirs(d, exist_ok=True)
    doc = {"components": [{"name": name, "tabTitle": title, "type": "canvas", "props": {"design": design}}]}
    with open(os.path.join(d, f"{name}.json"), "w") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")


# ------------------------------------------------------------------ element helpers

def box(s, parent, nid, direction="row", **over):
    props = {"padding": 8, "margin": 0, "flexWrap": direction == "row", "flexDirection": direction,
             "justifyContent": "flex-start", "alignItems": "center" if direction == "row" else "stretch",
             "width": "100%", "height": "auto", "hidden": False, "flexGrow": False, "flexShrink": False,
             "shadow": False, "borderRadius": 0, "collapsible": False, "collapsedFooter": False, "collapsedSize": 0,
             "collapsedByDefault": False, "onClickTransform": False, "layout": "flex", "bordersInput": {},
             "justifyItems": "start", "style": {}, "gap": "8px"}
    props.update(over)
    s.add(parent, nid, "Container", **props)


def card(s, parent, nid, direction="column", **over):
    box(s, parent, nid, direction, **dict(dict(padding=16, margin=0, shadow=True, borderRadius=8, background="paper",
                                                 gap="12px", alignItems="stretch", flexWrap=False), **over))


# JSONata: black or white text, whichever reads on a #rrggbb background (MES Core states range from dark to pastel).
INK_ON = ("function($c) {( $d := { \"0\": 0, \"1\": 1, \"2\": 2, \"3\": 3, \"4\": 4, \"5\": 5, \"6\": 6, \"7\": 7, \"8\": 8, "
          "\"9\": 9, \"a\": 10, \"b\": 11, \"c\": 12, \"d\": 13, \"e\": 14, \"f\": 15 };\n"
          "  $x := $lowercase($substring($string($c), 1));\n"
          "  $ch := function($i) { $lookup($d, $substring($x, $i, 1)) * 16 + $lookup($d, $substring($x, $i + 1, 1)) };\n"
          "  $n := $lowercase($string($c));\n"
          "  $light := $substring($n, 0, 1) = \"#\" ? ($length($x) = 6 and (0.299 * $ch(0) + 0.587 * $ch(2) + 0.114 * $ch(4)) > 160) :\n"
          "    ($contains($n, \"light\") or $n in [\"white\", \"yellow\", \"gold\", \"khaki\", \"lime\", \"aqua\", \"cyan\", "
          "\"orange\", \"pink\", \"silver\", \"beige\", \"wheat\", \"lawngreen\", \"greenyellow\", \"palegreen\"]);\n"
          "  $light ? \"#212121\" : \"#ffffff\" )}")


def badge(s, tbl, nid, path, label, color_path, width):
    """A cell colored by a record's color field, as MES Core's control panel does (backgroundColorFieldPath)."""
    col(s, tbl, nid, path, label, width=width, fields=[path, color_path])
    s.design[nid]["props"].update(backgroundColorFieldPath=color_path, headerAlign="center",
                                  style=row_T("( $ink := " + INK_ON + ";\n  { \"justifyContent\": \"center\", "
                                              "\"alignItems\": \"center\", \"fontWeight\": 700, \"color\": $ink(data."
                                              + color_path + ") } )", nid + "Style"))


def grid(s, parent, nid, columns, rows=None, min_cell=None, **over):
    """Equal cells: repeat(columns, 1fr), and repeat(rows, 1fr) when rows is given. With min_cell, as many cells
    to a row as fit at that width or more (up to columns), so a row of tiles folds to two or one on a phone."""
    extra = {"layout": "grid", "columns": columns, "gap": "16px", "justifyItems": "stretch", "alignItems": "stretch",
             "flexWrap": False}
    if rows:
        extra["rows"] = rows
    box(s, parent, nid, "row", **dict(extra, **over))
    if min_cell:
        s.design[nid]["props"].setdefault("style", {})["gridTemplateColumns"] = (
            f"repeat(auto-fit, minmax(min(100%, max({min_cell}, calc((100% - {columns - 1} * 16px) / {columns}))), 1fr))")


AMBER = "color-rgb(240,165,0)"


def header(s, title, subtitle=None, size=26, parent="ROOT"):
    """The screen's one-line purpose on the left and its actions on the right (title is kept for reference only).
    Returns the actions box."""
    # On a phone the actions wrap under the purpose line instead of squeezing it into a narrow column.
    box(s, parent, "header", padding=0, flexWrap=True, justifyContent="space-between", gap="8px 16px")
    # Fuuz already shows the screen's title in its top banner, so the canvas carries only the one-line purpose.
    if subtitle:
        rich(s, "header", "title", [(subtitle, 14, [])], width="auto")
        s.design["titleWrap"]["props"]["style"].update(flex="1 1 280px", minWidth=0)
    box(s, "header", "actions", padding=0, flexWrap=False, justifyContent="flex-end", width="auto")
    return "actions"


def _tw(s, parent, nid, width):
    """RichText paragraphs carry a 12px top and bottom margin that the element can't turn off, which breaks the
    16px rhythm of the cards. A wrapper Container pulls it back with a -12px margin; returns the wrapper's id."""
    box(s, parent, nid + "Wrap", "column", padding=0, gap="0px", width=width, style={"margin": "-12px 0"})
    return nid + "Wrap"


def rich(s, parent, nid, lines, width="100%"):
    """RichText with one line per (text, size, [extra styles such as BOLD or color-rgb(...)]). The lines share
    one block, split by line breaks, so they stack tight instead of a paragraph margin apart."""
    text_, ranges, at = "", [], 0
    for i, (value, size, styles) in enumerate(lines):
        if i:
            text_ += "\n"
            at += 1
        text_ += value
        ranges += [{"offset": at, "length": len(value), "style": st} for st in [f"fontsize-{size}"] + list(styles)]
        at += len(value)
    key = "t" + hashlib.sha1(f"{s.name}/{nid}/0".encode()).hexdigest()[:10]
    blocks = [{"key": key, "text": text_, "type": "unstyled", "depth": 0, "inlineStyleRanges": ranges,
               "entityRanges": [], "data": {}}]
    s.add(_tw(s, parent, nid, width), nid, "RichText", width="100%", height="auto",
          content={"blocks": blocks, "entityMap": {}})


def section(s, parent, nid, title, hint=None):
    """A card's heading: a bold eyebrow and, optionally, a line under it. It takes the theme's text color: a rich
    text color can't follow the theme, and the amber one read 2.1:1 on the light theme."""
    rich(s, parent, nid, [(title.upper(), 13, ["BOLD"])] + ([(hint, 13, [])] if hint else []))


def text(s, parent, nid, value, size=16, width="100%"):
    key = "t" + hashlib.sha1(f"{s.name}/{nid}".encode()).hexdigest()[:10]
    s.add(_tw(s, parent, nid, width), nid, "RichText", width="100%", height="auto", content={"blocks": [
        {"key": key, "text": value, "type": "unstyled", "depth": 0,
         "inlineStyleRanges": [{"offset": 0, "length": len(value), "style": f"fontsize-{size}"}],
         "entityRanges": [], "data": {}}], "entityMap": {}})


# The scrap reason of a production history row. The control panel (and Core's PRODUCE) records the reason picked at SCRAP
# on the count's SCRAP data record, not on scrapReason.
REASON_FIELDS = ["scrapReason.id", "scrapReason.code", "productionHistoryData.edges.node.dataTypeId",
                 "productionHistoryData.edges.node.data"]
REASON_TEXT = ("( $c := data.productionHistoryData.edges.node[dataTypeId = \"SCRAP\"].data.data.assemblyScrapReasons.scrapReason.code; "
               "$exists(data.scrapReason.code) ? data.scrapReason.code : $exists($c) ? $join($distinct($c), \", \") : \"\" )")

LIVE_RELOADS = {}  # key: (what to run, ms, settle, late), read by Screen.split_live()


def throttled(key, call, ms=1500, settle=0, late=1000):
    """A live subscription's reload, at most once every ms. MES Core announces every workunit change in the
    application on one topic, several a second on a busy line, and announces one change more than once, a few
    milliseconds apart. A transform that reloads by itself can run for all of those at the same moment, before Core
    has finished writing, and then nothing reloads again. This transform only notes the time of the message;
    live_tick() does the reloading."""
    LIVE_RELOADS[key] = (call, ms, settle, late)
    return "( $components.Screen.fn.setContextValue(\"liveMsg" + key + "\", $millis()); data )"


def live_tick(key):
    """The style of a zero-height box, run every half second: reloads when a message has come in since the last
    reload. MES Core announces a change while its flow is still writing it, so a reload less than a second after the
    message can read the old record and doesn't count as the last one (late=0 for a change announced after it is
    written, which needs one reload). The box itself never queries: with no message, nothing is read. With settle, it waits until no message has
    come for that long (or for twice ms on a line that never goes quiet), so one change redraws once."""
    call, ms, settle, late = LIVE_RELOADS[key]
    c = "$components.Screen.context"
    quiet = (" and ($now - $msg >= " + str(settle) + " or ($exists($at) and $now - $at >= " + str(2 * ms) + "))") if settle else ""
    st = T("( $now := $millis(); $msg := $lookup(" + c + ", \"liveMsg" + key + "\"); $at := $lookup(" + c + ", \"liveAt" + key + "\");\n"
           "  $exists($msg) and ($not($exists($at)) or ($at < $msg + " + str(late) + " and $now - $at >= " + str(ms) + "))" + quiet + " ? (\n"
           "    $components.Screen.fn.setContextValue(\"liveAt" + key + "\", $now);\n"
           "    " + call + " );\n"
           "  { \"height\": \"0px\", \"overflow\": \"hidden\" } )", "liveTick" + key)
    st["__refreshInterval"] = 500
    st["__dynamicFields"] = {"payload": None, "context": []}
    return st


def live_sub(model, ename, refresh="search", wid=None):
    """Live data: subscribe to the topics that announce a change and query again on each message. No screen queries
    on a timer. A subscription with no topics throws in the browser on every load, so a model with no topic here is
    not live: its screen has a Refresh button instead. wid: only this equipment's changes (a JSONata expression)."""
    topics = LIVE_TOPICS.get(model)
    if not topics:
        return {"enabled": False}
    return subscription(topics, throttled(ename, "$components." + ename + ".fn." + refresh + "()"), wid)


# MES Core announces every Workunit update and every sign-in or sign-out on WORKUNIT_TOPIC. Document 02 announces
# counts, andon requests and calls, and shifts (mesDevCourseDocLiveScreens in tools/flows.py).
WORKUNIT_TOPIC = ["system.workunit.datachange"]
COUNT_TOPIC, ANDON_TOPIC, SHIFT_TOPIC = ["mes.productionCount.dataChange"], ["mes.andon.dataChange"], "mes.shift.dataChange"
LIVE_TOPICS = {"Workunit": WORKUNIT_TOPIC, "ProductionSetupOutput": WORKUNIT_TOPIC + COUNT_TOPIC,
               "WorkunitStateHistory": WORKUNIT_TOPIC, "AndonRequest": ANDON_TOPIC, "AndonCall": ANDON_TOPIC}


def subscription(topics, value, wid=None):
    """A data subscription, with the filter that drops messages a screen has no use for: another equipment's (wid),
    and Workunit updates that change none of the fields a screen shows. Core's messages are the data change itself
    ({ value: { before, after } }); Document 02's carry workunitId."""
    f = ("( $m := $.event.body; $a := $m.value.after; $b := $m.value.before;\n"
         "  $k := function($r) { $r.currentStateHistoryId & \"|\" & $r.currentProductionRunId & \"|\" & $r.lastTransactionTypeId & \"|\" & $r.name & \"|\" & $r.code & \"|\" & $r.active };\n"
         "  $ids := [$m.workunitId, $a.workunitId, $b.workunitId, $a.id, $b.id];\n"
         "  $changed := $not($exists($a.id) and $exists($b.id)) or $k($a) != $k($b);\n"
         "  $changed" + (" and " + wid + " in $ids" if wid else "") + " )")
    return {"enabled": True, "topics": [{"topic": t} for t in topics], "filterTransform": f, "valueTransform": value}


def form(s, parent, nid, ename, model, fields=None, parameters=None, auto=True, live=False, wrap=True, primary=False,
         **over):
    """A Form on its own takes a share of its parent's free space, leaving blank space above a growing table.
    wrap puts it in a content-sized container, so it is only as tall as its fields."""
    if wrap:
        box(s, parent, nid + "Box", "column", padding=0, gap="0px", width=over.get("width", "100%"))
        parent = nid + "Box"
    q = {"api": "Application", "model": model, "query": None, "dataPath": "edges[0]",
         "dataTransform": {"transform": None, "remote": True},
         "dataSubscription": live_sub(model, ename, "loadData", live if isinstance(live, str) else None) if live else {"enabled": False},
         "autoLoad": auto, "fields": fields or ["id"], "disableDataChangeIndicator": True}
    if parameters:
        q["parameters"] = parameters
    if primary:  # read straight after a flow writes: a replica can still hold the old record
        q["readPreference"] = "primaryPreferred"
    s.add(parent, nid, "Form", ename, query=q, blockNavigationWhenDirty=False, enableConfirmOnDataChanged=False,
          **dict(dict(height="auto", flexGrow=False, flexShrink=False), **over))


def field(s, parent, nid, kind, form_name, path, label, width="100%", predicate=None, required=False, **over):
    props = {"padding": 8, "width": width, "height": "auto", "validation": {"required": required},
             "uniqueValidationEnabled": False, "visible": True, "type": INPUT_TYPES[kind], "label": label,
             "formElement": form_name, "dataPath": path, "field": path, "description": "",
             "query": {"fields": []},
             "target": {"dataPath": f"{path}.{predicate}" if predicate else None}}
    if predicate:
        props["predicate"] = predicate
    props.update(over)
    s.add(parent, nid, kind, **props)


def select(s, parent, nid, form_name, relation, label, model, label_path, width="100%", predicate=None,
           required=False, filter_expr=None, multi=False):
    """relation: the relation field (e.g. "product"); the value is the related record { id, <label> }."""
    props = {"padding": 8, "width": width, "height": "auto", "validation": {"required": required},
             "uniqueValidationEnabled": False, "visible": True, "type": "select", "label": label,
             "dialogMode": "never", "multiselect": multi, "isClearable": True, "selectAll": True,
             "searchPredicate": "contains", "api": "Application", "stateTracking": "full", "optionLimit": 15,
             "optionLimitFlex": 5, "alwaysReloadOptions": False, "formElement": form_name,
             "additionalFilter": filter_expr or {}, "dataPath": relation, "field": relation,
             "description": "", "element": "SelectInput", "dataModel": model, "labelField": label_path,
             "labelPath": label_path, "additionalFields": ["id", label_path], "selectFields": [label_path],
             "orderByField": label_path, "orderByDirection": "asc", "query": {"fields": []},
             "target": {"dataPath": f"{relation}.id.{predicate}" if predicate else None}}
    if predicate:
        props["predicate"] = predicate
    s.add(parent, nid, "SelectInput", **props)


def display(s, parent, nid, form_name, label, data_expr=None, path="value", font="h4", width="100%", clock=None):
    """clock: work the text out again every so many ms, for a text that says how long ago. It reads the data the
    screen already has; it never queries."""
    props = {"padding": 8, "width": width, "height": "auto", "validation": {"required": False},
             "uniqueValidationEnabled": False, "visible": True, "type": "display", "label": label,
             "justifyContent": "flex-start", "alignTextItems": "start", "labelFontSize": "body2", "fontSize": font,
             "formElement": form_name, "target": {"dataPath": None}, "dataPath": path, "field": path,
             "query": {"fields": []}}
    if data_expr:
        props["data"] = T(data_expr)
        if clock:
            props["data"]["__refreshInterval"] = clock
    s.add(parent, nid, "DisplayText", **props)


def table(s, parent, nid, ename, model, parameters=None, filter_form=None, selectable="none", live=False,
          sort=None, name=None, height=None, fit=False):
    """By default a table grows (flexGrow, height auto) into the rest of its parent, below the parent's title
    or toolbar; the parent must have a height of its own: a card that grows, or a grid cell. A 100% height would
    draw the table over that title. Pass a fixed height for a table in a card whose height follows its content."""
    q = {"api": "Application", "model": model, "query": None, "dataPath": "edges",
         "dataTransform": {"transform": None, "remote": True},
         "dataSubscription": live_sub(model, ename) if live else {"enabled": False},
         "autoLoad": True, "fields": ["id"], "disableDataChangeIndicator": False,
         "selectedDataChangeIndicator": None}
    if parameters:
        q["parameters"] = parameters
    props = {"margin": 0, "width": "100%", "height": height or "auto", "flexGrow": height is None and not fit, "query": q,
             "selectable": selectable,
             "showToolPanels": False, "showStatusBar": True, "enableGrouping": False, "enableCharts": False,
             "showColumnMenu": False, "enableRowDragging": False, "disableColumnDragging": True,
             "disableDragLeaveHidesColumns": True, "masterDetail": False, "hideTableHeader": False,
             "rowMultiSelectWithClick": selectable == "multiple", "limitToOneActiveDetail": False,
             "description": ""}
    if fit:  # sized to its rows, a page at a time
        props["paginated"] = True
        props["pageSize"] = 10
    if name:  # shown above the table; the element name never is
        props["tableName"] = name
    if filter_form:
        props["filterFormName"] = filter_form
    if sort:
        props["defaultSort"] = [{"field": sort[0], "direction": sort[1]}]
    s.add(parent, nid, "Table", ename, **props)


def col(s, tbl, nid, path, label, fmt="text", width=None, data=None, style=None, fields=None, flex=False, ename=None):
    """Returns the column's element name, which defaultSort refers to. data and style are JSONata over the row
    (data.<field>); fields lists all they read, the column's own field too: it replaces the default. flex: this column takes the table's spare
    width (width becomes its minimum), so the columns fill their card; give it to one wide text column per table."""
    props = {"label": label, "format": fmt, "sortable": True, "field": path.split(".")[0], "dataPath": path,
             "description": ""}
    if data:
        props["data"] = row_T(data, nid + "Data")
    if style:
        props["style"] = row_T(style, nid + "Style")
    if fields:
        props["query"] = {"fields": fields}
    if fmt == "datetime":
        props["timeZone"] = "setting"
    if flex:  # columnProperties go straight into AG Grid's column definition; flex=N weights the share
        props["columnProperties"] = {"flex": 1 if flex is True else flex, "minWidth": int(str(width or 160).rstrip("px"))}
        # Fuuz auto-sizes every column that has no width of its own to its content, which turns flex off.
        props["width"] = int(str(width or 160).rstrip("px"))
    elif width:
        props["width"] = int(str(width).rstrip("px"))  # AG Grid takes a number of pixels
    return s.add(tbl, nid, "TableColumn", ename, **props)


def ICON(name, color="inherit", size="icon", variant="duotone"):
    """A Font Awesome icon as MES Core's buttons carry it."""
    return {"icon": name, "color": color, "variant": variant, "size": size}


def action_col(s, tbl, nid, label, actions, width=120):
    """A column of icon buttons on each row; an action reads its row as $$.rowData."""
    acts = [{"title": a["title"], "useIconButton": True, "icon": ICON(a["icon"], a.get("color", "primary"), variant="light"),
             "disabled": row_T(a["disabled"].replace("data.", "rowData."), nid + str(i)) if a.get("disabled") else False,
             "hidden": False, "action": a["action"]} for i, a in enumerate(actions)]
    s.add(tbl, nid, "TableColumn", label=label, format="action", sortable=False, dataPath="na", field="na",
          query={"fields": []}, width=width, actions=acts, showColumnSuppressMenu=False, editable=False,
          headerAlign="center", description="")


def menu_col(s, tbl, nid, items, width=56):
    """One kebab menu on each row instead of a row of icons: each item is a labeled entry, read as $$.rowData."""
    # No icon key at all: a menu item with an empty icon makes Fuuz try to load icon "undefined" and throw.
    acts = [{"title": a["title"], "text": a["title"], "useIconButton": False,
             "disabled": row_T(a["disabled"].replace("data.", "rowData."), nid + str(i)) if a.get("disabled") else False,
             "hidden": False, "action": a["action"]} for i, a in enumerate(items)]
    s.add(tbl, nid, "TableColumn", label="", format="menu", menuIcon="ellipsis-v", iconSize="small", sortable=False, dataPath="na",
          field="na", query={"fields": []}, width=width, actions=acts, showColumnSuppressMenu=False, editable=False,
          headerAlign="center", description="")


def svg(s, parent, nid, expr, height, key, min_width=None):
    """Picture drawn as SVG by a JSONata transform (expr returns the <svg> markup), shown as the background of a
    Container, so it sits on the card with no frame and redraws when the data it reads changes. min_width keeps a
    wide chart legible on a phone: it never draws narrower, and its card scrolls it sideways instead."""
    if min_width:
        box(s, parent, nid + "Scroll", "column", padding=0, gap="0px", style={"overflowX": "auto", "overflowY": "hidden"})
        parent = nid + "Scroll"
    extra = (", \"minWidth\": \"" + min_width + "\"") if min_width else ""
    box(s, parent, nid, "column", padding=0, height=height, style=T(
        "( $u := \"data:image/svg+xml,\" & $encodeUrlComponent(" + expr + ");\n"
        "  { \"backgroundImage\": \"url(\\\"\" & $u & \"\\\")\", \"backgroundRepeat\": \"no-repeat\",\n"
        "    \"backgroundPosition\": \"center\", \"backgroundSize\": \"100% 100%\"" + extra + " } )", key))


def tabs(s, parent, nid, ename, titles, height="100%"):
    """A TabBar. Each tab's content is a Container linked to the bar as <elementName>Detail<tabId>; returns their ids."""
    s.add(parent, nid, "TabBar", ename, width="100%", height=height, orientation="horizontal", justifyTabs="start",
          tabWidth=160, hidden=False, tabActiveColor="primary", alwaysKeepTabsMounted=True, defaultTabIndex=0,
          tabs=[{"tabTitle": t, "tabId": i} for i, t in enumerate(titles)])
    s.design[nid]["isCanvas"] = False
    ids = []
    for i, _ in enumerate(titles):
        cid = f"{nid}Tab{i}"
        name = f"{ename}Detail{i}"
        props = {"padding": 0, "margin": 0, "flexWrap": False, "flexDirection": "column", "justifyContent": "flex-start",
                 "alignItems": "stretch", "width": "100%", "height": "100%", "hidden": False, "flexGrow": False,
                 "flexShrink": False, "shadow": False, "borderRadius": 0, "collapsible": False,
                 "collapsedFooter": False, "collapsedSize": 0, "collapsedByDefault": False, "onClickTransform": False,
                 "layout": "flex", "bordersInput": {}, "justifyItems": "start", "style": {}, "lockSize": True,
                 "gap": "16px"}
        s.design[cid] = {"type": {"resolvedName": "Container"}, "isCanvas": True, "props": props,
                         "displayName": "Container", "custom": {"elementName": name}, "parent": nid, "hidden": False,
                         "nodes": [], "linkedNodes": {}}
        s.design[nid]["linkedNodes"][name] = cid
        ids.append(cid)
    return ids


DASH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboards")


def fit_height(desktop, tablet, phone):
    """A frame height that fills the view and is at least as tall as the dashboard's content, which a data: URL
    iframe can't report. The content heights were measured at a 1440px, 820px and 390px wide view; the frame takes
    the one for the view's width (from 1100px, from 700px, below), so the page scrolls once instead of the frame."""
    return (f"max(calc(100vh - 252px), max({desktop}px, min({tablet}px, calc((1100px - 100vw) * 999)), "
            f"min({phone}px, calc((700px - 100vw) * 999))))")


def dashboard(s, parent, nid, template, statement, variables, extra="{}", trigger=None, height="calc(100vh - 252px)",
              fit=None):
    """A page drawn by HTML and JavaScript (tools/dashboards/<template>.html) inside an Embedded Webpage.
    The webpage's URL transform runs one GraphQL query as the signed-in user, splices the answer into the page as
    DATA (with DATA.theme, the user's light or dark theme) and hands it over as a data: URL, so no flow is needed. trigger names a live Form whose data changes
    redraw the page. The iframe's fixed 2px border is clipped off, and the page itself is transparent."""
    tokens = open(os.path.join(DASH_DIR, "_tokens.css")).read()
    base = open(os.path.join(DASH_DIR, "_base.css")).read().replace("/*TOKENS*/", tokens)
    html = open(os.path.join(DASH_DIR, template + ".html")).read().replace("/*BASE*/", base)
    head, tail = html.split("/*DATA*/")
    stmt = " ".join(statement.split())
    expr = ("( $d := $query({ \"statement\": " + json.dumps(stmt) + ", \"variables\": " + variables + " });\n"
            "  $page := " + json.dumps(head) + " & $string($merge([$d, " + extra + ", { \"theme\": " + THEME_WORD + " }])) & " + json.dumps(tail) + ";\n"
            "  \"data:text/html;charset=utf-8,\" & $encodeUrlComponent($page) )")
    t = T(expr, nid + "Url")
    if trigger:
        t["__dynamicFields"]["context"] = sorted(set(t["__dynamicFields"]["context"] + ["components." + trigger + ".data"]))
    s.add(parent, nid, "EmbeddedWebpage", nid[0].upper() + nid[1:], padding=0, width="100%", height=height, visible=True,
          title=template, url=t, allowSameOrigin=True, allowScripts=True, allowPopups=True, allowDownloads=True,
          allowForms=True, windowModals=True,
          style=dict({"clipPath": "inset(2px)", "margin": "-2px", "width": "calc(100% + 4px)"},
                     **({"height": fit_height(*fit)} if fit else {})))


def button(s, parent, nid, ename, label, action, disabled=None, color="primary", width="auto", height="40px",
           icon=None):
    s.add(parent, nid, "ActionButton", ename, margin=4, buttonColor=color,
          # One rule on every course screen and the control panel: a button with a label carries no icon (a Fuuz
          # button stacks its icon over the label, and icons on only some buttons read as inconsistent). Icons stay
          # only on icon-only buttons, such as a table row's actions. `icon` is kept so callers read the same.
          icon={"icon": None, "color": None, "variant": None, "size": None},
          width=width, height=height,
          disabled=T(disabled, nid + "Disabled") if disabled else False, hidden=False, useIconButton=False,
          disableHover=False, disableRipple=False, action=action, title=label, text=label)


def call_flow(flow_id, payload, then=None):
    """Action steps: run a Screen flow (its snackbar tells the user what happened), then reload what it changed."""
    steps = [{"type": "flow", "flowId": flow_id, "transforms": {"pre": payload}}]
    if then:
        # Several statements are one JSONata block only inside parentheses: "a; b" alone is a syntax error.
        if ";" in then and not then.startswith("("):
            then = "(\n" + then + "\n)"
        steps.append({"type": "transformation", "transformation": then})
    return steps


def nav(url_expr):
    return [{"type": "navigation", "navigationType": "New Webpage", "target": T(url_expr)}]


MOD = "/mesDevCourse"
# A Cards element's card width: four to a row on a desktop, two on a tablet, one on a phone (Fuuz drops min/max in an
# element's own width prop, but Cards passes its card width straight to CSS).
CARD_W4 = ("max(calc(25% - 12px), min(calc(50% - 8px), calc((1100px - 100%) * 999)), "
           "min(100%, calc((600px - 100%) * 999)))")
CARD_W3 = ("max(calc(33.33% - 11px), min(calc(50% - 8px), calc((1100px - 100%) * 999)), "
           "min(100%, calc((600px - 100%) * 999)))")

# Look and feel, shared by every screen: a bold title with a one-line purpose under it and the screen's actions on
# the right; content in paper cards with an amber eyebrow; labeled buttons are text only (no icons); pictures (gauges,
# progress, the Pareto) are SVG drawn by JSONata, so they need no extra flow and follow the data on screen.

# SVG text colors that read on both the dark and the light theme.
INK, SUB, GRID = "#e0e0e0", "#9e9e9e", "#5a5a5a"
# Status colors are the shared UI kit's dark-theme status graphics (ok, warning, error, info, neutral), so native
# screens and the HTML dashboards use one palette. Color marks state only; informational tiles stay neutral.
# Kit dark-theme status colors. No blue on the dark theme: changeover and maintenance use the kit maintenance orange,
# charts use the platform orange.
OK_GREEN, AMBER_HEX, RED_HEX, MAINT_HEX, NEUTRAL_HEX, ACCENT_HEX = "#5ED67C", "#FFD04D", "#FF9890", "#FFA060", "#C9C9C9", "#FF9804"
STATUS_COLOR = ("{ \"Planned\": \"" + NEUTRAL_HEX + "\", \"Released\": \"" + AMBER_HEX + "\", \"In Process\": \"" + OK_GREEN +
                "\", \"Complete\": \"#B5B5B5\", \"Hold\": \"" + RED_HEX + "\", \"Canceled\": \"#A8A8A8\" }")


# JSONata: a MES Core state name to the kit status color the HTML dashboards use for it (line-board.html tone()).
STATE_TONE = ("function($n) {( $n := $exists($n) ? $lowercase($string($n)) : \"\";\n"
              "  $n = \"\" ? \"" + NEUTRAL_HEX + "\" :\n"
              "  $contains($n, /starv|block|low|empty|jam/) ? \"" + AMBER_HEX + "\" :\n"
              "  $contains($n, /run|produc/) ? \"" + OK_GREEN + "\" :\n"
              "  $contains($n, /change|setup|maint/) ? \"" + MAINT_HEX + "\" :\n"
              "  $contains($n, /idle/) ? \"" + NEUTRAL_HEX + "\" : \"" + RED_HEX + "\" )}")


def kpi(s, parent, nid, form_name, label, expr, path, accent=None):
    """A KPI tile: muted label over a large value, with a rule on its left edge: neutral unless the tile shows a
    state (accent)."""
    accent = accent or NEUTRAL_HEX
    card(s, parent, nid + "Card", padding=16, gap="0px",
         bordersInput={"borderMode": "multi", "borderLeft": f"4px solid {accent}"})
    display(s, nid + "Card", nid, form_name, label, expr, path=path, font="h4")
    s.design[nid]["props"].update(labelFontSize="caption", padding=0)


def HTML_LINE(expr, size, weight=400, top=0):
    """One line of a card's text, as an HTML string expression. The value is escaped; the ink is the theme's own."""
    esc = "$replace($replace($replace($string(" + expr + "), \"&\", \"&amp;\"), \"<\", \"&lt;\"), \">\", \"&gt;\")"
    return (f"\"<div style='font-size:{size}px;font-weight:{weight};line-height:1.35;margin-top:{top}px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis'>\" & " + esc + " & \"</div>\"")


def drawn_text(s, parent, nid, html, height, lets="", clock=None, ink="currentColor"):
    """Text drawn as a picture, by a style transform, in place of display fields. A DisplayText belongs to a form, and on
    this page, which redraws with every count, those fields registering again and again crashed the page on a slow
    computer (React error 185) and froze it for minutes. The lines are an SVG that masks the box, so the ink stays the
    theme's own; ink can be a gradient, for a value in a state color. The lines never wrap, so the height is fixed;
    pass an expression for a height that depends on the data."""
    st = T("( " + lets + "\n  $svg := \"<svg xmlns='http://www.w3.org/2000/svg' width='100%' height='100%'><foreignObject width='100%' height='100%'>"
           "<div xmlns='http://www.w3.org/1999/xhtml' style='font-family:Roboto,Helvetica,Arial,sans-serif;color:#000'>\" & " + html
           + " & \"</div></foreignObject></svg>\";\n  $u := \"url(\\\"data:image/svg+xml;charset=utf-8,\" & $encodeUrlComponent($svg) & \"\\\")\";\n"
           "  { \"height\": " + (height if isinstance(height, str) else f"\"{height}px\"") + ", \"flexShrink\": 0, \"boxSizing\": \"border-box\", \"background\": \"" + ink + "\",\n"
           "    \"WebkitMaskImage\": $u, \"maskImage\": $u, \"WebkitMaskSize\": \"100% 100%\", \"maskSize\": \"100% 100%\",\n"
           "    \"WebkitMaskRepeat\": \"no-repeat\", \"maskRepeat\": \"no-repeat\" } )", nid + "Text")
    if clock:
        st["__refreshInterval"] = clock
    box(s, parent, nid, "row", padding=0, width="100%", style=st)


def drawn_kpi(s, parent, nid, label, expr, accent=None):
    """kpi() without a field: the value shrinks to fit a narrow tile."""
    card(s, parent, nid + "Card", padding=16, gap="0px",
         bordersInput={"borderMode": "multi", "borderLeft": f"4px solid {accent or NEUTRAL_HEX}"})
    drawn_text(s, nid + "Card", nid, "\"<div style='white-space:nowrap;line-height:16px;font-size:min(12px,9vw)'>" + label + "</div>\""
               + " & \"<div style='white-space:nowrap;line-height:42px;font-size:min(34px,\" & $string($round(170 / $max([1, $length($v)]), 1)) & \"vw)'>\" & $v & \"</div>\"",
               59, lets="$v := " + expr + ";")


# ------------------------------------------------------------------ Work Order List (Lab 3, MES Core WorkOrder)
s = Screen("WorkOrderList", "Work Orders", page_load="$components.WorkOrderTable.fn.search()")
acts = header(s, "Work orders", "Plan orders, release them to the line, and follow them through MES Core.")
button(s, acts, "newButton", "NewButton", "New order", nav(f"\"{MOD}/workOrders/new\""), icon="plus")
card(s, "ROOT", "listCard", flexGrow=True, style={"minHeight": "420px"})
form(s, "listCard", "filterForm", "FilterForm", "WorkOrder", auto=False)
# Three filters and the actions, four to a row on a desktop; on a tablet or phone they fold onto more rows.
grid(s, "filterForm", "filters", 4, min_cell="200px", padding=0, alignItems="end", gap="0px 16px")
select(s, "filters", "statusFilter", "FilterForm", "workOrderStatus", "Status", "WorkOrderStatus", "name",
       predicate="_eq")
select(s, "filters", "productFilter", "FilterForm", "product", "Product", "Product", "name", predicate="_eq")
field(s, "filters", "externalFilter", "TextInput", "FilterForm", "externalId", "ERP order",
      predicate="_contains")
box(s, "filters", "filterActions", padding=0, flexWrap=False, justifyContent="flex-end", gap="8px",
    style={"paddingBottom": "4px"})  # a field has 8px padding, a button a 4px margin: their bottoms line up
button(s, "filterActions", "searchButton", "SearchButton", "Search",
       [{"type": "transformation", "transformation": "$components.WorkOrderTable.fn.search()"}], color="secondary",
       icon="magnifying-glass")
button(s, "filterActions", "releaseButton", "ReleaseButton", "Release selected",
       call_flow("mesDevCourseScreenReleaseOrders", "{ \"ids\": [$components.WorkOrderTable.selectedRows.id] }",
                 "$components.WorkOrderTable.fn.search()"),
       disabled="$count($components.WorkOrderTable.selectedRows) = 0", icon="paper-plane")
table(s, "listCard", "table", "WorkOrderTable", "WorkOrder", filter_form="FilterForm", selectable="multiple")
action_col(s, "table", "cOpen", "Open", [{"title": "Open order", "icon": "arrow-up-right-from-square",
                                         "action": nav(f"\"{MOD}/workOrders/\" & $$.rowData.id")}], width=72)
num = col(s, "table", "cNumber", "number", "Order", width=130, flex=2, ename="OrderCol")
col(s, "table", "cExt", "externalId", "ERP order", width=120, flex=2)
col(s, "table", "cProduct", "product.name", "Product", width=200, flex=3)
col(s, "table", "cStatus", "workOrderStatus.name", "Status", width=120, flex=2,
    style=f"{{ \"color\": $lookup({STATUS_COLOR}, data.workOrderStatus.name), \"fontWeight\": 700 }}")
col(s, "table", "cQty", "quantity", "Quantity", "integer", width=100, flex=1)
col(s, "table", "cStart", "scheduledStartAt", "Scheduled start", "datetime", width=180, flex=2)
s.design["table"]["props"]["defaultSort"] = [{"field": num, "direction": "desc"}]
s.save("solution/screens")

# ------------------------------------------------------------------ Work Order Detail (Lab 3)
# Route /mesDevCourse/workOrders/:id. The Save button calls an upsert, so the same screen creates and edits.
# New orders start Planned; Release (Screen 01 flow) dispatches them to the line. The page load totals the order's
# MES Core production history into Screen context, which the tiles and the progress bar read.
SAVE_WO = ("mutation ($payload: [WorkOrderUpsertPayloadInput!]!) { upsertWorkOrder(payload: $payload) { id } }")
# A new order takes the next number from MES Core's Work Order Number sequence (WO000001, ...) when it is saved,
# so a number is used only by an order that exists.
NEXT_WO = ("( $g := $query({ \"statement\": \"mutation { generateSequenceNumber(payload: [{ where: { id: \\\"workOrderNumber\\\" } }]) "
           "{ label value } }\" });\n"
           "    $s := $g.data.generateSequenceNumber ? $g.data.generateSequenceNumber[0] : $g.generateSequenceNumber[0];\n"
           "    $contains($s.label, \" - \") ? $substringAfter($s.label, \" - \") : $string($s.value) )")
SAVE_PRE = ("(\n  $d := $components.OrderForm.data;\n"
            "  $n := $d.id ? $d.number : " + NEXT_WO + ";\n"

            "  $v := {\n    \"number\": $n, \"productId\": $d.product.id,\n"
            "    \"quantity\": $d.quantity, \"scheduledStartAt\": $d.scheduledStartAt\n  };\n"
            "  { \"payload\": [{ \"where\": { \"id\": $coalesce([$d.id, $n]) },\n"
            "    \"create\": $merge([$v, { \"id\": $n, \"workOrderStatusId\": \"Planned\", \"active\": true }]), \"update\": $v }] }\n)")
NEW_WO = "$metadata.urlParameters.id = \"new\""
WO_ID = "$coalesce([$metadata.urlParameters.id, \"-1\"])"
TOTALS = ("(\n  /* good and scrap for this order, summed by the server from MES Core's production history: a machine that reports every 5 s writes 5,000 records in 7 hours */\n"
          "  $r := $query({ \"statement\": \"query ($w: ProductionHistoryWhereInput) { productionHistory(where: $w, orderBy: [{ field: scrap, direction: asc }]) "
          "{ edges { node { scrap _aggregate { quantity { sum } } } } } }\",\n"
          "    \"variables\": { \"w\": { \"workOrderProcessDistribution\": { \"workOrderProcess\": { \"workOrderId\": { \"_eq\": "
          + WO_ID + " } } } } } });\n"
          "  $n := $r.data.productionHistory.edges.node ? $r.data.productionHistory.edges.node : $r.productionHistory.edges.node;\n"
          "  $components.Screen.fn.setContextValue(\"totals\", {\n"
          "    \"good\": $sum([0, $n[scrap != true]._aggregate.quantity.sum]), \"scrap\": $sum([0, $n[scrap = true]._aggregate.quantity.sum]) })\n)")
s = Screen("WorkOrderDetail", "Work Order", page_load=TOTALS)
box(s, "ROOT", "header", padding=0, flexWrap=False, justifyContent="space-between")
# No title on the canvas: Fuuz's banner names the screen. Actions sit on the right.
box(s, "header", "actions", padding=0, flexWrap=False, justifyContent="flex-end", width="100%")
button(s, "actions", "back", "BackButton", "Work orders", nav(f"\"{MOD}/workOrders\""), color="secondary",
       icon="arrow-left")
button(s, "actions", "save", "SaveButton", "Save",
       # One transformation step saves (a mutation by $query) and returns the order's id.
       [{"type": "transformation", "transformation": (
           "(\n  $v := " + SAVE_PRE + ";\n"
           "  $r := $query({ \"statement\": \"" + SAVE_WO.replace('"', '\\"') + "\", \"variables\": $v });\n"
           "  { \"id\": $v.payload[0].where.id }\n)")},
        # Each step hands its result to the next (as MES Core's print action does): a new order's id is its number,
        # so the page opens on the order just saved, with its routing and bill of materials.
        {"type": "navigation", "navigationType": "New Webpage", "target": {"__transform": f"\"{MOD}/workOrders/\" & id"}},
        {"type": "message", "title": "Saved", "message": "Work order saved", "severity": "success"}],
       disabled=("$components.OrderForm.formState.hasValidationErrors or "
                 "$components.OrderForm.data.workOrderStatus.name in [\"Complete\", \"Closed\", \"Cancelled\"]"),
       icon="floppy-disk")
# The order itself and how it is made come first; its progress and history follow once it runs.
card(s, "ROOT", "orderCard")
section(s, "orderCard", "orderTitle", "Order")
box(s, "orderCard", "newHint", "column", padding=0, gap="0px", hidden=T("$not(" + NEW_WO + ")", "newHintHidden"))
rich(s, "newHint", "newHintText", [("Pick the product, the quantity and when it should start. A new order is Planned: "
                                    "release it from Work Orders when the line should run it.", 14, [])])
form(s, "orderCard", "form", "OrderForm", "WorkOrder",
     fields=["id", "number", "quantity", "scheduledStartAt", "externalId", "createdAt", "updatedAt",
             "workOrderStatus.id", "workOrderStatus.name", "product.id", "product.name"],
     parameters="{\n  \"filter\": { \"id\": { \"_eq\": " + WO_ID + " } },\n  \"first\": 1\n}")
grid(s, "form", "cols", 2, min_cell="280px", alignItems="flex-start", padding=0)
box(s, "cols", "left", "column", padding=0)
box(s, "cols", "right", "column", padding=0)
display(s, "left", "number", "OrderForm", "Order number",
        "$exists(data.number) ? data.number : \"Assigned from the Work Order Number sequence when you save\"",
        path="numberText", font="h6")
# Finished products only: purchased materials (the BOM's caps, preforms and cartons) are not made on the line.
select(s, "left", "product", "OrderForm", "product", "Product", "Product", "name", required=True,
       filter_expr={"_not": {"productCategoryId": {"_eq": "MATERIAL"}}})
field(s, "left", "qty", "IntegerInput", "OrderForm", "quantity", "Quantity", required=True)
field(s, "left", "start", "DateTimeInput", "OrderForm", "scheduledStartAt", "Scheduled start")
# A display writes what its transform returns to its own dataPath, and the transform then runs again on that text.
# So each display has a path of its own (...Text) and reads the record's field, which nothing overwrites.
# Shown in the user's own time zone (Fuuz user settings), as the tables' datetime columns are.
STAMP = ("$type(data.{0}) = \"string\" and $contains(data.{0}, \"T\") ? "
         "$moment(data.{0}).tz($metadata.settings.TimeZone ? $metadata.settings.TimeZone : $momentTzGuess())"
         ".format(\"M/D/YYYY h:mm A z\") : \"-\"")
for nid, path, label, expr in [
        ("status", "statusText", "Status", "$exists(data.workOrderStatus.name) ? data.workOrderStatus.name : \"New\""),
        ("ext", "externalIdText", "ERP order", "data.externalId ? data.externalId : \"Entered in MES\""),
        ("created", "createdAtText", "Created", STAMP.format("createdAt")),
        ("updated", "updatedAtText", "Last change", STAMP.format("updatedAt"))]:
    display(s, "right", nid, "OrderForm", label, expr, path=path, font="body1")
s.design["status"]["props"].update(fontSize="h6")
# How the order is made: the routing and bill of materials of its product's active product strategy (MES Core
# master data, seeded by tools/seed.py). Each table's rows come from its transform, which looks the order up by the
# id in the route, so they show on the page that opens right after a new order is saved.
GQ = "( $g := $query({{ \"statement\": \"{0}\", \"variables\": {1} }}); $g.data ? $g.data : $g )"
ORDER = GQ.format("query ($id: String) { workOrder(where: { id: { _eq: $id } }, first: 1) "
                  "{ edges { node { productId quantity } } } }", "{ \"id\": " + WO_ID + " }")
grid(s, "ROOT", "howGrid", 2, min_cell="420px", padding=0, hidden=T(NEW_WO, "howHidden"))
card(s, "howGrid", "routeCard")
section(s, "routeCard", "routeTitle", "Routing",
        "The equipment this product runs on, in order, what each one does to a pack and its ideal rate.")
table(s, "routeCard", "route", "RoutingTable", "ProcessStep", height="250px",
      parameters="{ \"filter\": { \"id\": { \"_eq\": \"-1\" } } }")
s.design["route"]["props"]["query"]["dataTransform"] = {"transform": (
    "(\n  $o := " + ORDER + ".workOrder.edges.node[0];\n"
    "  $r := $o ? " + GQ.format(
        "query ($p: String) { processStep(where: { active: { _eq: true }, productStrategyProcess: { productStrategy: "
        "{ active: { _eq: true }, productId: { _eq: $p } } } }, first: 50) { edges { node { id code sequence description "
        "reference } } } approvedWorkunit(where: { productStrategyProcess: { productStrategy: { active: { _eq: true }, "
        "productId: { _eq: $p } } } }, first: 50) { edges { node { workunitId idealDuration workunit { name } } } } }",
        "{ \"p\": $o.productId }") + " : {};\n"
    "  $a := $r.approvedWorkunit.edges.node;\n"
    "  [$r.processStep.edges.node.(\n"
    "    $st := $; $u := $a[workunitId = $st.reference][0];\n"
    "    $sec := $u.idealDuration ? $number($replace($replace($string($u.idealDuration), \"PT\", \"\"), \"S\", \"\")) : 0;\n"
    "    $merge([$st, { \"machine\": $u.workunit.name ? $u.workunit.name : $st.reference,\n"
    "      \"rate\": $sec > 0 ? $formatNumber($round(3600 / $sec), \"#,##0\") & \" / h\" : \"-\" }])\n"
    "  )]^(sequence)\n)"), "remote": True}
col(s, "route", "rtSeq", "sequence", "Step", width=70)
col(s, "route", "rtMachine", "reference", "Equipment", width=270, flex=1, data="data.machine")
col(s, "route", "rtWhat", "description", "What it does", width=220, flex=2)
col(s, "route", "rtRate", "code", "Ideal rate", width=110, data="data.rate")
card(s, "howGrid", "bomCard")
section(s, "bomCard", "bomTitle", "Bill of materials",
        "What one pack consumes, and what this order needs at its planned quantity.")
table(s, "bomCard", "bom", "BomTable", "ProductStrategyProcessBom", height="250px",
      parameters="{ \"filter\": { \"id\": { \"_eq\": \"-1\" } } }")
s.design["bom"]["props"]["query"]["dataTransform"] = {"transform": (
    "(\n  $o := " + ORDER + ".workOrder.edges.node[0];\n"
    "  $r := $o ? " + GQ.format(
        "query ($p: String) { productStrategyProcessBom(where: { active: { _eq: true }, assemblyProductStrategyProcess: "
        "{ productStrategy: { active: { _eq: true }, productId: { _eq: $p } } } }, first: 50) { edges { node { id priority "
        "standardUsage reference componentProduct { id name } } } } }", "{ \"p\": $o.productId }") + " : {};\n"
    "  $q := $o.quantity ? $o.quantity : 0;\n"
    "  [$r.productStrategyProcessBom.edges.node.$merge([$, { \"needed\": $formatNumber(standardUsage * $q, \"#,##0\") }])]^(priority)\n)"),
    "remote": True}
col(s, "bom", "bmPart", "componentProduct.name", "Component", width=170, flex=2)
col(s, "bom", "bmPer", "standardUsage", "Per pack", "number", width=100)
col(s, "bom", "bmNeed", "priority", "For this order", width=130, data="data.needed")
col(s, "bom", "bmWhere", "reference", "Used at", width=220, flex=1)
# Progress: planned, good, scrap and a bar, all from the order and its history.
TOT = "$components.Screen.context.totals"
QTY = "$components.OrderForm.data.quantity"
# A new order has no counts yet: the tiles, the bar and the history appear once it exists.
form(s, "ROOT", "kpis", "OrderKpis", "WorkOrder", auto=False)
s.design["kpisBox"]["props"]["hidden"] = T(NEW_WO, "kpisHidden")
grid(s, "kpis", "kpiRow", 4, padding=0, min_cell="150px")
kpi(s, "kpiRow", "kPlanned", "OrderKpis", "PLANNED", f"$exists({QTY}) ? $formatNumber({QTY}, \"#,##0\") : \"-\"",
    "plannedText")
kpi(s, "kpiRow", "kGood", "OrderKpis", "GOOD", f"$formatNumber($exists({TOT}.good) ? {TOT}.good : 0, \"#,##0\")",
    "goodText")
kpi(s, "kpiRow", "kScrap", "OrderKpis", "SCRAP", f"$formatNumber($exists({TOT}.scrap) ? {TOT}.scrap : 0, \"#,##0\")",
    "scrapText")
kpi(s, "kpiRow", "kDone", "OrderKpis", "COMPLETE",
    f"{QTY} > 0 ? $string($round(100 * ($exists({TOT}.good) ? {TOT}.good : 0) / {QTY})) & \"%\" : \"-\"",
    "doneText")
card(s, "ROOT", "progressCard", padding=16, gap="10px", hidden=T(NEW_WO, "progressHidden"))
# One rounded track; good and scrap fill it from the left inside the same rounded clip, so every end is round.
svg(s, "progressCard", "progress", (
    "(\n  $q := " + QTY + " > 0 ? " + QTY + " : 1;\n"
    "  $g := $exists(" + TOT + ".good) ? " + TOT + ".good : 0;\n  $x := $exists(" + TOT + ".scrap) ? " + TOT + ".scrap : 0;\n"
    "  $gw := $min([1000, 1000 * $g / $q]);\n  $xw := $min([1000 - $gw, 1000 * $x / $q]);\n"
    "  \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 12' preserveAspectRatio='none' width='100%' height='100%'>\" &\n"
    "  \"<defs><clipPath id='c'><rect x='0' y='0' width='1000' height='12' rx='6'/></clipPath></defs><g clip-path='url(#c)'>\" &\n"
    "  \"<rect x='0' y='0' width='1000' height='12' fill='#4a4a4a'/>\" &\n"
    "  \"<rect x='0' y='0' width='\" & $gw & \"' height='12' fill='" + OK_GREEN + "'/>\" &\n"
    "  \"<rect x='\" & $gw & \"' y='0' width='\" & $xw & \"' height='12' fill='" + RED_HEX + "'/>\" &\n"
    "  \"</g></svg>\"\n)"), "12px", "progressSvg")
# The legend says the numbers, each next to its color, instead of explaining the colors.
form(s, "progressCard", "legendForm", "LegendForm", "WorkOrder", auto=False)
box(s, "legendForm", "legendRow", padding=0, flexWrap=True, gap="8px 28px")
G_ = f"($exists({TOT}.good) ? {TOT}.good : 0)"
X_ = f"($exists({TOT}.scrap) ? {TOT}.scrap : 0)"
for nid, color, expr, word in [
        ("lgGood", OK_GREEN, G_, "good"), ("lgScrap", RED_HEX, X_, "scrap"),
        ("lgLeft", SUB, f"( $l := ({QTY} ? {QTY} : 0) - {G_}; $l < 0 ? 0 : $l )", "still to make")]:
    display(s, "legendRow", nid, "LegendForm", "", f"\"●  \" & $formatNumber({expr}, \"#,##0\") & \" {word}\"",
            path=nid + "Text", font="subtitle2", width="auto")
    s.design[nid]["props"].update(padding=0, style={"color": color})
card(s, "ROOT", "recCard", flexGrow=True, hidden=T(NEW_WO, "recHidden"))
section(s, "recCard", "recTitle", "Production history", "Every count MES Core recorded against this order, newest first.")
table(s, "recCard", "records", "HistoryTable", "ProductionHistory", height="320px",
      parameters=("{\n  \"filter\": { \"workOrderProcessDistribution\": { \"workOrderProcess\": { \"workOrderId\": "
                  "{ \"_eq\": " + WO_ID + " } } } },\n"
                  "  \"orderBy\": [{ \"field\": \"occurAt\", \"direction\": \"desc\" }]\n}"))
col(s, "records", "rTime", "occurAt", "Time", "datetime", width=200)
col(s, "records", "rWu", "workunit.name", "Equipment", width=300)
col(s, "records", "rQty", "quantity", "Quantity", "integer", width=120)
col(s, "records", "rScrap", "scrap", "Result", width=110, data="data.scrap = true ? \"Scrap\" : \"Good\"",
    style=f"{{ \"color\": data.scrap = true ? \"{RED_HEX}\" : \"{OK_GREEN}\", \"fontWeight\": 700 }}")
col(s, "records", "rReason", "reasonText", "Scrap reason", width=320, flex=True, fields=REASON_FIELDS, data=REASON_TEXT)
s.save("solution/screens")

# ------------------------------------------------------------------ Line Board (Labs 4 and 7)
# Route /mesDevCourse/line/:line, where line is the MES Core Workcenter id (LINE1). Read only: operators run
# orders, states and scrap from MES Core's own control panel; this board shows what the edge and Core recorded.
# The board is an HTML dashboard (tools/dashboards/line-board.html): one query for the line's machines, their
# state history, loaded orders, edge links and production over the last 24 hours. A hidden live Form on the
# line's machines redraws it whenever a machine changes state.
LINE = "$metadata.urlParameters.line"
LINE_Q = """query ($line: String, $since: DateTime) {
  workcenter(where: { id: { _eq: $line } }) { edges { node { id code name } } }
  workunit(where: { workcenterId: { _eq: $line } }, orderBy: [{ field: code, direction: asc }]) {
    edges { node { id code name currentStateHistory { occurAt state { name color } mode { name } } } } }
  workunitStateHistory(where: { workunit: { workcenterId: { _eq: $line } }, occurAt: { _gte: $since } },
    orderBy: [{ field: occurAt, direction: asc }], first: 1000) {
    edges { node { workunitId occurAt state { name color } schedule { name } } } }
  productionSetupOutput(where: { workunit: { workcenterId: { _eq: $line } } }, first: 20) {
    edges { node { workunitId quantity produced scrapped workOrderProcess { workOrder { number product { code name } } } } } }
  edgeMachine(where: { workunit: { workcenterId: { _eq: $line } } }, first: 20) {
    edges { node { workunitId edgePath integrationProfile edgeState unloadedGoodCount unloadedRejectCount } } }
  productionHistory(where: { workunit: { workcenterId: { _eq: $line } }, occurAt: { _gte: $since } }, orderBy: [{ field: workunitId, direction: asc }]) {
    edges { node { workunitId scrap _aggregate { quantity { sum } } } } }
}"""
s = Screen("LineBoard", "Line Board")
s.design["ROOT"]["props"].update(padding=12, gap="0px")
DASH, NATIVE = tabs(s, "ROOT", "views", "ViewTabs", ["Dashboard", "Native"])
s.design[NATIVE]["props"].update(padding=16)
s.design[DASH]["props"].update(padding=14)  # + the page's 2px body padding = the native tab's 16px
form(s, DASH, "live", "LineLive", "Workunit", live=True, height="0px",
     fields=["id", "currentStateHistory.id", "currentStateHistory.occurAt",
             "productionSetupOutputs.edges.node.produced", "productionSetupOutputs.edges.node.scrapped"],
     parameters="{\n  \"filter\": { \"workcenterId\": { \"_eq\": " + LINE + " } }\n}")
s.design["live"]["props"]["query"]["dataPath"] = "edges"
# Counts redraw the board too, at most every 30 s: running equipment changes its count every few seconds.
s.extra_live.append(("LineCounts", subscription(COUNT_TOPIC, throttled("LineCounts", "$components.LineLive.fn.loadData()", 30000, late=0))))
s.design["liveBox"]["props"].update(height="0px")
dashboard(s, DASH, "board", "line-board", LINE_Q,
          "{ \"line\": " + LINE + ", \"since\": $fromMillis($toMillis($now()) - 24 * 3600000) }",
          "{ \"hours\": 24, \"line\": " + LINE + " }", trigger="LineLive", fit=(1010, 1720, 2480))
# The same board built from native elements, for comparison: live tiles, loaded orders, recent states, edge links.
# Route /mesDevCourse/line/:line, where line is the MES Core Workcenter id (LINE1). Read only: operators run
# orders, states and scrap from MES Core's own control panel; this board shows what the edge and Core recorded.
# One tile per machine, colored by its MES Core state; tiles and tables follow changes live.
LINE = "$metadata.urlParameters.line"
acts = header(s, "Line board", "All the equipment on the line, live from the edge and MES Core.", parent=NATIVE)
button(s, acts, "refresh", "RefreshButton", "Refresh",
       [{"type": "transformation", "transformation": "(\n  $components.MachineTiles.fn.search();\n  $components.LoadedTable.fn.search();\n"
         "  $components.EdgeTable.fn.search();\n  $components.StateHistoryTable.fn.search()\n)"}], color="primary",
       icon="arrows-rotate")
s.add(NATIVE, "tiles", "Cards", "MachineTiles", query={
    "api": "Application", "model": "Workunit", "query": None, "dataPath": "edges", "autoLoad": True,
    "dataTransform": {"transform": None, "remote": True}, "dataSubscription": live_sub("Workunit", "MachineTiles"),
    "fields": ["id", "code", "name", "currentStateHistory.occurAt", "currentStateHistory.state.name",
               "currentStateHistory.state.color", "currentStateHistory.mode.name"],
    "parameters": ("{\n  \"filter\": { \"workcenterId\": { \"_eq\": " + LINE + " } },\n"
                   "  \"orderBy\": [{ \"field\": \"code\", \"direction\": \"asc\" }]\n}")},
      blockNavigationWhenDirty=False, padding=0, margin=0, flexDirection="row", flexWrap=True, alignItems="stretch",
      # Cards gives each card its own width and height props: four to a row, two on a tablet, one on a phone.
      justifyContent="flex-start", width=CARD_W4, height="auto", hidden=False, flexGrow=False,
      shadow=False, borderRadius=0, gap="16px")
TILE = ("( $t := " + STATE_TONE + "; $c := $t($card.data.currentStateHistory.state.name);\n"
        "  { \"boxShadow\": \"inset 5px 0 0 \" & $c, \"minHeight\": \"150px\", \"paddingLeft\": \"21px\", \"gap\": \"2px\" } )")
box(s, "tiles", "tile", "column", padding=16, gap="2px", width="100%", alignItems="stretch", background="paper",
    shadow=True, borderRadius=8,
    style=T(TILE, "tileStyle"))
# Drawn, not DisplayText fields: see drawn_text().
drawn_text(s, "tile", "tText", HTML_LINE("$card.data.code & \"  \" & $substringAfter($card.data.name, $card.data.code & \" \")", 16) + " & "
           + HTML_LINE("$h.state.name ? $h.state.name : \"No state yet\"", 24, top=6) + " & "
           + HTML_LINE("$h.occurAt ? ($h.mode.name ? $h.mode.name & \"  ·  \" : \"\") & "
                       "\"for \" & ( $m := $floor(($toMillis($now()) - $toMillis($h.occurAt)) / 60000);\n"
                       "  $m < 60 ? $string($m) & \" min\" : $m < 1440 ? $string($floor($m / 60)) & \" h \" & $string($m % 60) & \" min\" : "
                       "$string($floor($m / 1440)) & \" days\" ) : \"Waiting for the edge\"", 14, top=6),
           86, lets="$h := $card.data.currentStateHistory;", clock=60000)
# Both cards share one height, whatever their row counts, so an empty table never leaves a hole beside a full one;
# on a tablet or phone they stack, each as tall.
grid(s, NATIVE, "lower", 2, padding=0, alignItems="stretch", min_cell="min(100%, 440px)")
card(s, "lower", "loadCard", height="460px")
section(s, "loadCard", "loadTitle", "Orders on equipment", "Loaded from each control panel.")
table(s, "loadCard", "loadTable", "LoadedTable", "ProductionSetupOutput", live=True,
      parameters="{\n  \"filter\": { \"workunit\": { \"workcenterId\": { \"_eq\": " + LINE + " } } }\n}")
col(s, "loadTable", "lWu", "workunit.code", "Equipment", width=110)
col(s, "loadTable", "lOrder", "workOrderProcess.workOrder.number", "Order", width=140, flex=True)
col(s, "loadTable", "lQty", "quantity", "Planned", "integer", width=95, flex=True)
col(s, "loadTable", "lGood", "produced", "Good", "integer", width=85)
col(s, "loadTable", "lScrap", "scrapped", "Scrap", "integer", width=85)
card(s, "lower", "histCard", height="460px")
section(s, "histCard", "histTitle", "Recent state changes", "The last 10 on this line.")
table(s, "histCard", "histTable", "StateHistoryTable", "WorkunitStateHistory", live=True,
      parameters=("{\n  \"filter\": { \"workunit\": { \"workcenterId\": { \"_eq\": " + LINE + " } } },\n"
                  "  \"orderBy\": [{ \"field\": \"occurAt\", \"direction\": \"desc\" }],\n  \"first\": 10\n}"))
col(s, "histTable", "hWu", "workunit.code", "Equipment", width=110)
col(s, "histTable", "hAt", "occurAt", "At", "datetime", width=175, flex=True)
col(s, "histTable", "hState", "state.name", "State", width=175, flex=True,
    style="( $t := " + STATE_TONE + "; { \"color\": $t(data.state.name), \"fontWeight\": 600 } )")
col(s, "histTable", "hShift", "schedule.name", "Shift", width=90)
card(s, NATIVE, "edgeCard")
section(s, "edgeCard", "edgeTitle", "Edge links",
        "How each piece of equipment reaches Fuuz, and units counted while no order was loaded.")
table(s, "edgeCard", "edgeTable", "EdgeTable", "EdgeMachine", fit=True,
      parameters="{\n  \"filter\": { \"workunit\": { \"workcenterId\": { \"_eq\": " + LINE + " } } }\n}")
col(s, "edgeTable", "eWu", "workunit.code", "Equipment", width=110)
col(s, "edgeTable", "ePath", "edgePath", "Edge path", width=420, flex=True)
col(s, "edgeTable", "eProfile", "integrationProfile", "Profile", width=200)
col(s, "edgeTable", "eGood", "unloadedGoodCount", "No-order good", "integer", width=170)
col(s, "edgeTable", "eRej", "unloadedRejectCount", "No-order reject", "integer", width=170)
s.save("solution/screens")

# ------------------------------------------------------------------ OEE Dashboard (Lab 8)
# An HTML dashboard (tools/dashboards/oee.html) over the last 14 days of OeeShiftResult rows, which the
# System 03 OEE rollup writes at the end of each shift: the latest day as rings, a trend, one card per machine,
# a machine-by-day heat map and every result. A hidden live Form redraws it when the rollup writes a result.
OEE_Q = """query ($since: Date) {
  oeeShiftResult(where: { shiftDate: { _gte: $since } }, first: 2000) {
    edges { node { shiftDate workunitId workunit { code name } schedule { name }
      availability performance quality oee goodCount scrapCount downtimeSeconds
      plannedProductionSeconds idealCycleTimeSeconds } } }
}"""
s = Screen("OeeDashboard", "OEE", page_load="$components.LoadTodayButton.fn.execute()")
s.design["ROOT"]["props"].update(padding=12, gap="0px")
DASH, NATIVE = tabs(s, "ROOT", "views", "ViewTabs", ["Dashboard", "Native"])
s.design[NATIVE]["props"].update(padding=16)
s.design[DASH]["props"].update(padding=14)  # + the page's 2px body padding = the native tab's 16px
form(s, DASH, "live", "OeeLive", "OeeShiftResult", live=True, height="0px", fields=["id", "oee"],
     parameters="{\n  \"orderBy\": [{ \"field\": \"updatedAt\", \"direction\": \"desc\" }],\n  \"first\": 1\n}")
s.design["live"]["props"]["query"]["dataPath"] = "edges"
s.design["liveBox"]["props"].update(height="0px")
dashboard(s, DASH, "board", "oee", OEE_Q,
          "{ \"since\": $fromMillis($toMillis($now()) - 13 * 86400000, \"[Y0001]-[M01]-[D01]\") }",
          trigger="OeeLive", fit=(1420, 2145, 3260))
# The native version: today's numbers from the Screen 02 OEE Today flow, the trend and every result.
# $executeFlow reaches only backend flows. A Screen flow runs from an action's flow step, whose post transform
# receives the flow's response as $. The Refresh button holds that action, and the page load presses it. The
# button also reads the last 14 days of shift results for the trend, and keeps both in Screen context.
TREND_Q = ("query ($w: OeeShiftResultWhereInput) { oeeShiftResult(where: $w, first: 2000) "
           "{ edges { node { shiftDate oee } } } }")
acts = header(s, "Line 1 OEE", "Availability × performance × quality, rolled up every shift.", parent=NATIVE)
button(s, acts, "loadToday", "LoadTodayButton", "Refresh",
       [{"type": "transformation", "transformation": (
           "(\n  /* $executeFlow returns the flow's response */\n"
           "  $r := $executeFlow(\"mesDevCourseScreenOeeToday\", { \"variables\": {} });\n"
           "  $t := $exists($r.day) ? $r : $exists($r.data.day) ? $r.data : $r;\n"
           "  $components.Screen.fn.setContextValue(\"today\", $t);\n"
           "  /* the trend: average OEE per shift date, oldest first */\n"
           "  $since := $fromMillis($toMillis($now()) - 14 * 86400000, \"[Y0001]-[M01]-[D01]\");\n"
           "  $q := $query({ \"statement\": \"" + TREND_Q + "\", \"variables\": { \"w\": { \"shiftDate\": { \"_gte\": $since } } } });\n"
           "  $n := $q.data.oeeShiftResult.edges.node ? $q.data.oeeShiftResult.edges.node : $q.oeeShiftResult.edges.node;\n"
           "  /* every one of the 14 days, so a day with no results shows as a gap, not a missing day */\n"
           "  $days := [0..13].$fromMillis($toMillis($now()) - (13 - $) * 86400000, \"[Y0001]-[M01]-[D01]\");\n"
           "  $components.Screen.fn.setContextValue(\"trend\", [$map($days, function($d) {(\n"
           "    $v := $n[shiftDate = $d].oee; { \"day\": $d, \"oee\": $count($v) > 0 ? $average($v) : null } )})])\n)")}],
       color="primary", icon="arrows-rotate")
TODAY = "$components.Screen.context.today"
card(s, NATIVE, "gaugeCard", padding=16, gap="4px")
section(s, "gaugeCard", "gaugeTitle", "Latest shift day", "World class is 85% OEE. Green at 85% and up, amber at 60%, red below.")
GAUGE = ("function($x, $cx, $label, $big) {(\n"
         "    $r := $big ? 70 : 52; $w := $big ? 14 : 10; $c := 2 * 3.14159 * $r;\n"
         "    $v := $type($x) = \"number\" ? $x : 0;\n"
         "    $col := $type($x) != \"number\" ? \"" + GRID + "\" : $v >= 0.85 ? \"" + OK_GREEN + "\" : $v >= 0.6 ? \"" + AMBER_HEX +
         "\" : \"" + RED_HEX + "\";\n"
         "    \"<circle cx='\" & $cx & \"' cy='95' r='\" & $r & \"' fill='none' stroke='" + GRID + "' stroke-width='\" & $w & \"'/>\" &\n"
         "    \"<circle cx='\" & $cx & \"' cy='95' r='\" & $r & \"' fill='none' stroke='\" & $col & \"' stroke-width='\" & $w & \"' "
         "stroke-linecap='\" & ($c * $min([$v, 1]) > 2 * $w ? \"round\" : \"butt\") & \"' stroke-dasharray='\" & ($c * $min([$v, 1])) & \" \" & $c & \"' transform='rotate(-90 \" & $cx & \" 95)'/>\" &\n"
         "    \"<text x='\" & $cx & \"' y='\" & ($big ? 105 : 102) & \"' text-anchor='middle' font-family='Roboto,sans-serif' "
         "font-weight='700' font-size='\" & ($big ? 34 : 24) & \"' fill='" + INK + "'>\" & "
         "($type($x) = \"number\" ? $string($round($v * 100, 1)) & \"%\" : \"-\") & \"</text>\" &\n"
         "    \"<text x='\" & $cx & \"' y='188' text-anchor='middle' font-family='Roboto,sans-serif' font-size='15' "
         "fill='" + SUB + "'>\" & $label & \"</text>\"\n  )}")
# One ring per cell, four to a row on a desktop and two on a phone, so each stays legible at any width.
grid(s, "gaugeCard", "gaugeRow", 4, min_cell="140px", padding=0, gap="8px")
for gid, path, label, big in [("gOee", "oee", "OEE", "true"), ("gAvail", "availability", "Availability", "false"),
                              ("gPerf", "performance", "Performance", "false"), ("gQual", "quality", "Quality", "false")]:
    svg(s, "gaugeRow", gid, (
        "(\n  $g := " + GAUGE + ";\n  $t := " + TODAY + ";\n"
        "  \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 280 200' width='100%' height='100%'>\" &\n"
        "  $g($t." + path + ", 140, \"" + label + "\", " + big + ") & \"</svg>\"\n)"), "180px", gid + "Svg")
TREND = "$components.Screen.context.trend"
card(s, NATIVE, "trendCard", padding=16, gap="4px")
section(s, "trendCard", "trendTitle", "Last 14 days", "Average OEE across equipment and shifts, per day. The dashed line is 85%.")
svg(s, "trendCard", "trend", (
    "(\n  $d := " + TREND + ";\n  $n := $count($d);\n"
    "  $bw := $n > 0 ? 910 / $n : 910; $w := $min([$bw * 0.7, 56]);\n"
    "  $y := function($v) { 180 - 160 * $min([$max([$v, 0]), 1]) };\n"
    "  \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 210' width='100%' height='100%' font-family='Roboto,sans-serif'>\" &\n"
    "  $join([0, 0.5, 1].(\"<line x1='60' x2='980' y1='\" & $y($) & \"' y2='\" & $y($) & \"' stroke='" + GRID + "' stroke-width='0.5'/>\" &\n"
    "    \"<text x='50' y='\" & ($y($) + 4) & \"' text-anchor='end' font-size='12' fill='" + SUB + "'>\" & $string($ * 100) & \"%</text>\")) &\n"
    "  ($count($d[$type(oee) = \"number\"]) = 0 ? \"<text x='520' y='105' text-anchor='middle' font-size='16' fill='" + SUB + "'>No shift results yet. "
    "The OEE rollup writes one per piece of equipment at the end of each shift.</text>\" :\n"
    "  $join($map($d, function($p, $i) {(\n"
    "    $x := 70 + $i * $bw + ($bw - $w) / 2;\n"
    "    $type($p.oee) != \"number\" ? \"<text x='\" & ($x + $w / 2) & \"' y='176' text-anchor='middle' font-size='12' fill='" + SUB + "'>-</text>\" & "
    "\"<text x='\" & ($x + $w / 2) & \"' y='200' text-anchor='middle' font-size='12' fill='" + SUB + "'>\" & $substring($p.day, 5) & \"</text>\" : (\n"
    "    $h := 180 - $y($p.oee);\n"
    "    $col := $p.oee >= 0.85 ? \"" + OK_GREEN + "\" : $p.oee >= 0.6 ? \"" + AMBER_HEX + "\" : \"" + RED_HEX + "\";\n"
    "    \"<rect x='\" & $x & \"' y='\" & $y($p.oee) & \"' width='\" & $w & \"' height='\" & $h & \"' rx='3' fill='\" & $col & \"'/>\" &\n"
    "    \"<text x='\" & ($x + $w / 2) & \"' y='\" & ($y($p.oee) - 6) & \"' text-anchor='middle' font-size='12' fill='" + INK + "'>\" & "
    "$string($round($p.oee * 100)) & \"%</text>\" &\n"
    "    \"<text x='\" & ($x + $w / 2) & \"' y='200' text-anchor='middle' font-size='12' fill='" + SUB + "'>\" & "
    "$substring($p.day, 5) & \"</text>\" )\n  )}))) &\n"
    "  \"<line x1='60' x2='980' y1='\" & $y(0.85) & \"' y2='\" & $y(0.85) & \"' stroke='" + OK_GREEN + "' stroke-dasharray='6 4'/>\" &\n"
    "  \"</svg>\"\n)"), "220px", "trendSvg", min_width="640px")
card(s, NATIVE, "resultsCard", flexGrow=True)
form(s, "resultsCard", "filterForm", "OeeFilter", "OeeShiftResult", auto=False)
box(s, "filterForm", "fRow", padding=0, flexWrap=True, alignItems="flex-end", gap="8px 16px")
section(s, "fRow", "resultsTitle", "Results by shift",
        "One row per piece of equipment and shift. Check shows performance over 100%: the ideal cycle time or a count is wrong.")
s.design["resultsTitle"]["props"]["width"] = "auto"
box(s, "fRow", "fRight", padding=0, flexWrap=False, justifyContent="flex-end", alignItems="flex-end", flexGrow=True,
    width="auto", style={"flex": "1 1 300px"})
select(s, "fRight", "fWc", "OeeFilter", "workunit", "Equipment", "Workunit", "name", "240px", predicate="_eq")
button(s, "fRight", "fSearch", "SearchButton", "Search",
       [{"type": "transformation", "transformation": "$components.OeeTable.fn.search()"}], color="primary",
       icon="magnifying-glass")
table(s, "resultsCard", "table", "OeeTable", "OeeShiftResult", filter_form="OeeFilter", height="360px")
date_col = col(s, "table", "oDate", "shiftDate", "Date", "date", width=124)
col(s, "table", "oShift", "schedule.name", "Shift", width=100)
col(s, "table", "oWc", "workunit.name", "Equipment", width=170, flex=True,
    data="$trim($substringBefore(data.workunit.name & \" (\", \" (\"))")
col(s, "table", "oGood", "goodCount", "Good", "integer", width=90)
col(s, "table", "oScrap", "scrapCount", "Scrap", "integer", width=90)
col(s, "table", "oDown", "downtimeSeconds", "Down (min)", "float", width=110,
    data="$round(data.downtimeSeconds / 60, 1)")
for nid, path, label in [("oA", "availability", "Avail."), ("oP", "performance", "Perf."),
                         ("oQ", "quality", "Quality"), ("oO", "oee", "OEE")]:
    col(s, "table", nid, path, label, "text", width=95,
        data=f"$type(data.{path}) = \"number\" ? $string($round(data.{path} * 100, 1)) & \"%\" : \"\"",
        style=(f"{{ \"color\": data.{path} >= 0.85 ? \"{OK_GREEN}\" : data.{path} >= 0.6 ? \"{AMBER_HEX}\" : \"{RED_HEX}\", "
               f"\"fontWeight\": {700 if path == 'oee' else 500} }}"))
# The rollup saves performance as 100% at most, so this works out the real figure and shows it when it is over 100%.
col(s, "table", "oCheck", "idealCycleTimeSeconds", "Check", "text", width=110,
    data=("( $run := data.plannedProductionSeconds - data.downtimeSeconds;\n"
          "  $p := $run > 0 ? data.idealCycleTimeSeconds * (data.goodCount + data.scrapCount) / $run : 0;\n"
          "  $round($p * 100, 1) > 100 ? \"Perf. \" & $string($round($p * 100)) & \"%\" : \"\" )"),
    style=f"{{ \"color\": \"{AMBER_HEX}\", \"fontWeight\": 500 }}",
    fields=["idealCycleTimeSeconds", "plannedProductionSeconds", "downtimeSeconds", "goodCount", "scrapCount"])
s.design["table"]["props"]["defaultSort"] = [{"field": date_col, "direction": "desc"}]
s.save("solution/screens")


# ------------------------------------------------------------------ Production Home
# The line at a glance, live. A strip of line totals over one card per piece of equipment. Each card opens on a band in
# the color of the equipment's state (what it is doing and for how long), then the order it runs and how far along it
# is, a timeline of today in state colors with today's good, scrap, stops and running time, who is signed in, and any
# open call for help, which the responder clears from the card. The foot of the card opens the control panel.
# build_home() makes two copies: the Solution's Production Home (Lab 4's stretch reference) and, in the learner
# package, the page MES Core's Production Homepage route and the floor roles open on (tools/report_screens.py).
STATE_SOFT = ("function($c) { $lookup({ \"" + OK_GREEN + "\": \"#14301C\", \"" + AMBER_HEX + "\": \"#3A2E05\", \""
              + RED_HEX + "\": \"#3D1513\", \"" + MAINT_HEX + "\": \"#3A1D08\", \"" + NEUTRAL_HEX + "\": \"#333333\" }, $c) }")
HOME_PILL = ("( $t := " + STATE_TONE + "; $s := " + STATE_SOFT + "; $c := $t($card.data.currentStateHistory.state.name);\n"
             "  { \"background\": $s($c), \"border\": \"1px solid \" & $c, \"borderRadius\": \"8px\", \"padding\": \"14px 16px\" } )")
SINCE = ("( $m := $floor(($toMillis($now()) - $toMillis($card.data.currentStateHistory.occurAt)) / 60000);\n"
         "  $card.data.currentStateHistory.occurAt ? (($card.data.currentStateHistory.mode.name ? $card.data.currentStateHistory.mode.name & \" mode  ·  \" : \"\") &\n"
         "    \"for \" & ($m < 1 ? \"under a minute\" : $m < 60 ? $string($m) & \" min\" : $m < 1440 ? $string($floor($m / 60)) & \" h \" & $string($m % 60) & \" min\" : "
         "$string($floor($m / 1440)) & \" days\")) : \"Set its mode on the control panel\" )")
HOME_SINCE = ("( $m := $floor(($toMillis($now()) - $toMillis($card.data.currentStateHistory.occurAt)) / 60000);\n"
              "  $card.data.currentStateHistory.occurAt ? (\"for \" & ($m < 1 ? \"under a minute\" : $m < 60 ? $string($m) & \" min\" : "
              "$m < 1440 ? $string($floor($m / 60)) & \" h \" & $string($m % 60) & \" min\" : $string($floor($m / 1440)) & \" days\") &\n"
              "    ($card.data.currentStateHistory.mode.name ? \"  ·  \" & $card.data.currentStateHistory.mode.name & \" mode\" : \"\")) : "
              "\"Set its mode on the control panel\" )")
# Its own name: build_home() also runs after this file has set PSO for the control panel (tools/report_screens.py).
CARD_PSO = "$card.data.productionSetupOutputs.edges.node[0]"
HOME_WU = ("{\n  \"filter\": $merge([{ \"active\": { \"_eq\": true } },\n"
           "    $components.LineForm.data.workcenter.id ? { \"workcenterId\": { \"_eq\": $components.LineForm.data.workcenter.id } } : {}]),\n"
           "  \"orderBy\": [{ \"field\": \"code\", \"direction\": \"asc\" }]\n}")
# Today's history for every card in one query: good and scrap per equipment as server-side sums, and the state
# changes since midnight with each equipment's last state before it, which make the timeline.
HOME_TODAY = " ".join("""
query ($s: DateTime) {
  ph: productionHistory(where: { occurAt: { _gte: $s } }, orderBy: [{ field: workunitId, direction: asc }]) {
    edges { node { workunitId scrap _aggregate { quantity { sum } } } } }
  rows: workunitStateHistory(where: { occurAt: { _gte: $s } }, orderBy: [{ field: occurAt, direction: asc }], first: 20000) {
    edges { node { workunitId stateId occurAt } } }
  prior: workunitStateHistory(where: { occurAt: { _lt: $s } }, orderBy: [{ field: occurAt, direction: asc }]) {
    edges { node { workunitId _aggregate { stateId { last } } } } }
  states: state(first: 1000) { edges { node { id name stateCategoryId } } }
  calls: andonRequest(first: 500, readPreference: primaryPreferred) { edges { node { id source type createdAt } } }
}""".split())
HOME_CALLS = 8  # call banners a card can list; the calls box shows two and scrolls to the rest
HOME_DATA = (
    "( $tz := $metadata.settings.TimeZone;\n"
    "  $day := $moment().tz($tz).startOf(\"day\"); $d0 := $toMillis($day.toISOString()); $now := $millis();\n"
    "  $q := $query({ \"statement\": " + json.dumps(HOME_TODAY) + ", \"variables\": { \"s\": $day.toISOString() } });\n"
    "  $q := $exists($q.data) ? $q.data : $q;\n"
    "  $states := $q.states.edges.node; $rows := $q.rows.edges.node; $prior := $q.prior.edges.node;\n"
    "  $ph := $q.ph.edges.node; $r := $q.calls.edges.node;\n"
    "  $st := function($id) { $states[$lowercase(id) = $lowercase($id)][0] };\n"
    "  $t := " + STATE_TONE + ";\n"
    # A state lasts until the next change on the same equipment; the first one today began with the last before midnight.
    "  $segs := function($w) {(\n"
    "    $p := $prior[workunitId = $w][0]._aggregate.stateId.last[0];\n"
    "    $ev := $append($p ? [{ \"s\": $p, \"t\": $d0 }] : [], [$rows[workunitId = $w].{ \"s\": stateId, \"t\": $toMillis(occurAt) }]);\n"
    "    [$map($ev, function($v, $i) {( $e := $i < $count($ev) - 1 ? $ev[$i + 1].t : $now;\n"
    "      { \"s\": $st($v.s).name, \"c\": $st($v.s).stateCategoryId, \"a\": ($v.t - $d0) / 86400000, \"b\": ($e - $d0) / 86400000, \"ms\": $e - $v.t } )})] )};\n"
    "  $ago := function($q, $k) { $exists($q) ? ( $m := $floor(($now - $toMillis($q.createdAt)) / 60000);\n"
    "    $k & \" call  ·  \" & ($m < 1 ? \"just now\" : $m < 60 ? $string($m) & \" min\" : $string($floor($m / 60)) & \" h \" & $string($m % 60) & \" min\") ) : \"\" };\n"
    "  $cards := [edges.node.( $n := name; $id := id; $sg := $segs($id);\n"
    "    $mine := $sort($r[source in [$n, $id]], function($a, $b) { $a.createdAt > $b.createdAt });\n"
    "    $merge([$, {\n"
    # A key that goes missing keeps its last value on a card, so a cleared call is null, never absent.
    + "".join("      \"call%d\": $exists($mine[%d]) ? $mine[%d] : null,\n" % (i + 1, i, i) for i in range(HOME_CALLS)) +
    # The banner's line is worked out here: a text transform on the card doesn't re-run when a call arrives.
    "".join("      \"call%dLine\": $ago($mine[%d], $mine[%d].type),\n" % (i + 1, i, i) for i in range(HOME_CALLS)) +
    "      \"callCount\": $count($mine),\n"
    "      \"tone\": $t(currentStateHistory.state.name),\n"
    "      \"goodToday\": $sum([0, $ph[workunitId = $id and scrap != true]._aggregate.quantity.sum]),\n"
    "      \"scrapToday\": $sum([0, $ph[workunitId = $id and scrap = true]._aggregate.quantity.sum]),\n"
    "      \"stopsToday\": $count($sg[c = \"Unplanned Downtime\" and a > 0]),\n"
    "      \"runMs\": $sum([0, $sg[c = \"Running\"].ms]), \"runNow\": $sg[-1].c = \"Running\",\n"
    "      \"timeline\": $sg, \"at\": $now, \"dayAt\": $d0 }]) )];\n"
    # The totals strip reads the same answer from the screen's context, so the two never disagree.
    "  $components.Screen.fn.setContextValue(\"home\", { \"at\": $now, \"day\": $day.format(\"YYYY-MM-DD\"),\n"
    "    \"total\": $count($cards), \"running\": $count($cards[tone = \"" + OK_GREEN + "\"]),\n"
    "    \"down\": $count($cards[tone = \"" + RED_HEX + "\"]),\n"
    "    \"other\": $count($cards[tone != \"" + OK_GREEN + "\" and tone != \"" + RED_HEX + "\"]),\n"
    "    \"good\": $sum([0, $cards.goodToday]), \"scrap\": $sum([0, $cards.scrapToday]),\n"
    "    \"calls\": $sum([0, $cards.callCount]) });\n"
    "  $cards )")
# Today's timeline as a picture: the day from midnight to midnight, each state in its color, a mark at now.
TIMELINE_BAR = (
    # The state still running reaches now by the browser's own clock, so the picture moves on without a query.
    "( $t := " + STATE_TONE + "; $n0 := ($millis() - $card.data.dayAt) / 86400000; $c0 := $count($card.data.timeline) - 1;\n"
    "  $g := $map($card.data.timeline, function($x, $i) { $i = $c0 ? $merge([$x, { \"b\": $n0 }]) : $x });\n"
    "  $f := function($x) { $string($round($x * 1000, 1)) };\n"
    "  $r := $join([$map($g, function($x) { \"<rect x='\" & $f($x.a) & \"' y='0' width='\" & $f($x.b - $x.a + 0.0008) & \"' height='10' fill='\" & $t($x.s) & \"'/>\" })], \"\");\n"
    "  $n := $card.data.dayAt ? \"<rect x='\" & $f($n0) & \"' y='0' width='2.5' height='10' fill='#E0E0E0'/>\" : \"\";\n"
    "  $svg := \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 10' preserveAspectRatio='none'>"
    "<rect width='1000' height='10' fill='#4A4A4A'/>\" & $r & $n & \"</svg>\";\n"
    "  { \"height\": \"12px\", \"borderRadius\": \"3px\", \"backgroundRepeat\": \"no-repeat\", \"backgroundSize\": \"100% 100%\",\n"
    "    \"backgroundImage\": \"url(\\\"data:image/svg+xml;charset=utf-8,\" & $encodeUrlComponent($svg) & \"\\\")\" } )")
HOME_BAND = ("( $t := " + STATE_TONE + "; $s := " + STATE_SOFT + "; $c := $t($card.data.currentStateHistory.state.name);\n"
             "  { \"background\": $s($c), \"borderTop\": \"4px solid \" & $c, \"borderBottom\": \"1px solid \" & $c, \"padding\": \"10px 16px 12px\",\n"
             "    \"boxSizing\": \"border-box\", \"gap\": \"2px\" } )")
# Cards are as tall as their content; the cards in a row stretch to the tallest, so a row stays level.
HOME_CARD = {"overflow": "hidden", "boxSizing": "border-box", "gap": "0px", "height": "100%"}
HOME = "$components.Screen.context.home"


def build_home(name, title, folder, purpose):
    # The cards' answer also fills the totals strip, through the Screen context; homeDay, below, asks again when that is
    # lost. The first load (autoLoad) has to stay: Cards that never loaded ignore fn.search().
    s = Screen(name, title)
    acts = header(s, title, purpose)
    # On paper, like every other input: Fuuz draws an input's label in a gray that reads 3.8:1 on the dark page.
    card(s, acts, "lineCard", width="auto", padding=8, gap="0px")
    form(s, "lineCard", "lineForm", "LineForm", "Workunit", auto=False, width="300px")
    select(s, "lineForm", "lineSel", "LineForm", "workcenter", "Line (all lines)", "Workcenter", "name", "300px")
    s.design["lineSel"]["props"]["padding"] = 0
    # Line totals, from the cards' own answer (Screen context), five to a row and folding on a phone.
    grid(s, "ROOT", "sumRow", 5, padding=0, min_cell="140px")  # two to a row on a phone
    n = f"$type({HOME}.%s) = \"number\""
    drawn_kpi(s, "sumRow", "sRun", "RUNNING",
        f"{n % 'running'} ? $string({HOME}.running) & \" of \" & $string({HOME}.total) : \"–\"", OK_GREEN)
    drawn_kpi(s, "sumRow", "sDown", "DOWN", f"{n % 'down'} ? $string({HOME}.down) : \"–\"", RED_HEX)
    drawn_kpi(s, "sumRow", "sOther", "IDLE OR WAITING", f"{n % 'other'} ? $string({HOME}.other) : \"–\"", AMBER_HEX)
    # Good count and yield on one line: from 10,000 up the count is shown in thousands so the tile never wraps.
    drawn_kpi(s, "sumRow", "sGood", "GOOD TODAY · YIELD",
        f"{n % 'good'} ? ({HOME}.good >= 10000 ? $formatNumber({HOME}.good / 1000, \"#,##0.#\") & \"k\" : "
        f"$formatNumber({HOME}.good, \"#,##0\")) & ({HOME}.good + {HOME}.scrap > 0 ? \" · \" & "
        f"$formatNumber(100 * {HOME}.good / ({HOME}.good + {HOME}.scrap), \"0.0\") & \"%\" : \"\") : \"–\"")
    drawn_kpi(s, "sumRow", "sReq", "CALLS FOR HELP", f"{n % 'calls'} ? $string({HOME}.calls) : \"–\"", AMBER_HEX)
    reload = "$components.MachineCards.fn.search()"
    s.add("ROOT", "machines", "Cards", "MachineCards", query={
        "api": "Application", "model": "Workunit", "query": None, "dataPath": "edges", "autoLoad": True,
        # Runs in the browser (remote false): a server-side transform can't reach the screen's context.
        "dataTransform": {"transform": HOME_DATA, "remote": False},
        # Once a burst has settled, and at most every 5 s: one change redraws the cards once, and equipment that flaps
        # between states doesn't keep them redrawing.
        "dataSubscription": subscription(WORKUNIT_TOPIC + ANDON_TOPIC, throttled("Home", reload, 5000, settle=1500)),
        "fields": ["id", "code", "name", "workcenter.name", "currentStateHistory.occurAt", "currentStateHistory.mode.name",
                   "currentStateHistory.state.name",
                   "productionSetupOutputs.edges.node.quantity", "productionSetupOutputs.edges.node.produced",
                   "productionSetupOutputs.edges.node.scrapped",
                   "productionSetupOutputs.edges.node.workOrderProcess.workOrder.number",
                   "productionSetupOutputs.edges.node.workOrderProcess.workOrder.product.name",
                   "productionSetupOperators.edges.node.employeeFullName"],
        "parameters": HOME_WU},
          # Four to a row on a desktop, two on a tablet, one on a phone.
          padding=0, margin=0, flexDirection="row", flexWrap=True, alignItems="stretch", justifyContent="flex-start",
          width=CARD_W4, height="auto", hidden=False, flexGrow=False, shadow=False, borderRadius=0, gap="16px")
    # Every running piece of equipment changes its count every few seconds, and a reload redraws all the cards: counts
    # reload them at most every 30 s, and only when a count has changed.
    s.extra_live.append(("HomeCounts", subscription(COUNT_TOPIC, throttled("HomeCounts", reload, 30000, late=0))))
    # Two reloads no record announces. Today's totals start again at midnight: reload once when the date changes. And
    # opened from another screen, such as a control panel, the page can answer its first query before its own context can
    # hold a value, which loses the totals: reload when they are still missing a second after the context works, then every four seconds, so a slow answer isn't asked for twice at once.
    # (A missing value compared with != is false in JSONata, so a missing key is tested with $exists or $not(... = ...).)
    box(s, "ROOT", "homeDay", padding=0, height="0px", flexGrow=False)
    st = T("( $c := $components.Screen.context; $d := $c.home.day; $now := $millis(); $asked := $lookup($c, \"homeAskedAt\");\n"
           "  $today := $moment().tz($metadata.settings.TimeZone).format(\"YYYY-MM-DD\");\n"
           "  $not($exists($d)) ? (\n"
           "    $not($exists($asked)) ? $components.Screen.fn.setContextValue(\"homeAskedAt\", $now) :\n"
           "    $now - $asked >= 1000 ? ( $components.Screen.fn.setContextValue(\"homeAskedAt\", $now + 3000); " + reload + " ) ) :\n"
           "  $d != $today and $not($lookup($c, \"homeDayAsked\") = $today) ? (\n"
           "    $components.Screen.fn.setContextValue(\"homeDayAsked\", $today); " + reload + " );\n"
           "  { \"height\": \"0px\", \"overflow\": \"hidden\" } )", "homeDayStyle")
    st["__refreshInterval"] = 1000
    st["__dynamicFields"] = {"payload": None, "context": []}
    s.design["homeDay"]["props"]["style"] = st

    box(s, "machines", "mc", "column", padding=0, gap="0px", width="100%", alignItems="stretch", justifyContent="flex-start",
        background="paper", shadow=True, borderRadius=8, flexWrap=False, flexGrow=True, style=HOME_CARD)
    # The band: name and line, then the state, large, on a tint of its color, and how long it has lasted.
    box(s, "mc", "mcBand", "column", padding=0, alignItems="stretch", flexWrap=False, style=T(HOME_BAND, "homeBand"))
    drawn_text(s, "mcBand", "mHead", HTML_LINE("$trim($substringBefore($card.data.name & \" (\", \" (\"))", 20, 500) + " & "
              + HTML_LINE("$card.data.code & ($card.data.workcenter.name ? \"  ·  \" & $card.data.workcenter.name : \"\")", 12) + " & "
              + HTML_LINE("$card.data.currentStateHistory.state.name ? $card.data.currentStateHistory.state.name : \"No state yet\"", 24, top=10) + " & "
              + HTML_LINE(HOME_SINCE, 14), 106, clock=60000)
    box(s, "mc", "mcBody", "column", padding=16, gap="14px", alignItems="stretch", flexWrap=False, flexGrow=True)
    # The order and how far along it is.
    box(s, "mcBody", "mcOrder", "column", padding=0, gap="6px", alignItems="stretch", flexWrap=False)
    # Past the order quantity the line says by how much, instead of a silent full bar.
    count = ("$o ? ($o.quantity > 0 and $o.produced > $o.quantity ? "
             "$formatNumber($o.produced, \"#,##0\") & \" good, \" & $formatNumber($o.produced - $o.quantity, \"#,##0\") & \" over the order\" : "
             "$formatNumber($o.produced, \"#,##0\") & \" of \" & $formatNumber($o.quantity, \"#,##0\") & \" good\") & \"  ·  \" & "
             "$formatNumber($o.scrapped, \"#,##0\") & \" scrap\" : \"Load one on its control panel\"")
    lets = f"$o := {CARD_PSO};"
    drawn_text(s, "mcOrder", "mOrder", HTML_LINE("\"ORDER\"", 12) + " & "
               + HTML_LINE("$o ? $o.workOrderProcess.workOrder.number & \"  ·  \" & $o.workOrderProcess.workOrder.product.name : \"No order loaded\"", 16),
               39, lets=lets)
    box(s, "mcOrder", "mOrderBar", "row", padding=0, style=T(
        "( " + lets + " $p := $o.quantity > 0 ? $min([100, $round(100 * $o.produced / $o.quantity)]) : 0;\n"
        "  { \"height\": \"8px\", \"flexShrink\": 0, \"borderRadius\": \"4px\", \"visibility\": $o ? \"visible\" : \"hidden\",\n"
        "    \"background\": \"linear-gradient(90deg, " + OK_GREEN + " \" & $p & \"%, #4A4A4A \" & $p & \"%)\" } )", "mOrderBar"))
    drawn_text(s, "mcOrder", "mOrderCount", HTML_LINE(count, 14), 20, lets=lets)
    # Today: the timeline, an axis under it, and today's numbers.
    box(s, "mcBody", "mcToday", "column", padding=0, gap="6px", alignItems="stretch", flexWrap=False)
    rich(s, "mcToday", "mcTodayTitle", [("TODAY", 12, ["BOLD"])])
    box(s, "mcToday", "mTimeline", "row", padding=0, style=dict(T(TIMELINE_BAR, "homeTimeline"), __refreshInterval=60000))
    box(s, "mcToday", "mAxis", "row", padding=0, flexWrap=False, justifyContent="space-between", gap="0px",
        style={"opacity": 0.8})  # the theme's own ink, a little fainter: a rich text color can't follow the theme
    for i, h in enumerate(("00:00", "06:00", "12:00", "18:00", "24:00")):
        rich(s, "mAxis", f"mAxis{i}", [(h, 11, [])], width="auto")
    stats = [("GOOD", "$formatNumber($card.data.goodToday, \"#,##0\")"), ("SCRAP", "$formatNumber($card.data.scrapToday, \"#,##0\")"),
             ("STOPS", "$string($card.data.stopsToday)"),
             ("RUNNING", "( $n := $millis(); $c := $card.data; $n > $c.dayAt ? $formatNumber(100 * ($c.runMs + ($c.runNow ? $n - $c.at : 0)) / ($n - $c.dayAt), \"0\") & \"%\" : \"0%\" )")]
    drawn_text(s, "mcBody", "mStats",
              "\"<div style='display:grid;grid-template-columns:repeat(4,auto);justify-content:space-between;gap:8px'>\" & "
              + " & ".join("\"<div>\" & " + HTML_LINE("\"" + label + "\"", 12) + " & " + HTML_LINE(expr, 16) + " & \"</div>\"" for label, expr in stats)
              + " & \"</div>\" & " + HTML_LINE("\"SIGNED IN\"", 12, top=14) + " & "
              + HTML_LINE("( $n := $card.data.productionSetupOperators.edges.node.employeeFullName; $count($n) > 0 ? $join($n, \", \") : \"Nobody\" )", 16),
               91, clock=60000)
    # Open calls for help, oldest first, each a banner with the responder's Clear. The box is two banners tall on
    # every card and scrolls past two, so every card keeps one height whatever is called.
    # No gap on the box: a hidden banner's element wrapper still takes a gap; each banner carries its own margin.
    box(s, "mcBody", "mcCalls", "column", padding=0, gap="0px", alignItems="stretch", flexWrap=False,
        style={"height": "88px", "minHeight": "88px", "overflowY": "auto", "overflowX": "hidden", "boxSizing": "border-box",
               "scrollbarWidth": "thin"})
    urgent = "[\"Maintenance\", \"Supervisor\"]"  # maintenance and supervisor calls show red, the rest amber
    for kind in ["Call%d" % (i + 1) for i in range(HOME_CALLS)]:
        key = kind[0].lower() + kind[1:]
        req = "$card.data." + key
        nid = "mc" + kind
        color = "\" & (" + req + ".type in " + urgent + " ? \"" + RED_HEX + "\" : \"" + AMBER_HEX + "\") & \""
        soft = "\" & (" + req + ".type in " + urgent + " ? \"#3D1513\" : \"#3A2E05\") & \""
        # The line is the banner's background: a DisplayText in a card keeps the value it mounted with (a call that
        # arrives later would show an empty banner), while a style transform follows the card's data.
        line_svg = ("\"<svg xmlns='http://www.w3.org/2000/svg' width='400' height='24'><text x='0' y='17' fill='" + color + "' "
                    "font-family='Roboto,Helvetica,Arial,sans-serif' font-size='14' font-weight='700'>\" & "
                    "$replace($replace($string($card.data." + key + "Line), \"&\", \"&amp;\"), \"<\", \"&lt;\") & \"</text></svg>\"")
        box(s, "mcCalls", nid, "row", padding=0, flexWrap=False, justifyContent="flex-end", alignItems="center", gap="12px",
            style=T("{ \"display\": " + req + " ? \"flex\" : \"none\", \"backgroundColor\": \"" + soft + "\", "
                    "\"border\": \"1px solid " + color + "\", \"borderRadius\": \"8px\", \"padding\": \"0 5px 0 12px\", \"height\": \"40px\", \"marginBottom\": \"8px\", \"flexShrink\": 0, \"boxSizing\": \"border-box\",\n"
                    "  \"backgroundImage\": \"url(\\\"data:image/svg+xml;charset=utf-8,\" & $encodeUrlComponent(" + line_svg + ") & \"\\\")\",\n"
                    "  \"backgroundRepeat\": \"no-repeat\", \"backgroundPosition\": \"12px center\" }", nid + "Style"))
        button(s, nid, nid + "Clear", kind + "ClearButton", "Clear", [
            {"type": "transformation", "transformation": (
                "(\n  $query({ \"statement\": \"mutation ($p: [AndonRequestDeletePayloadInput!]!) { deleteAndonRequest(payload: $p) { id } }\",\n"
                "           \"variables\": { \"p\": [{ \"where\": { \"id\": " + req + ".id } }] } });\n"
                "  $wait(300);\n  " + reload + "\n)")}],
            color="secondary", height="30px")
    box(s, "mcBody", "mcGrow", "column", padding=0, flexGrow=True)  # pushes the button to the foot of the card
    box(s, "mcBody", "mcActs", padding=0, flexWrap=False)
    button(s, "mcActs", "openPanel", "OpenPanelButton", "Open control panel",
           nav("\"/mesDevCourse/controlPanel/\" & $card.data.id"), width="100%", height="40px")
    s.save(folder)
    return s


HOME_PURPOSE = "Every piece of equipment on the line, live. Clear a call for help once it's handled, or open a control panel to run the equipment."
build_home("ProductionHome", "Production Home", "solution/screens", HOME_PURPOSE)


# ------------------------------------------------------------------ Work Units (MES Core Workunit, read view)
# MES Core's Workunit Management is an admin grid of every field, empty until Search. The course page answers the
# questions a developer asks about a machine: what state is it in, how is it set up, where does its data come from,
# and which states can it report. Editing stays in MES Core (the "Edit in MES Core" button).
s = Screen("WorkUnits", "Work Units", page_load=None)
header(s, "Work units", "All the equipment on the line: what it's doing, how it's set up, and where its data comes from. "
       "Pick one for the details; edit it in MES Core.")
# The picked machine lives in the screen's context: View loads it there and every detail reads it, so picking a
# machine changes the details in place (a Form or Table doesn't query again when a $components value it reads
# changes, and the details show nothing, rather than placeholders, until the machine has loaded).
WD = "$components.Screen.context.wu"


def load_wu(id_expr):
    """JSONata that loads one machine (the first by code when id_expr is empty) into the screen context."""
    return ("(\n  $id := " + id_expr + ";\n"
            "  $r := $query({ \"statement\": \"query ($w: WorkunitWhereInput, $id: String) { workunit(where: $w, first: 50) { edges { node { id code name unitPerCycle idealDuration workcenter { name } currentStateHistory { occurAt state { name } mode { name } } scheduleGroup { id name schedules(first: 50) { edges { node { scheduleEvents(first: 20) { edges { node { id rrule duration } } } } } } } productionStateList { name } idleStateList { name } maintenanceStateList { name } changeoverStateList { name } disabledStateList { name } otherStateList { name } workunitDevices { edges { node { primary device { name deviceDriver { name } } } } } } } } edgeMachine(where: { id: { _eq: $id } }) { edges { node { edgePath integrationProfile } } } }\",\n"
            "    \"variables\": { \"w\": $id ? { \"id\": { \"_eq\": $id } } : { \"active\": { \"_eq\": true } }, \"id\": $id ? $id : \"-\" } });\n"
            "  $d := $r.data ? $r.data : $r;\n"
            "  $w := $sort($d.workunit.edges.node, function($a, $b) { $a.code > $b.code })[0];\n"
            "  $e := $id ? $d.edgeMachine.edges[0].node : $query({ \"statement\": \"query ($id: String) { edgeMachine(where: { id: { _eq: $id } }) "
            "{ edges { node { edgePath integrationProfile } } } }\", \"variables\": { \"id\": $w.id } }).edgeMachine.edges[0].node;\n"
            "  $components.Screen.fn.setContextValue(\"wu\", $merge([$w, { \"edge\": $e ? $e : null }]));\n"
            "  $wait(300);\n  $components.StateTable.fn.search()\n)")


s.design["ROOT"]["props"]["pageLoadAction"] = load_wu("$metadata.urlParameters.id")
# Both cards fill the page on a desktop and stack on a tablet or phone; the row keeps them the same height.
FULL = "max(480px, min(calc(100vh - 202px), calc((100vw - 1100px) * 999)))"
grid(s, "ROOT", "wuRow", 2, padding=0, min_cell="min(100%, 440px)", alignItems="stretch")
# 480px shows all of Line 1 (six rows) on a phone too, where the list sits above the details.
card(s, "wuRow", "wuListCard", style={"minHeight": FULL})
section(s, "wuListCard", "wuListTitle", "Equipment", "Live state from MES Core. Press the eye on a row to see its setup.")
table(s, "wuListCard", "wuTable", "WorkunitTable", "Workunit", live=True, sort=("code", "asc"))
# The eye comes first, so a phone reaches it without scrolling the table sideways.
action_col(s, "wuTable", "wuView", "View", [{"title": "Show this equipment", "icon": "eye", "action": [
    {"type": "transformation", "transformation": load_wu("$$.rowData.id")}]}], width=64)
col(s, "wuTable", "wuCode", "code", "Code", width=64)
# State before Name, so a phone shows it without scrolling sideways.
col(s, "wuTable", "wuState", "currentStateHistory.state.name", "State", width=136, flex=1,
    style="( $t := " + STATE_TONE + "; { \"color\": $t(data.currentStateHistory.state.name), \"fontWeight\": 700 } )")
col(s, "wuTable", "wuName", "name", "Name", width=130, flex=2,
    data="$trim($substringBefore(data.name & \" (\", \" (\"))", fields=["name"])
col(s, "wuTable", "wuLine", "workcenter.name", "Line", width=72)
def shifts_planned(group):
    """JSONata: true when a schedule group plans shifts. False means planned 24/7: a group with no shifts, or MES Core's
    Default group for as long as its shift really runs around the clock, every day. Edited, Default is a plan like any other."""
    events = group + ".schedules.edges.node.scheduleEvents.edges.node"
    return ("( $e := [" + events + "]; $count($e) > 0 and $not(" + group + ".id = \"default\" and $count($e[\n"
            "  duration in [\"PT24H\", \"P1D\"] and $not($contains(rrule, /UNTIL=|COUNT=|INTERVAL=([2-9]|1[0-9])/)) and\n"
            "  ($contains(rrule, \"BYDAY=\") ? $count($split($match(rrule, /BYDAY=([A-Z,]+)/).groups[0], \",\")) = 7 : $contains(rrule, \"FREQ=DAILY\"))\n"
            "]) > 0) )")


ROW_PLANNED = shifts_planned("data.scheduleGroup")
col(s, "wuTable", "wuCal", "scheduleGroup.name", "Schedule", width=110,
    data=ROW_PLANNED + " ? data.scheduleGroup.name : \"24/7\"",
    fields=["scheduleGroup.id", "scheduleGroup.name", "scheduleGroup.schedules.edges.node.scheduleEvents.edges.node.id",
            "scheduleGroup.schedules.edges.node.scheduleEvents.edges.node.rrule", "scheduleGroup.schedules.edges.node.scheduleEvents.edges.node.duration"],
    style=ROW_PLANNED + " ? {} : { \"color\": \"" + AMBER_HEX + "\", \"fontWeight\": 500 }")
# A state change on the line refreshes the list and the machine on show.
s.design["wuTable"]["props"]["query"]["dataSubscription"]["valueTransform"] = (
    throttled("Wu", "$components.WorkunitTable.fn.search(); " + load_wu(WD + ".id")))

card(s, "wuRow", "wuDetailCard", style={"minHeight": FULL})
form(s, "wuDetailCard", "wuDetail", "WorkunitDetail", "Workunit", auto=False)
box(s, "wuDetail", "wdTop", padding=0, flexWrap=True, justifyContent="space-between", alignItems="flex-start", gap="12px")
box(s, "wdTop", "wdId", "column", padding=0, gap="0px", width="auto", alignItems="stretch")
display(s, "wdId", "wdName", "WorkunitDetail", "", "$trim($substringBefore(" + WD + ".name & \" (\", \" (\"))",
        path="nameText", font="h5")
display(s, "wdId", "wdSub", "WorkunitDetail", "",
        WD + ".code ? " + WD + ".code & \"  ·  \" & " + WD + ".workcenter.name & ($contains(" + WD + ".name, \"(\") ? "
        "\"  ·  \" & $substringBefore($substringAfter(" + WD + ".name, \"(\"), \")\") : \"\") : \"Pick equipment from the list\"",
        path="subText", font="body2")
for nid in ("wdName", "wdSub"):
    s.design[nid]["props"].update(padding=0)
s.design["wdSub"]["props"].update(style={"color": SUB})
box(s, "wdTop", "wdActs", padding=0, flexWrap=True, width="auto", gap="8px")
button(s, "wdActs", "wdEdit", "EditInCoreButton", "Edit in MES Core",
       nav("\"/resourceManagement/workunits/workunitManagement\""), color="secondary", disabled=f"$not({WD}.id)")
button(s, "wdActs", "wdPanel", "OpenPanelButton", "Open control panel",
       nav(f"\"{MOD}/controlPanel/\" & {WD}.id"), disabled=f"$not({WD}.id)")
# The state, as on Production Home
WD_PILL = HOME_PILL.replace("$card.data", WD)
box(s, "wuDetail", "wdPill", "column", padding=0, gap="2px", alignItems="stretch", style=T(WD_PILL, "wdPill"))
display(s, "wdPill", "wdState", "WorkunitDetail", "",
        f"$not({WD}.id) ? \"–\" : {WD}.currentStateHistory.state.name ? {WD}.currentStateHistory.state.name : \"No state yet\"", path="stateText", font="h4")
display(s, "wdPill", "wdSince", "WorkunitDetail", "", SINCE.replace("$card.data", WD), path="sinceText", font="body2")
for nid in ("wdState", "wdSince"):
    s.design[nid]["props"].update(padding=0)
# Setup in three tiles, then the edge link and the state lists


def tile(parent, nid, label, expr, path):
    box(s, parent, nid + "Box", "column", padding=12, gap="0px", alignItems="stretch",
        style={"background": "#2b2b2b", "borderRadius": "6px"})
    display(s, nid + "Box", nid, "WorkunitDetail", label, expr, path=path, font="h6")
    s.design[nid]["props"].update(padding=0, labelFontSize="caption")


SECS = f"$number($replace($replace({WD}.idealDuration, \"PT\", \"\"), \"S\", \"\"))"
grid(s, "wuDetail", "wdSetup", 2, padding=0, min_cell="150px", gap="12px")
tile("wdSetup", "wdCycle", "IDEAL CYCLE", f"{WD}.idealDuration ? $string({SECS}) & \" s\" : \"Not set\"", "cycleText")
tile("wdSetup", "wdRate", "IDEAL RATE",
     f"{WD}.idealDuration and {SECS} > 0 ? $formatNumber($floor(3600 / {SECS} * ({WD}.unitPerCycle ? {WD}.unitPerCycle : 1)), \"#,##0\") & \" / h\" : \"Not set\"",
     "rateText")
tile("wdSetup", "wdUnits", "UNITS PER CYCLE", f"$string({WD}.unitPerCycle ? {WD}.unitPerCycle : 1)", "unitsText")
# Planned 24/7 means OEE counts every hour. That is easy to miss in setup, so it shows in amber.
WD_PLANNED = shifts_planned(WD + ".scheduleGroup")
tile("wdSetup", "wdCal", "SCHEDULE GROUP", WD_PLANNED + " ? " + WD + ".scheduleGroup.name : " + WD + ".scheduleGroup.name & \": planned 24/7\"", "calendarText")
s.design["wdCalBox"]["props"]["style"] = T(
    "{ \"background\": \"#2b2b2b\", \"borderRadius\": \"6px\", \"border\": " + WD_PLANNED + " ? \"1px solid transparent\" : \"1px solid "
    + AMBER_HEX + "\" }")  # no cache key: with one, the tile kept the other theme's color
box(s, "wuDetail", "wdFacts", "column", padding=0, gap="16px", alignItems="stretch")
box(s, "wdFacts", "wdEdgeBox", "column", padding=0, gap="6px", alignItems="stretch")
section(s, "wdEdgeBox", "wdEdgeTitle", "Edge")
display(s, "wdEdgeBox", "wdEdgePath", "WorkunitDetail", "TOPIC PATH",
        f"{WD}.edge.edgePath ? {WD}.edge.edgePath : \"Not on the edge yet (Lab 5)\"", path="edgePathText", font="subtitle1")
display(s, "wdEdgeBox", "wdProfile", "WorkunitDetail", "INTEGRATION",
        f"( $p := {WD}.edge.integrationProfile; $p = \"MAPPED\" ? \"Mapped from the equipment's own tags\" : "
        "$p ? \"Line standard, published as is\" : \"None\" )", path="profileText", font="subtitle1")
display(s, "wdEdgeBox", "wdDevice", "WorkunitDetail", "DEVICE",
        f"( $d := {WD}.workunitDevices.edges.node; $p := $d[primary = true][0]; $x := $p ? $p : $d[0];\n"
        "  $x ? $x.device.name & ($x.device.deviceDriver.name ? \"  ·  \" & $x.device.deviceDriver.name : \"\") : \"No device linked\" )",
        path="deviceText", font="subtitle1")
box(s, "wdFacts", "wdListsBox", "column", padding=0, gap="6px", alignItems="stretch")
section(s, "wdListsBox", "wdListsTitle", "State lists by mode")
grid(s, "wdListsBox", "wdLists", 3, padding=0, min_cell="160px", gap="12px 16px", alignItems="start")
for mode, key in [("Production", "production"), ("Idle", "idle"), ("Maintenance", "maintenance"),
                  ("Changeover", "changeover"), ("Disabled", "disabled"), ("Other", "other")]:
    display(s, "wdLists", "wdL" + key, "WorkunitDetail", mode.upper(),
            f"{WD}.{key}StateList.name ? {WD}.{key}StateList.name : \"None\"", path=key + "ListText", font="subtitle1")
    s.design["wdL" + key]["props"].update(padding=0, labelFontSize="caption")
for nid in ("wdEdgePath", "wdProfile", "wdDevice"):
    s.design[nid]["props"].update(padding=0, labelFontSize="caption")
# The states the machine can report while producing, with the fault code each one answers to (Lab 7)
section(s, "wuDetailCard", "wdStatesTitle", "Production states",
        "What the equipment can report while it runs, and the PLC fault code that sets each one.")
table(s, "wuDetailCard", "wdStates", "StateTable", "StateListState", sort=("order", "asc"), height="340px",
      parameters="{ \"filter\": { \"id\": { \"_eq\": \"-1\" } } }")
# The rows come from the transform: the picked machine's production list; on the first load, before the context
# is set, the route's machine or the first machine by code.
s.design["wdStates"]["props"]["query"]["dataTransform"] = {"transform": (
    "( $q := $query({ \"statement\": \"query { workunit(where: { active: { _eq: true } }, first: 50) { edges { node { id code } } } }\" });\n"
    "  $id := " + WD + ".id ? " + WD + ".id : $metadata.urlParameters.id ? $metadata.urlParameters.id :\n"
    "    $sort(($q.data ? $q.data : $q).workunit.edges.node, function($a, $b) { $a.code > $b.code })[0].id;\n  $id ? \n"
    "  $query({ \"statement\": \"query ($id: String) { stateListState(where: { stateList: { productionWorkunits: "
    "{ _some: { id: { _eq: $id } } } } }, first: 200) { edges { node { id order plcCode state { name stateCategory { name } } } } } }\",\n"
    "    \"variables\": { \"id\": $id } }).stateListState.edges.node^(order) : [] )"), "remote": True}
for nid in ("wdTop", "wdPill", "wdSetup", "wdFacts"):  # nothing shows until the machine has loaded
    s.design[nid]["props"]["hidden"] = T(f"$not({WD}.id)", nid + "Hidden")
col(s, "wdStates", "wsOrder", "order", "#", width=60)
col(s, "wdStates", "wsName", "state.name", "State", width=200, flex=2,
    style="( $t := " + STATE_TONE + "; { \"color\": $t(data.state.name), \"fontWeight\": 700 } )")
col(s, "wdStates", "wsCat", "state.stateCategory.name", "Category", width=180, flex=1)
col(s, "wdStates", "wsCode", "plcCode", "PLC code", width=110)
s.save("solution/screens")

# ------------------------------------------------------------------ Andon (Lab 12, on MES Core)
AN = "mesDevCourseCoreAndonActions"
WU = "$metadata.urlParameters.workunitId"
OPEN = "\"status\": { \"_in\": [\"OPEN\", \"ACKNOWLEDGED\"] }"
# Stack light colors drawn in the kit's dark-theme status colors (a blue light, if a reason has one, shows grey).
LIGHTS = ("{ \"RED\": \"" + RED_HEX + "\", \"AMBER\": \"" + AMBER_HEX + "\", \"BLUE\": \"" + NEUTRAL_HEX + "\", "
          "\"GREEN\": \"" + OK_GREEN + "\", \"WHITE\": \"" + NEUTRAL_HEX + "\" }")

# Operator side: a widget screen (isWidget) with the call button. Embed it in the MES Core Control Panel with a
# Screen Widget whose screenParams are { "workunitId": $metadata.urlParameters.id }, so the operator never leaves
# the station. The widget reads its parameter as $metadata.urlParameters.workunitId.
s = Screen("AndonCallButton", "Andon Call", widget=True)
# Embedded in the control panel's Andon sheet, under its title: no page padding and no title of its own.
s.design["ROOT"]["props"].update(padding=0)
# This station's open calls, live: a tile is lit while its reason has one.
form(s, "ROOT", "stationCalls", "StationCalls", "AndonCall", live=WU,
     fields=["id", "status", "andonReasonId"],
     parameters="{\n  \"filter\": { \"workunitId\": { \"_eq\": $coalesce([" + WU + ", \"-1\"]) }, " + OPEN + " },\n  \"first\": 50\n}")
s.design["stationCalls"]["props"]["query"].update(dataPath="edges", dataTransform={
    "transform": "{ \"open\": [edges.node] }", "remote": True})
# One big tile per andon reason, most urgent first. Tap to call; a called tile shows whether a responder is on the
# way, and a second tap clears the call (resolved by the operator).
CALL = "$components.StationCalls.data.open[andonReasonId = $card.data.id][0]"
s.add("ROOT", "reasonTiles", "Cards", "ReasonTiles", query={
    "api": "Application", "model": "AndonReason", "query": None, "dataPath": "edges", "autoLoad": True,
    "dataTransform": {"transform": "[edges.node]^(customData.priority)", "remote": True},
    "dataSubscription": {"enabled": False}, "fields": ["id", "code", "name", "customData"],
    "parameters": "{ \"filter\": { \"active\": { \"_eq\": true } }, \"first\": 20 }"},
    blockNavigationWhenDirty=False, padding=0, margin=0, flexDirection="row", flexWrap=True,
    alignItems="stretch", justifyContent="flex-start", height="auto", hidden=False,
    width="calc(50% - 8px)", flexGrow=False, shadow=False, borderRadius=0, gap="16px")
s.add("reasonTiles", "reasonTile", "ActionButton", "ReasonTile", margin=0, buttonColor="primary",
      customButtonColor=T("( $c := " + CALL + "; $c.status = \"ACKNOWLEDGED\" ? \"" + OK_GREEN + "\" : $exists($c) ? \"#FFD04D\" : \"#3A3A3A\" )"),
      customTextSize=20, icon={"icon": None, "color": None, "variant": None, "size": None},
      width="100%", height="104px", disabled=False, hidden=False, useIconButton=False, disableHover=False,
      disableRipple=False, title="Andon reason",
      text=T("( $c := " + CALL + "; $n := $uppercase($card.data.name);\n"
             "  $c.status = \"ACKNOWLEDGED\" ? $n & \" · ON THE WAY\" : $exists($c) ? $n & \" · CALLED\" : $n )"),
      action=[{"type": "flow", "flowId": AN, "transforms": {"pre": (
          "( $c := " + CALL + ";\n  $exists($c)\n"
          "    ? { \"ACTION\": \"resolve\", \"andonCallId\": $c.id, \"resolutionNote\": \"Cleared at the station\", \"userId\": $metadata.user.id }\n"
          "    : { \"ACTION\": \"raise\", \"workunitId\": " + WU + ", \"andonReasonId\": $card.data.id, \"userId\": $metadata.user.id } )")}},
          {"type": "transformation", "transformation": "$components.StationCalls.fn.loadData()"}])
s.save("solution/core-extension/screens")

# Supervisor and responder side: every open call as a card colored by its andon light, oldest first, with the
# response buttons on the card. Calls are raised from the operator station, not here.
SEL = "$card.data"
# The notification email links here with ?parameters.callId=<call id>: the board then opens on Respond with that call.
LINKED = "$exists($metadata.urlParameters.callId)"
CALL_FILTER = ("$merge([{ " + OPEN + " }, " + LINKED + " ? { \"id\": { \"_eq\": $metadata.urlParameters.callId } } : {}])")
s = Screen("AndonBoard", "Andon", page_load=LINKED + " ? $components.ViewTabs.fn.setTab(1)")
s.design["ROOT"]["props"].update(padding=12, gap="0px")
DASH, NATIVE = tabs(s, "ROOT", "views", "ViewTabs", ["Wallboard", "Respond"])
s.design[NATIVE]["props"].update(padding=16)
s.design[DASH]["props"].update(padding=14)  # + the page's 2px body padding = the native tab's 16px
acts = header(s, "Andon", "Open calls from the line, oldest first. Acknowledge to say you're on the way, resolve when it's fixed.", parent=NATIVE)
button(s, acts, "refresh", "RefreshButton", "Refresh",
       [{"type": "transformation", "transformation": "(\n  $components.AndonCards.fn.search();\n  $components.AndonSummary.fn.loadData();\n  $components.OpenCallCount.fn.loadData()\n)"}],
       color="primary", icon="arrows-rotate")
button(s, acts, "showAll", "ShowAllButton", "Show all calls",
       [{"type": "transformation", "transformation": (
           # Opening the same screen without the parameter keeps the data it has, so load it again.
           "(\n  $navigateTo(\"/screen/andonBoard\");\n  $wait(500);\n  $components.AndonCards.fn.search();\n"
           "  $components.OpenCallCount.fn.loadData()\n)")}])
s.design["showAll"]["props"]["hidden"] = T("$not(" + LINKED + ")", "showAllHidden")
# Counts across the top
form(s, NATIVE, "summary", "AndonSummary", "AndonCall", live=True,
     fields=["id", "status", "raisedAt", "andonReason.customData"],
     parameters="{\n  \"filter\": { " + OPEN + " },\n  \"first\": 500\n}")
s.design["summary"]["props"]["query"].update(dataPath="edges", dataTransform={
    "transform": ("( $n := edges.node;\n  { \"open\": $count($n[status = \"OPEN\"]), \"ack\": $count($n[status = \"ACKNOWLEDGED\"]),\n"
                  "    \"late\": $count($n[status = \"OPEN\" and ($toMillis($now()) - $toMillis(raisedAt)) / 1000 > "
                  "(andonReason.customData.responseTargetSeconds ? andonReason.customData.responseTargetSeconds : 600)]) } )"),
    "remote": True})
grid(s, "summary", "sumRow", 3, padding=0, min_cell="200px")
kpi(s, "sumRow", "sOpen", "AndonSummary", "WAITING FOR A RESPONDER", "$exists(data.open) ? $string(data.open) : \"–\"", "openText", RED_HEX)
kpi(s, "sumRow", "sAck", "AndonSummary", "RESPONDER ON THE WAY", "$exists(data.ack) ? $string(data.ack) : \"–\"", "ackText", AMBER_HEX)
kpi(s, "sumRow", "sLate", "AndonSummary", "PAST RESPONSE TARGET", "$exists(data.late) ? $string(data.late) : \"–\"", "lateText")
card(s, NATIVE, "openCard", flexGrow=True, style={"minHeight": "220px"})
section(s, "openCard", "openTitle", "Open calls", "Calls raised with Lab 12's Andon Call button show here.")
# The empty-state line reads its own count: a display must sit inside the form it reads, or the screen fails.
form(s, "openCard", "openCount", "OpenCallCount", "AndonCall", fields=["id"],
     parameters="{\n  \"filter\": " + CALL_FILTER + ",\n  \"first\": 500\n}")
s.design["openCount"]["props"]["query"].update(dataPath="edges", dataTransform={
    "transform": "{ \"n\": $count(edges.node) }", "remote": True})
display(s, "openCount", "noCalls", "OpenCallCount", "",
        "$exists(data.n) and data.n = 0 ? (" + LINKED + " ? \"This call is already resolved.\" : "
        "\"No open calls. All the equipment on the line is running without a call for help.\") : \"\"",
        path="noCallsText", font="body1")
s.add("openCard", "calls", "Cards", "AndonCards", query={
    "api": "Application", "model": "AndonCall", "query": None, "dataPath": "edges", "autoLoad": True,
    "dataTransform": {"transform": None, "remote": True}, "dataSubscription": live_sub("AndonCall", "AndonCards"),
    "fields": ["id", "number", "status", "comment", "raisedAt", "workunit.code", "workunit.name", "andonReason.name",
               "andonReason.customData"],
    "parameters": "{\n  \"filter\": " + CALL_FILTER + ",\n  \"orderBy\": [{ \"field\": \"raisedAt\", \"direction\": \"asc\" }]\n}"},
      blockNavigationWhenDirty=False, padding=0, margin=0, flexDirection="row", flexWrap=True, alignItems="stretch",
      justifyContent="flex-start", width=CARD_W3, height="auto", hidden=False, flexGrow=False,
      shadow=False, borderRadius=0, gap="16px")
CALL_STYLE = ("( $c := $lookup(" + LIGHTS + ", $card.data.andonReason.customData.lightColor);\n"
              "  { \"borderLeft\": \"10px solid \" & ($c ? $c : \"#9e9e9e\"), \"borderRadius\": \"10px\",\n"
              "    \"boxShadow\": \"0 2px 8px rgba(0,0,0,0.35)\" } )")
card(s, "calls", "call", padding=16, gap="2px", width="100%", style=T(CALL_STYLE, "callStyle"))
# Drawn, not DisplayText fields: see drawn_text(). A comment takes up to three lines; it has no box without one.
drawn_text(s, "call", "cText", HTML_LINE("$card.data.andonReason.name & \"  ·  \" & $card.data.workunit.name", 20, 500) + " & "
           + HTML_LINE("\"Call \" & $string($card.data.number) & \", raised \" & ( $m := $floor(($toMillis($now()) - "
                       "$toMillis($card.data.raisedAt)) / 60000); $m < 1 ? \"just now\" : $string($m) & \" min ago\" ) & "
                       "($card.data.status = \"ACKNOWLEDGED\" ? \"  ·  responder on the way\" : \"\")", 14, top=4),
           52, clock=60000)
drawn_text(s, "call", "cNote", "\"<div style='font-size:16px;line-height:21px;overflow:hidden;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3'>\" & $n & \"</div>\"",
           "$n ? $string(21 * $min([3, $ceil($length($n) / 38)])) & \"px\" : \"0px\"",
           lets="$n := $card.data.comment ? $replace($replace(\"“\" & $card.data.comment & \"”\", \"&\", \"&amp;\"), \"<\", \"&lt;\") : \"\";")
box(s, "call", "callActs", padding=0, flexWrap=False, justifyContent="flex-end")
button(s, "callActs", "ackBtn", "AckButton", "Acknowledge",
       call_flow(AN, "{ \"ACTION\": \"acknowledge\", \"andonCallId\": " + SEL + ".id, \"userId\": $metadata.user.id }",
                 "$components.AndonCards.fn.search();\n$components.AndonSummary.fn.loadData();\n$components.OpenCallCount.fn.loadData()"),
       disabled=f"{SEL}.status != \"OPEN\"", color="amber", icon="person-running")
button(s, "callActs", "resolveBtn", "ResolveButton", "Resolve",
       [{"type": "form", "title": "What was done?", "fields": [
           {"label": "What was done", "dataPath": "resolutionNote", "field": "resolutionNote", "element": "TextInput",
            "type": "text", "uniqueValidationEnabled": False, "validation": {"required": True}, "description": ""}],
         "submitIcon": "check"}] +
       call_flow(AN, ("{ \"ACTION\": \"resolve\", \"andonCallId\": " + SEL + ".id, "
                      "\"resolutionNote\": data.resolutionNote, \"userId\": $metadata.user.id }"),
                 "$components.AndonCards.fn.search();\n$components.AndonSummary.fn.loadData();\n$components.OpenCallCount.fn.loadData()"),
       color="green", icon="check")
# White on Fuuz's own green reads 3.3:1; this darker green reads 5.1:1 on both themes.
s.design["resolveBtn"]["props"].update(buttonColor="primary", customButtonColor="#2E7D32")
# The wallboard: live timers on every open call, response and fix times, calls by reason and a 24-hour
# timeline (tools/dashboards/andon.html). It redraws when the live summary on the Respond tab changes.
ANDON_Q = """query ($since: DateTime) {
  open: andonCall(where: { status: { _in: ["OPEN", "ACKNOWLEDGED"] } }, first: 200) {
    edges { node { id number status raisedAt acknowledgedAt comment workunit { code name } andonReason { name customData } } } }
  today: andonCall(where: { raisedAt: { _gte: $since } }, first: 1000) {
    edges { node { id number status raisedAt acknowledgedAt resolvedAt workunit { code name } andonReason { name customData } } } }
}"""
dashboard(s, DASH, "board", "andon", ANDON_Q, "{ \"since\": $fromMillis($toMillis($now()) - 24 * 3600000) }",
          trigger="AndonSummary", fit=(690, 1000, 1240))
s.save("solution/core-extension/screens")

# ------------------------------------------------------------------ Scrap Pareto (Lab 12b, on MES Core)
# Scrap is MES Core ProductionHistory with scrap = true, grouped by ScrapReason, for one Workcenter (line). The
# Show button runs the flow and keeps its answer in Screen context; the chart is SVG drawn from it.
# Opened from inside the app, a page runs its load action before its Screen context can hold a value: wait for it.
s = Screen("ScrapPareto", "Scrap Pareto", page_load="( $wait(600); $components.ShowButton.fn.execute() )")
acts = header(s, "Scrap by reason", "Fix the biggest bar first: the line shows how much of the scrap the top reasons explain.")
card(s, "ROOT", "filterCard", padding=12)
form(s, "filterCard", "filterForm", "ParetoFilter", "ProductionHistory", auto=False)
# The dates, the line and Show, four to a row on a desktop, folding onto more rows on a tablet or phone. Each
# label says only what the field is; the hint under the row says what an empty field means.
grid(s, "filterForm", "fRow", 4, min_cell="220px", padding=0, alignItems="end", gap="0px 16px")
field(s, "fRow", "fFrom", "DateTimeInput", "ParetoFilter", "from", "From")
field(s, "fRow", "fTo", "DateTimeInput", "ParetoFilter", "to", "To")
select(s, "fRow", "fLine", "ParetoFilter", "workcenter", "Line", "Workcenter", "name")
box(s, "fRow", "fGo", padding=0, flexWrap=False, justifyContent="flex-end", style={"paddingBottom": "4px"})
button(s, "fGo", "run", "ShowButton", "Show",
       [{"type": "transformation", "transformation": (
           "(\n  $q := $components.ParetoFilter.data;\n"
           "  /* $executeFlow returns the flow's response: { total, bars } */\n"
           "  $r := $executeFlow(\"mesDevCourseCoreScrapPareto\", { \"variables\": {\n"
           "    \"from\": $q.from, \"to\": $q.to, \"workcenterId\": $q.workcenter.id } });\n"
           "  $components.Screen.fn.setContextValue(\"pareto\", $exists($r.total) ? $r : $r.data)\n)")}],
       icon="chart-column")
rich(s, "filterCard", "fHint", [("Leave the dates empty for the last 7 days, and the line empty for every line.", 13, [])])
P = "$components.Screen.context.pareto"
form(s, "ROOT", "kpis", "ParetoKpis", "ProductionHistory", auto=False)
grid(s, "kpis", "kpiRow", 3, padding=0, min_cell="200px")
kpi(s, "kpiRow", "kTotal", "ParetoKpis", "SCRAPPED UNITS", f"$exists({P}.total) ? $formatNumber({P}.total, \"#,##0\") : \"-\"",
    "totalText")
kpi(s, "kpiRow", "kTop", "ParetoKpis", "TOP REASON", f"$count({P}.bars) > 0 ? {P}.bars[0].reason : \"-\"", "topText")
kpi(s, "kpiRow", "kShare", "ParetoKpis", "TOP REASON'S SHARE",
    f"$count({P}.bars) > 0 ? $string($round({P}.bars[0].pct * 100)) & \"%\" : \"-\"", "shareText")
card(s, "ROOT", "chartCard", flexGrow=True, padding=16)
section(s, "chartCard", "chartTitle", "Pareto", "Bars are units scrapped per reason. The line is the running share of all scrap.")
svg(s, "chartCard", "chart", (
    "(\n  $b := " + P + ".bars[[0..7]];\n  $n := $count($b);\n"
    "  $steps := [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000, 25000, 50000, 100000];\n"
    "  $top := $n > 0 ? 4 * $steps[$ * 4 >= $max($b.qty)][0] : 4;\n"
    "  $bw := $n > 0 ? 860 / $n : 860; $w := $min([$bw * 0.7, 110]);\n"
    "  $y := function($v) { 300 - 270 * $v };\n"
    "  $pts := $join($map($b, function($p, $i) { $string(80 + $i * $bw + $bw / 2) & \",\" & $string($y($p.cumPct)) }), \" \");\n"
    "  \"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 350' width='100%' height='100%' font-family='Roboto,sans-serif'>\" &\n"
    "  $join([0, 0.25, 0.5, 0.75, 1].(\"<line x1='70' x2='950' y1='\" & $y($) & \"' y2='\" & $y($) & \"' stroke='" + GRID + "' stroke-width='0.5'/>\" &\n"
    "    \"<text x='960' y='\" & ($y($) + 4) & \"' font-size='12' fill='" + SUB + "'>\" & $string($ * 100) & \"%</text>\" &\n"
    "    \"<text x='60' y='\" & ($y($) + 4) & \"' text-anchor='end' font-size='12' fill='" + SUB + "'>\" & $string($round($ * $top)) & \"</text>\")) &\n"
    "  ($n = 0 ? \"<text x='510' y='160' text-anchor='middle' font-size='16' fill='" + SUB + "'>No scrap in this range. "
    "Widen the dates or pick another line.</text>\" :\n"
    "  $join($map($b, function($p, $i) {(\n"
    "    $x := 80 + $i * $bw + ($bw - $w) / 2; $h := 270 * $p.qty / $top;\n"
    "    \"<rect x='\" & $x & \"' y='\" & (300 - $h) & \"' width='\" & $w & \"' height='\" & $h & \"' rx='4' fill='\" & "
    "($i = 0 ? \"#C9C9C9\" : \"#7A7A7A\") & \"'/>\" &\n"
    "    \"<text x='\" & ($x + $w / 2) & \"' y='\" & (293 - $h) & \"' text-anchor='middle' font-size='14' font-weight='700' fill='" + INK + "'>\" & "
    "$string($p.qty) & \"</text>\" &\n"
    "    \"<text x='\" & ($x + $w / 2) & \"' y='322' text-anchor='middle' font-size='13' fill='" + INK + "'>\" & "
    "$substring($p.reason, 0, 22) & \"</text>\"\n  )})) &\n"
    "  \"<polyline points='\" & $pts & \"' fill='none' stroke='" + ACCENT_HEX + "' stroke-width='3'/>\" &\n"
    "  $join($map($b, function($p, $i) { \"<circle cx='\" & (80 + $i * $bw + $bw / 2) & \"' cy='\" & $y($p.cumPct) & "
    "\"' r='5' fill='" + ACCENT_HEX + "'/>\" }))) &\n"
    "  \"</svg>\"\n)"), "360px", "paretoSvg", min_width="640px")
s.save("solution/core-extension/screens")


# ------------------------------------------------------------------ Machine Control Panel
# The operator's station screen (/mesDevCourse/controlPanel/<workunit id>), built for the course from the approved
# design: one fixed frame, a status band in the state's color, the order card beside a 5-slot action rail. Buttons
# change by state; their slots never move, and an empty slot stays empty. Down reasons, scrap, count corrections and
# calls for help open as sheets in place of the order card, never as new pages. Every action calls MES Core's own
# flows ($executeFlow), so Core's rules apply: controlPanelWebFlow (BADGE, DISPATCH, RUN, UNLOAD), workunitFunctions
# (STATE_CHANGE) and productionFunctions (PRODUCE). The band and order card are HTML (tools/dashboards/
# control-panel.html, shared UI kit styling) drawn from the Panel form's data; everything you press is native.
GO, STOP, WARN, QUIET = "#5ED67C", "#FF9890", "#FFD04D", "#4A4A4A"
TILE_ON, TILE_OFF = "#FFD04D", "#3A3A3A"
P = "$components.Panel.data"
WID = "$metadata.urlParameters.id"
VIEW = ("( $p := " + P + "; $not($exists($p.id)) ? \"loading\" : $count($p.productionSetupOperators.edges) = 0 ? \"signon\" :"
        " $not($p.currentProductionRunId) ? \"idle\" : $p.currentStateHistory.state.stateCategoryId = \"Running\" ? \"running\" : \"down\" )")
SHEET = "$components.Screen.context.sheet"
PSO = P + ".productionSetupOutputs.edges[0].node"
# Core's PRODUCE writes the count's employeeFullName as user.firstName & " " & user.lastName, so the panel sends whoever
# is signed in on the equipment; without it, the record names a single space.
BY = ("\"user\": ( $n := $join(" + P + ".productionSetupOperators.edges.node.employeeFullName, \", \");"
      " $contains($string($n), \" \") ? { \"firstName\": $substringBefore($n, \" \"), \"lastName\": $substringAfter($n, \" \") } :"
      " { \"firstName\": $string($n), \"lastName\": \"\" } )")
DOWN_CATS = "[\"Unplanned Downtime\", \"Planned Downtime\", \"Starved\", \"Blocked\"]"
ALERT = "{ \"title\": \"Control panel\", \"icon\": \"x\", \"buttonColor\": \"red\" }"
# A Core flow answers { SUCCESS, MESSAGE } (workunitFunctions, productionFunctions) or a message object
# (controlPanelWebFlow: { title, severity, message }); either way, a failure stops here with Core's own message.
FAILED = ("function($r) { $r.SUCCESS = false or $r.severity = \"error\" or $r.data.severity = \"error\" or $exists($r.error) }")
MESSAGE = ("function($r) { $string($exists($r.MESSAGE) ? $r.MESSAGE : $exists($r.message) ? $r.message :"
           " $exists($r.data.message) ? $r.data.message : $exists($r.error.message) ? $r.error.message : \"Something went wrong.\") }")
# A flow changes records behind the client's query cache, so a plain loadData can hand back the old answer.
# loadData(variables) ANDs variables.filter into the query, so each reload adds an id that never matches to bust it.
# $millis() stays the same through one expression, so $random() tells two loads in the same one apart.
_COUNTS = ("$components.Counts.fn.loadData({ \"filter\": { \"workunitId\": { \"_in\": [" + WID + ","
           " \"refresh-\" & $string($millis()) & \"-\" & $string($random())] } } })")
_LOAD = ("$components.Panel.fn.loadData({ \"filter\": { \"id\": { \"_in\": [" + WID + ","
         " \"refresh-\" & $string($millis()) & \"-\" & $string($random())] } } }); " + _COUNTS)
# Core announces the workunit change while its flow is still writing, and the live subscription's reload can land
# after ours with the old record: load again a moment later, after any such reload.
RELOAD = "(" + _LOAD + "; $wait(500); " + _LOAD + ")"


def then(run, rest):
    """run (a $run call), and only when it worked, rest. $run never throws (a thrown error puts "A transform error
    occurred" in the notification bell): on failure it shows Core's message and returns null."""
    return "( $ok := " + run + ";\n    $ok ? (\n    " + rest + " ) )"


def act(body):
    """One transformation step: body may call $run(flowId, payload), which shows Core's message and returns null
    when the flow fails; use then() so the steps after it are skipped."""
    return [{"type": "transformation", "transformation": (
        "(\n  $failed := " + FAILED + ";\n  $msg := " + MESSAGE + ";\n"
        "  $run := function($flow, $payload) {( $r := $executeFlow($flow, $payload);\n"
        "    $failed($r) ? ($showAlertDialog($msg($r), " + ALERT + "); null) : $r )};\n"
        + body + "\n)")}]


def state_change(state_expr, note="null"):
    return ("$run(\"workunitFunctions\", { \"ACTION\": \"STATE_CHANGE\", \"REQUEST\": { \"DATA\": {"
            " \"workunitId\": " + WID + ", \"modeId\": $coalesce([" + P + ".currentStateHistory.mode.id, \"Production\"]),"
            " \"stateId\": " + state_expr + ("" if note == "null" else ", \"note\": " + note) + " } } })")


def shown(views, sheet=None):
    """Hidden unless the panel shows one of views (and, with sheet, that sheet is open; without, no sheet is)."""
    v = "( $v := " + VIEW + "; $s := " + SHEET + "; "
    cond = "$v in " + json.dumps(views) + " and " + ("$s = " + json.dumps(sheet) if sheet else "($not($exists($s)) or $s = \"\" or $s = null)")
    return T(v + "$not(" + cond + ") )")


# Sheet footer buttons: 260px, or two to a row inside a phone's sheet (the wrapper can't take min(), so it is auto).
# Spacing: 16px, or 8px on a phone (narrower than 600px), where every pixel goes to the buttons and the count.
G = "clamp(8px, calc((100vw - 600px) * 999), 16px)"
SHEET_PAD = "clamp(14px, calc((100vw - 600px) * 999), 28px)"
FOOT_W = {"wrapper": "auto", "style": {"width": "min(260px, calc((100cqw - 2 * " + SHEET_PAD + " - " + G + ") / 2))"}}


def big(s, parent, nid, ename, label, color, action, hidden=None, size=24, height="100%", width="100%", disabled=None):
    if isinstance(width, dict):
        # An ActionButton takes no style, so a responsive width goes on a container around it.
        box(s, parent, nid + "Wrap", "column", padding=0, gap="0px", width=width["wrapper"], alignItems="stretch",
            style=dict(width["style"]))
        parent, width = nid + "Wrap", "100%"
    s.add(parent, nid, "ActionButton", ename, margin=0, buttonColor="primary", customButtonColor=color,
          customTextSize=size, icon={"icon": None, "color": None, "variant": None, "size": None},
          width=width, height=height, disabled=T(disabled) if disabled else False,
          hidden=hidden if hidden is not None else False, useIconButton=False, disableHover=False,
          disableRipple=False, action=action, title=label if isinstance(label, str) else ename,
          text=label)


def html_view(s, parent, nid, part, height):
    tokens = open(os.path.join(DASH_DIR, "_tokens.css")).read()
    base = open(os.path.join(DASH_DIR, "_base.css")).read().replace("/*TOKENS*/", tokens)
    html = open(os.path.join(DASH_DIR, "control-panel.html")).read().replace("/*BASE*/", base)
    head, tail = html.split("/*DATA*/")
    data = ("{ \"wu\": " + P + ", \"counts\": $components.Counts.data, \"part\": \"" + part + "\", \"edge\": $components.Screen.context.edge = true,"
            " \"shift\": $components.Shift.data.name, \"tz\": $metadata.settings.TimeZone, \"theme\": " + THEME_WORD + ", \"flash\": { \"text\": $components.Screen.context.flashText,"
            " \"at\": $number($components.Screen.context.flashAt), \"tone\": $components.Screen.context.flashTone },"
            # A frame whose page changes while it is hidden can come back blank: the card is hidden on the sign-on
            # pad, so its page also changes with the view, which draws it again when the pad goes.
            " \"view\": " + VIEW + ", \"opt\": ( $c := $components.Screen.context; { \"at\": $number($c.optAt), \"bg\": $c.optBG,"
            " \"bs\": $c.optBS, \"g\": $c.optG, \"s\": $c.optS } ) }")
    expr = ("( $page := " + json.dumps(head) + " & $string(" + data + ") & " + json.dumps(tail) + ";\n"
            "  \"data:text/html;charset=utf-8,\" & $encodeUrlComponent($page) )")
    s.add(parent, nid, "EmbeddedWebpage", nid[0].upper() + nid[1:], padding=0, width="100%", height=height,
          visible=True, title="control panel " + part, url=T(expr, nid + "Url"), allowSameOrigin=False,
          allowScripts=True, allowPopups=False, allowDownloads=False, allowForms=False, windowModals=False,
          style={"clipPath": "inset(2px)", "margin": "-2px", "width": "calc(100% + 4px)",
                 "height": "calc(" + height + " + 4px)"})


def tiles(s, parent, nid, ename, model, fields, parameters, transform, label_expr, id_expr, ui_field, tile_h="96px", on_pick=None,
          max_h=None):
    """Tap-to-pick tiles: one big button per record, the picked one lit amber. They scroll inside their sheet, which
    keeps the card's height, so a long list never pushes the page into a scroll."""
    box(s, parent, nid + "Scroll", "column", padding=0, gap="0px", alignItems="stretch",
        style=dict({"flex": "1 1 0", "minHeight": "0", "overflowY": "auto", "overflowX": "hidden",
                    "scrollbarColor": "#5A5A5A transparent"},
                   # Fuuz's wrapper around this box won't shrink, so a long list needs a cap of its own to scroll.
                   **({"maxHeight": max_h} if max_h else {})))
    parent = nid + "Scroll"
    s.add(parent, nid, "Cards", ename, query={
        "api": "Application", "model": model, "query": None, "dataPath": "edges", "autoLoad": True,
        "dataTransform": {"transform": transform, "remote": True}, "dataSubscription": {"enabled": False},
        "fields": fields, "parameters": parameters},
        blockNavigationWhenDirty=False, padding=0, margin=0, flexDirection="row", flexWrap=True,
        alignItems="stretch", justifyContent="flex-start", height="auto", hidden=False,
        width="clamp(calc(33.3% - 11px), calc(0px - " + WIDE + "), calc(50% - 8px))",
        flexGrow=False, shadow=False, borderRadius=0, gap="16px")
    big(s, nid, nid + "Tile", ename + "Tile", T(label_expr), T(
        id_expr + " = $components.Screen.context." + ui_field + " ? \"" + TILE_ON + "\" : \"" + TILE_OFF + "\""),
        [{"type": "transformation", "transformation": "$components.Screen.fn.setContextValue(\"" + ui_field + "\", " + id_expr + ")"}]
        + (on_pick or []), size=17, height=tile_h)  # 17px: a long label still fits three lines in a phone's half-width tile


def QTY(fname):
    """The quantity keyed or stepped on a sheet: a whole number, at least 1."""
    return ("( $v := $components." + fname + ".data.qty; "
            "$type($v) = \"number\" ? $max([1, $floor($v)]) : "
            "$type($v) = \"string\" and $contains($v, /^[0-9]+$/) ? $max([1, $number($v)]) : 1 )")


def stepper(s, parent, nid, label):
    """A number the operator can key in, with − and + either side. It lives in its own small Form, so typing or
    stepping redraws only this row: a value on the panel's Ui form (or a display writing back to it) redraws every
    card on the panel."""
    fname = nid[0].upper() + nid[1:] + "Form"
    form(s, parent, nid + "Form", fname, "Workunit", wrap=False, auto=False, fields=["id"], width="auto")
    # The label sits above the row, big and bold (the input's own floating label can't be sized or weighted).
    box(s, nid + "Form", nid + "Col", "column", padding=0, width="auto", gap="6px")
    rich(s, nid + "Col", nid + "Label", [(label.upper(), 18, ["BOLD"])])
    box(s, nid + "Col", nid, "row", padding=0, width="auto", flexWrap=False, gap="12px",
        )
    q = QTY(fname)
    big(s, nid, nid + "Minus", nid[0].upper() + nid[1:] + "Minus", "−", QUIET,
        [{"type": "transformation", "transformation": "$components." + fname + ".fn.setValue(\"qty\", $max([1, " + q + " - 1]))"}],
        size=36, height="76px", width="76px")
    # big, bold figures and label: the operator checks this number before tapping, often at arm's length
    # Fuuz sizes an input's value (dataFontSize) but has no weight or alignment setting. Its input wrapper spreads
    # the element's style onto the MUI input root, after its own: an inline weight there beats the theme's 400,
    # and the <input> inherits it. labelFontSize 0 drops the top margin Fuuz keeps for a label, centering the value.
    field(s, nid, nid + "Qty", "IntegerInput", fname, "qty", "", width="160px", variant="outlined",
          dataFontSize=40, labelFontSize=0, style={"fontWeight": 700, "textAlign": "center", "marginTop": 0},
          inputProps={"style": {"fontWeight": 700, "textAlign": "center"}})
    big(s, nid, nid + "Plus", nid[0].upper() + nid[1:] + "Plus", "+", QUIET,
        [{"type": "transformation", "transformation": "$components." + fname + ".fn.setValue(\"qty\", " + q + " + 1)"}],
        size=36, height="76px", width="76px")
    return fname


def sheet(s, nid, title, hint, key):
    # A sheet lies over the order card, which stays drawn underneath: closing a sheet only hides it, so the card is
    # there at once (a frame that is hidden and shown again has to draw its page again, which flashes).
    card(s, "left", nid, "column", padding=28, gap=G, height="auto", flexGrow=True, hidden=shown(["idle", "running", "down"], key),
         style={"padding": SHEET_PAD, "background": "#303030", "boxSizing": "border-box", "height": "auto",
                # Fuuz wraps the sheet in a box of no height just under the card: lift it by the card's height.
                "position": "absolute", "top": "calc(0px - " + LEFT_H + ")", "left": "0", "right": "0",
                "height": "calc(" + LEFT_H + " + max(0px, min(268px + 3 * " + G + ", calc(0px - " + WIDE + "))))",  # 20px clear of the status bar on a phone
                "overflow": "hidden", "zIndex": 2})
    # On a phone or portrait tablet the rail sits under the card: the sheet also covers the rail (whose buttons hide
    # while it is open), so its buttons have room.
    rich(s, nid, nid + "Title", [(title, 26, ["BOLD"]), (hint, 16, [])])


def gap(s, parent):
    """Takes a sheet's spare height, so its buttons sit at the bottom (a child's own margin can't push it there)."""
    box(s, parent, parent + "Gap", "column", padding=0, gap="0px", flexGrow=True, flexShrink=True)


CLOSE = "($components.Screen.fn.setContextValue(\"sheet\", \"\"); $components.Screen.fn.setContextValue(\"pick\", \"\"); $components.PanelPanes.fn.setTab(0))"
FLASH = ("($components.Screen.fn.setContextValue(\"flashText\", {T}); $components.Screen.fn.setContextValue(\"flashAt\", $string($millis()));"
         " $components.Screen.fn.setContextValue(\"flashTone\", \"{TONE}\"))")

s = Screen("MesCourseControlPanel", "Machine Control Panel")
s.design["ROOT"]["props"].update(padding=0, gap="0px", height="100%", removeOuterMargin=True)
# Data: the workunit with its state, run, operators, loaded order and released orders, live on MES Core's
# workunit topic; whether an Edge machine counts for it; and the panel's own state (open sheet, picks, badge).
form(s, "ROOT", "panelForm", "Panel", "Workunit", live=WID, wrap=True, primary=True, fields=[
    "id", "name", "code", "standardRate", "currentProductionRunId", "currentProductionRun.id",
    "currentProductionRun.startAt", "productionStateListId", "currentStateHistory.occurAt",
    "currentStateHistory.id", "currentStateHistory.mode.id", "currentStateHistory.state.id", "currentStateHistory.state.name",
    "currentStateHistory.state.stateCategoryId",
    "productionSetupOperators.edges.node.id", "productionSetupOperators.edges.node.employeeFullName",
    "productionSetupOperators.edges.node.userId",
    "productionSetupOutputs.edges.node.id", "productionSetupOutputs.edges.node.produced",
    "productionSetupOutputs.edges.node.scrapped", "productionSetupOutputs.edges.node.quantity",
    "productionSetupOutputs.edges.node.workOrderProcessDistributionId",
    "productionSetupOutputs.edges.node.workOrderProcess.workOrder.number",
    "productionSetupOutputs.edges.node.workOrderProcess.workOrder.product.number",
    "productionSetupOutputs.edges.node.workOrderProcess.workOrder.product.name",
    "productionSetupOutputs.edges.node.workOrderProcess.workOrder.product.description",
    "distributions.edges.node.id", "distributions.edges.node.quantity", "distributions.edges.node.balanceQuantity", "distributions.edges.node.distributionStatusId",
    "distributions.edges.node.dispatchSequence", "distributions.edges.node.scheduledStartAt",
    "distributions.edges.node.workOrderProcess.workOrder.number",
    "distributions.edges.node.workOrderProcess.workOrder.workOrderStatusId",
    "distributions.edges.node.workOrderProcess.workOrder.dueAt",
    "distributions.edges.node.workOrderProcess.workOrder.product.number",
    "distributions.edges.node.workOrderProcess.workOrder.product.name",
    "distributions.edges.node.workOrderProcess.workOrder.product.description"],
    parameters="{\n  \"filter\": { \"id\": { \"_eq\": $coalesce([" + WID + ", \"-1\"]) } },\n  \"first\": 1\n}")
s.design["panelForm"]["props"]["query"]["dataSubscription"]["valueTransform"] = throttled("Panel", _LOAD)  # past the query cache
# Whether an Edge machine counts for this equipment. EdgeMachine is the learner's own Lab 1 model, so the panel
# asks the schema first: before Lab 1 the panel counts by hand, and after it the panel finds the model by itself,
# with nothing to reinstall.
s.design["ROOT"]["props"]["pageLoadAction"] = (
    "( $t := $query({ \"statement\": \"query { m: __type(name: \\\"EdgeMachineDocument\\\") { name } }\" });\n"
    "  $t := $t.data ? $t.data : $t;\n"
    "  $e := $t.m.name ? $query({ \"statement\": \"query ($w: String) { edgeMachine(where: { workunitId: { _eq: $w } }, first: 1) { edges { node { id } } } }\",\n"
    "    \"variables\": { \"w\": $coalesce([" + WID + ", \"-1\"]) } });\n"
    "  $e := $e.data ? $e.data : $e;\n"
    "  $components.Screen.fn.setContextValue(\"edge\", $count($e.edgeMachine.edges) > 0) )")
# The loaded order's counts, in a form of their own: they change every few seconds while equipment runs, and reloading
# the whole panel for each one flashes its loading icon. This form sits in a zero-height box, so its own never shows.
box(s, "panelFormBox", "quietForms", "column", padding=0, gap="0px", height="0px",
    style={"height": "0px", "overflow": "hidden"})
form(s, "quietForms", "countForm", "Counts", "ProductionSetupOutput", wrap=False, primary=True,
     fields=["id", "workunitId", "produced", "scrapped", "quantity"],
     parameters="{\n  \"filter\": { \"workunitId\": { \"_eq\": $coalesce([" + WID + ", \"-1\"]) } },\n  \"first\": 1\n}")
s.design["countForm"]["props"]["query"]["dataSubscription"] = subscription(
    COUNT_TOPIC, throttled("Counts", _COUNTS, 1000, late=0), WID)
# This equipment's open MES Core andon requests: a call raised anywhere lights the ANDON button's badge.
form(s, "quietForms", "helpForm", "HelpRequests", "AndonRequest", wrap=False, primary=True, live=WID, fields=["id", "type", "source"],
     parameters="{\n  \"filter\": { \"source\": { \"_eq\": $coalesce([" + WID + ", \"-1\"]) } },\n  \"first\": 20\n}")
s.design["helpForm"]["props"]["query"].update(dataPath="edges", dataTransform={
    "transform": "{ \"open\": [edges.node] }",
    "remote": True})
# The shift under way. The state history also names a shift, but the one its state began in, which can
# be yesterday's. $scheduleGroup reads the shifts in plant time, so this runs in Fuuz (remote), not in the browser.
form(s, "quietForms", "shiftForm", "Shift", "Workunit", wrap=False, fields=[
    "id", "scheduleGroup.id", "scheduleGroup.schedules.edges.node.id", "scheduleGroup.schedules.edges.node.name",
    "scheduleGroup.schedules.edges.node.scheduleEvents.edges.node.id"],
     parameters="{\n  \"filter\": { \"id\": { \"_eq\": $coalesce([" + WID + ", \"-1\"]) } },\n  \"first\": 1\n}")
s.design["shiftForm"]["props"]["query"].update(dataPath="edges", dataTransform={"transform": (
    "( $g := edges[0].node.scheduleGroup; $s := [$g.schedules.edges.node]; $t := $now();\n"
    "  $count($s.scheduleEvents.edges.node) = 0 ? { \"id\": \"\", \"name\": $g.id ? \"24/7\" : \"\" } : (\n"
    "    $id := $scheduleGroup($g.id).getCurrentSchedules($t, $t, { \"inclusive\": false })[0].scheduleId;\n"
    "    { \"id\": $string($id), \"name\": $string($s[id = $id].name) } ) )"), "remote": True})
# Nothing here runs on a timer: Document 02 announces a shift that ended (System 01 wrote its OEE result) and the shift MES
# Core stamps on each sign-in and state change. A message about the shift already on the band is dropped, so the shift is
# read again only when it changes.
s.design["shiftForm"]["props"]["query"]["dataSubscription"] = {"enabled": True, "topics": [{"topic": SHIFT_TOPIC}],
    "filterTransform": ("( $m := $.event.body; $shown := $string($coalesce([$components.Shift.data.id, \"\"]));\n"
                        "  $named := $string($coalesce([$m.scheduleId, \"\"]));\n"
                        "  $m.workunitId = " + WID + " and ($m.ended ? $named = $shown or $shown = \"\" : $named != $shown) )"),
    "valueTransform": throttled("Shift", "$components.Shift.fn.loadData({ \"filter\": { \"id\": { \"_in\": [" + WID +
                                ", \"refresh-\" & $string($millis())] } } })", 1000, late=0)}

# The panel's own state (open sheet, picks, keyed badge, quantity) lives in a Form with no record: its inputs and
# displays must sit inside it, so the whole frame does.
form(s, "ROOT", "uiForm", "Ui", "Workunit", wrap=False, auto=False, fields=["id"], width="100%",
     style={"display": "flex", "flexDirection": "column", "gap": "16px"})
# Form.fn.setValue only keeps a value for a field the form has an input for: one input per panel field, in a
# zero-height strip (a hidden container would unmount them).
box(s, "uiForm", "uiFields", "row", padding=0, gap="0px",
    style={"height": "0px", "overflow": "hidden", "visibility": "hidden", "position": "relative"})
for f in ("sheet", "pick", "flashText", "flashAt", "flashTone", "empUser", "empName", "others"):
    field(s, "uiFields", "ui" + f[0].upper() + f[1:], "TextInput", "Ui", f, f, width="10px")
# Fills the page below the band on any screen. Fuuz puts each element in a wrapper that takes the width and height
# props, and it drops values it doesn't parse (min, max, clamp), so the wrappers here are auto-sized and the sizes go
# on the elements' own style. Widths are in cqw of the page box (its width less padding and any
# scrollbar), heights in vh. Wider than NARROW, the card and the 340px rail sit side by side; narrower (a portrait
# tablet, a phone), each takes the full width and the rail drops below the card. WIDE switches with no media query
# inside min, max and clamp.
box(s, "uiForm", "page", "column", padding=0, gap="0px", style={"containerType": "inline-size", "padding": G})
FILL_H = "max(544px, calc(100vh - 278px))"  # 544: five 96px rail buttons and their gaps
NARROW = "880px"  # portrait tablets (768-834px) stack the rail under the card
WIDE = "calc((100cqw - " + NARROW + ") * 999)"   # far above any size on a wide screen, far below zero on a narrow one
FULL_W = "100cqw"
box(s, "page", "bandBox", "row", padding=0, gap=G, flexWrap=False, alignItems="stretch",
    style={"width": FULL_W, "marginBottom": G})
# The band, and beside it the way back to every piece of equipment on the line (Production Home, through MES Core's
# Production Homepage route, which the course points at its own page). A panel in Fuuz's full screen mode has no
# menu or breadcrumbs, so this is the operator's only way back.
# Fuuz's element wrappers drop flex sizing, so both widths are set outright, in cqw of the page box.
HOME_W = "clamp(96px, calc((100vw - 600px) * 999), 132px)"
box(s, "bandBox", "bandMain", "column", padding=0, gap="0px", width="auto",
    style={"width": "calc(" + FULL_W + " - " + HOME_W + " - " + G + ")"})
html_view(s, "bandMain", "bandView", "band", "112px")
box(s, "bandBox", "homeBox", "column", padding=0, gap="0px", width="auto", alignItems="stretch", style={"width": HOME_W})
big(s, "homeBox", "homeButton", "ProductionHomeButton", "Production Home", QUIET,
    nav("\"/productionManagement/manufacturing/productionHomepage\""), size=16)
# 104px tall on a phone, where the band stacks its state over the station, operator and shift.
s.design["bandView"]["props"]["height"] = "auto"
s.design["bandView"]["props"]["style"]["height"] = "calc(clamp(104px, calc((100vw - 600px) * 999), 112px) + 4px)"
box(s, "page", "body", "row", padding=0, gap=G, flexWrap=True, alignItems="stretch", height="auto",
    justifyContent="flex-start", style={"width": FULL_W})
# Narrow: the card keeps what the stacked rail (three rows of 96px) leaves of the screen, at least 360px.
SLOT_MIN = "calc(80px + max(0px, min(16px, " + WIDE + ")))"
LEFT_H = "max(calc(100vh - 566px), 340px, min(" + FILL_H + ", " + WIDE + "))"
box(s, "body", "left", "column", padding=0, gap="0px", flexWrap=False, alignItems="stretch", width="auto", height="auto",
    style={"width": "clamp(calc(" + FULL_W + " - 356px), calc(0px - " + WIDE + "), " + FULL_W + ")",
           "height": LEFT_H, "position": "relative"})
# Wide: a 340px column of five buttons. Narrow: full width, the buttons two to a row.
box(s, "body", "rail", "row", padding=0, gap=G, flexWrap=True, alignItems="stretch", width="auto", height="auto",
    justifyContent="flex-start",
    style={"width": "min(" + FULL_W + ", max(340px, calc(0px - " + WIDE + ")))", "height": "max(calc(240px + 2 * " + G + "), min(" + FILL_H + ", " + WIDE + "))",
           "alignContent": "flex-start"})

# The order card (idle: the released orders; running and down: the loaded order's count).
box(s, "left", "orderBox", "column", padding=0, height="100%")  # its style is set with the panes, below
html_view(s, "orderBox", "cardView", "card", "100%")

# Sign on: scan a badge, or key it in.
card(s, "left", "signOn", "column", padding=20, gap=G, height="auto", flexGrow=True, alignItems="center", justifyContent="center",
     hidden=shown(["signon"]), style={"padding": SHEET_PAD, "background": "#222222", "boxSizing": "border-box",
                                      "minHeight": "100%", "position": "relative", "zIndex": 2})
display(s, "signOn", "signOnTitle", "Ui", "", "\"Scan your badge\"", path="signOnTitleText", font="h4", width="100%")
s.design["signOnTitle"]["props"].update(justifyContent="center", alignTextItems="center", padding=0)
display(s, "signOn", "signOnHint", "Ui", "", "\"Or key in your badge number and press Sign In\"", path="signOnHintText", font="body1", width="100%")
s.design["signOnHint"]["props"].update(justifyContent="center", alignTextItems="center", padding=0)
box(s, "signOn", "signOnPad", "column", padding=0, width="100%", style={"maxWidth": "440px", "margin": "0 auto"}, gap="12px", alignItems="stretch")
s.add("signOnPad", "badgeScan", "ScanTextInput", padding=0, width="100%", height="auto",
      validation={"required": False}, uniqueValidationEnabled=False, visible=True, type="scanText",
      label="Badge", variant="standard", hideIcons=True, terminatorCharacters=["enter", "tab"], customTerminators=[""],
      prefixString="", stripPrefixString=False, allowManualInput=True, scanTimeoutMilliseconds=200, clearable=True,
      autoFocus=True, clearOnFocus=True, beepOnScan=False, formElement="Ui", target={"dataPath": None},
      dataPath="scan", field="scan", description="",
      onChange=("( $not($$.newValue = $$.oldValue) and $isNotNilOrEmpty($$.newValue) ?"
                " $components.SignInButton.fn.execute({ \"badgeNumber\": $$.newValue }) )"))
# The keyed number is a list of digits in the screen context. A key can't read the number and write it back longer: Fuuz
# hands screen values to actions about 100 ms late, so of two quick presses the second would undo the first. mergeContext
# adds to a list in one step, so every press counts, in order.
form(s, "signOnPad", "pinForm", "Pin", "Workunit", wrap=False, auto=False, fields=["id"], width="100%")
PIN = "$substring($coalesce([$join($components.Screen.context.pin), \"\"]), 0, 12)"
display(s, "pinForm", "pinShow", "Pin", "",
        "$length(" + PIN + ") = 0 ? \"• • • •\" : " + PIN, path="pinText", font="h3")
s.design["pinShow"]["props"].update(justifyContent="center", alignTextItems="center", padding=0)
SIGN_IN = (
    "  $b := $trim($string($exists($.badgeNumber) ? $.badgeNumber : " + PIN + "));\n"
    "  $b = \"\" ? $showAlertDialog(\"Scan or key in a badge number first.\", " + ALERT + ") : (\n"
    "    $emp := $query({ \"statement\": \"query ($b: String) { employee(where: { badgeNumber: { _eq: $b } }, first: 1) { edges { node { id fullName userId } } } }\",\n"
    "                     \"variables\": { \"b\": $b } }).employee.edges[0].node;\n"
    # MES Core signs operators in by app user. A badge with no user linked (the course's seeded employees in a new
    # application) signs in under the person at the panel, so a learner's first badge-in works without linking users.
    "    $uid := $isNotNilOrEmpty($emp.userId) ? $emp.userId : $metadata.user.id;\n"
    "    $components.Screen.fn.setContextValue(\"pin\", []); $components.Ui.fn.setValue(\"scan\", \"\");\n"
    "    $not($exists($emp.id)) ? $showAlertDialog(\"No employee has badge \" & $b & \".\", " + ALERT + ") : (\n"
    # Signed in at another machine: Core's own flow asks in a dialog it can't show from here, so the panel asks
    # instead, with a sheet: stay signed in there too, move here, or do nothing.
    "      $o := [$query({ \"statement\": \"query ($u: String) { productionSetupOperator(where: { userId: { _eq: $u } }, first: 20) "
    "{ edges { node { id workunitId workunit { name } } } } }\", \"variables\": { \"u\": $uid } })"
    ".productionSetupOperator.edges.node[workunitId != " + WID + "]];\n"
    "      $count($o) > 0 ? (\n"
    "        $components.Ui.fn.setValue(\"empUser\", $uid); $components.Ui.fn.setValue(\"empName\", $emp.fullName);\n"
    "        $components.Ui.fn.setValue(\"others\", $join($o.workunit.name, \", \"));\n"
    "        $components.Screen.fn.setContextValue(\"sheet\", \"elsewhere\"); $components.PanelPanes.fn.setTab(1) ) : (\n"
    "      " + then("$run(\"controlPanelWebFlow\", { \"REQUEST\": { \"ACTION\": \"BADGE\", \"DATA\": { \"userId\": $uid,\n"
    "        \"employeeFullName\": $emp.fullName, \"workunitId\": " + WID + ", \"activityId\": \"Production\" } } })", RELOAD) + " ) ) )")
# Sign in here with Core's own BADGE_IN (the step Core runs once its dialog is answered); "move" signs out elsewhere first.
def BADGE_HERE(move):
    return (
        "  $u := $components.Ui.data.empUser;\n"
        + ("  $o := [$query({ \"statement\": \"query ($u: String) { productionSetupOperator(where: { userId: { _eq: $u } }, first: 20) "
           "{ edges { node { id workunitId } } } }\", \"variables\": { \"u\": $u } }).productionSetupOperator.edges.node[workunitId != " + WID + "]];\n"
           "  $map($o.id, function($i) { $run(\"mesDevCourseScreenBadgeOut\", { \"id\": $i }) });\n" if move else "")
        + "  " + then("$run(\"workunitFunctions\", { \"REQUEST\": { \"ACTION\": \"BADGE_IN\", \"DATA\": { \"userId\": $u,\n"
        "    \"employeeFullName\": $components.Ui.data.empName, \"workunitId\": " + WID + ", \"activityId\": \"Production\" } } })",
        CLOSE + ";\n  " + RELOAD))
for r, keys in enumerate([["1", "2", "3"], ["4", "5", "6"], ["7", "8", "9"], ["CLEAR", "0", "SIGN IN"]]):
    box(s, "signOnPad", f"padRow{r}", "row", padding=0, flexWrap=False, gap="12px")
    for k in keys:
        nid = "key" + ("Clear" if k == "CLEAR" else "SignIn" if k == "SIGN IN" else k)
        if k == "CLEAR":
            a = [{"type": "transformation", "transformation": "$components.Screen.fn.setContextValue(\"pin\", [])"}]
            big(s, f"padRow{r}", nid, "KeyClear", k, "#303030", a, size=20, height="64px", width="33%")
        elif k == "SIGN IN":
            # The wait is a step of its own: the next step then reads the last digit pressed.
            big(s, f"padRow{r}", nid, "SignInButton", k, GO,
                [{"type": "transformation", "transformation": "( $wait(300); $ )"}] + act(SIGN_IN), size=20, height="64px", width="33%")
        else:
            a = [{"type": "transformation", "transformation":
                  "$components.Screen.fn.mergeContext({ \"pin\": [\"" + k + "\"] })"}]
            big(s, f"padRow{r}", nid, "Key" + k, k, "#303030", a, size=32, height="64px", width="33%")

# Signed in elsewhere: three answers, in place of the badge pad.
card(s, "left", "elsewhereSheet", "column", padding=28, gap=G, height="auto", flexGrow=True,
     hidden=shown(["signon"], "elsewhere"),
     style={"padding": SHEET_PAD, "background": "#303030", "boxSizing": "border-box", "minHeight": "100%"})
display(s, "elsewhereSheet", "elsewhereTitle", "Ui", "",
        "\"You're signed in at \" & $components.Ui.data.others", path="elsewhereTitleText", font="h4", width="100%")
display(s, "elsewhereSheet", "elsewhereHint", "Ui", "",
        "( $n := $components.Ui.data.empName; ($n ? $n & \", s\" : \"S\") & \"tay signed in there and here, or move here and sign out there.\" )",
        path="elsewhereHintText", font="body1", width="100%")
for nid in ("elsewhereTitle", "elsewhereHint"):
    s.design[nid]["props"].update(padding=0)
s.design["elsewhereHint"]["props"]["style"] = {"color": "#9E9E9E"}
gap(s, "elsewhereSheet")
box(s, "elsewhereSheet", "elsewhereFoot", "row", padding=0, flexWrap=True, justifyContent="flex-start", gap=G,
    style={"marginTop": "auto", "flexDirection": "row-reverse"})
big(s, "elsewhereFoot", "elsewhereMove", "ElsewhereMove", "MOVE HERE", GO, act(BADGE_HERE(True)), size=22, height="88px", width=FOOT_W)
big(s, "elsewhereFoot", "elsewhereBoth", "ElsewhereBoth", "STAY THERE TOO", WARN, act(BADGE_HERE(False)), size=22, height="88px", width=FOOT_W)
big(s, "elsewhereFoot", "elsewhereCancel", "ElsewhereCancel", "CANCEL", QUIET,
    [{"type": "transformation", "transformation": CLOSE}], size=22, height="88px", width=FOOT_W)

# Sheets, in place of the order card.
sheet(s, "reasonSheet", "Why is the equipment down?", "Tap the reason. It saves at once; tap SET REASON again to change it.", "reason")
# One tap saves: the tile lights, Core records the state, the sheet closes and the band says what was saved.
# A mis-tap is fixed the same way (SET REASON stays on the rail while the machine is down).
REASON_SAVE = act(
    "  $id := $card.data.stateId; $n := $card.data.state.name;\n"
    "  ($not($exists($id)) or $id = \"\") ? null :\n"
    # the reason already on the stop: nothing to save (Core would answer "No change to Mode or State")
    "  $id = " + P + ".currentStateHistory.state.id ? " + CLOSE + " : (\n"
    "    " + then(state_change("$id"), FLASH.replace("{T}", "\"Reason saved · \" & $n").replace("{TONE}", "warn") + ";\n    "
                 + CLOSE + ";\n    " + RELOAD) + " )")
tiles(s, "reasonSheet", "reasonTiles", "ReasonTiles", "StateListState", ["id", "stateId", "state.name", "state.stateCategoryId"],
      "{\n  \"filter\": { \"stateListId\": { \"_eq\": $coalesce([" + P + ".productionStateListId, \"-1\"]) } },\n  \"first\": 100\n}",
      "[edges.node[state.stateCategoryId in " + DOWN_CATS + " and stateId != \"STOPPED\"]]",
      "$card.data.state.name", "$card.data.stateId", "pick", tile_h="72px", on_pick=REASON_SAVE, max_h="calc(100vh - 500px + max(0px, min(120px, " + WIDE + ")))")
gap(s, "reasonSheet")
box(s, "reasonSheet", "reasonFoot", "row", padding=0, flexWrap=True, justifyContent="flex-end", gap=G,
    style={"marginTop": "auto"})
big(s, "reasonFoot", "reasonCancel", "ReasonCancel", "CANCEL", QUIET,
    [{"type": "transformation", "transformation": CLOSE}], size=22, height="88px", width=FOOT_W)

# Resume from a stop nobody gave a reason for: say why first. The pick goes on the stop itself (its open state
# history record), so the downtime counts against the real reason, then the machine runs again.
sheet(s, "resumeSheet", "Why did it stop?", "Tap the reason, then resume. It goes on the stop you are ending.", "resume")
tiles(s, "resumeSheet", "resumeTiles", "ResumeTiles", "StateListState", ["id", "stateId", "state.name", "state.stateCategoryId"],
      "{\n  \"filter\": { \"stateListId\": { \"_eq\": $coalesce([" + P + ".productionStateListId, \"-1\"]) } },\n  \"first\": 100\n}",
      "[edges.node[state.stateCategoryId in " + DOWN_CATS + " and stateId != \"STOPPED\"]]",
      "$card.data.state.name", "$card.data.stateId", "pick", tile_h="72px", max_h="calc(100vh - 500px + max(0px, min(120px, " + WIDE + ")))")
gap(s, "resumeSheet")
box(s, "resumeSheet", "resumeFoot", "row", padding=0, flexWrap=True, justifyContent="flex-end", gap=G,
    style={"marginTop": "auto"})
big(s, "resumeFoot", "resumeCancel", "ResumeCancel", "CANCEL", QUIET,
    [{"type": "transformation", "transformation": CLOSE}], size=22, height="88px", width=FOOT_W)
big(s, "resumeFoot", "resumeSave", "ResumeSave", "SAVE AND RESUME", GO, act(
    "  $id := $components.Screen.context.pick;\n"
    "  ($not($exists($id)) or $id = \"\") ? $showAlertDialog(\"Tap a reason first.\", " + ALERT + ") : (\n"
    "    $query({ \"statement\": \"mutation ($p: [WorkunitStateHistoryUpdatePayloadInput!]!) { updateWorkunitStateHistory(payload: $p) { id } }\",\n"
    "             \"variables\": { \"p\": [{ \"where\": { \"id\": " + P + ".currentStateHistory.id }, \"update\": { \"stateId\": $id } }] } });\n"
    "    " + then(state_change("\"Running\""), CLOSE + ";\n    " + RELOAD) + " )"), size=22, height="88px", width=FOOT_W)

# Counts move the moment the operator taps: the card adds what was just recorded to the last counts it read, until
# Core's own totals catch up (the card shows whichever is higher), or for at most a minute.
def OPT(good, scrap):
    c = "$components.Screen.context"
    counted = "($components.Counts.data.id = " + PSO + ".id ? $components.Counts.data : " + PSO + ")."
    return ("( $t := $millis(); $f := $exists(" + c + ".optAt) and $t - $number(" + c + ".optAt) < 60000;\n"
            "    $components.Screen.fn.setContextValue(\"optBG\", $f ? " + c + ".optBG : " + counted + "produced);\n"
            "    $components.Screen.fn.setContextValue(\"optBS\", $f ? " + c + ".optBS : " + counted + "scrapped);\n"
            "    $components.Screen.fn.setContextValue(\"optG\", ($f ? " + c + ".optG : 0) + " + good + ");\n"
            "    $components.Screen.fn.setContextValue(\"optS\", ($f ? " + c + ".optS : 0) + " + scrap + ");\n"
            "    $components.Screen.fn.setContextValue(\"optAt\", $string($t)) )")


sheet(s, "scrapSheet", "Record scrap", "Set how many first, then tap the defect. Tapping the defect records the scrap at once, and it can't be undone.", "scrap")
box(s, "scrapSheet", "scrapTop", "row", padding=0, flexWrap=True, gap=G)
SCRAP_Q = QTY(stepper(s, "scrapTop", "scrapStep", "How many"))
SCRAP_SAVE = act(
    "  $code := $card.data.scrapReason.code; $q := " + SCRAP_Q + ";\n"
    "  $name := $coalesce([$card.data.scrapReason.message, $code]);\n"
    # the sheet closes at once and the band says it is on its way; Core takes a few seconds to record it
    "  " + OPT("0", "$q") + ";\n"
    "  " + CLOSE + "; " + FLASH.replace("{T}", "\"Recording \" & $q & \" scrap · \" & $name & \"…\"").replace("{TONE}", "stop") + ";\n"
    "  " + then("$run(\"productionFunctions\", { \"REQUEST\": { \"ACTION\": \"PRODUCE\", \"DATA\": {\n"
    "      \"workunitId\": " + WID + ", \"productionSetupOutputId\": " + PSO + ".id, " + BY + ",\n"
    "      \"output\": { \"scrappedQuantity\": $q },\n"
    "      \"assemblyScrapReasons\": { \"scrapReason\": { \"code\": $code }, \"workunitId\": " + WID + ",\n"
    "        \"workunit\": { \"code\": " + P + ".code }, \"selected\": true } } } })",
    FLASH.replace("{T}", "$q & \" scrap recorded · \" & $name").replace("{TONE}", "stop") + ";\n    " + RELOAD))
tiles(s, "scrapSheet", "scrapTiles", "ScrapTiles", "WorkunitScrapReason",
      ["id", "scrapReasonId", "scrapReason.code", "scrapReason.message"],
      "{\n  \"filter\": { \"workunitId\": { \"_eq\": $coalesce([" + WID + ", \"-1\"]) } },\n  \"first\": 100\n}",
      "[edges.node]", "$coalesce([$card.data.scrapReason.message, $card.data.scrapReason.code])",
      "$card.data.scrapReason.code", "pick", tile_h="76px", on_pick=SCRAP_SAVE, max_h="max(calc(100vh - 630px + max(0px, min(120px, " + WIDE + "))), min(168px, calc(0px - " + WIDE + ")))")  # shorter: the stepper sits above them
gap(s, "scrapSheet")
box(s, "scrapSheet", "scrapFoot", "row", padding=0, flexWrap=True, justifyContent="flex-end", gap=G,
    style={"marginTop": "auto"})
big(s, "scrapFoot", "scrapCancel", "ScrapCancel", "CANCEL", QUIET,
    [{"type": "transformation", "transformation": CLOSE}], size=22, height="88px", width=FOOT_W)

sheet(s, "countSheet", "Adjust count", "Add good parts the equipment missed. Its own count goes on from the new total.", "count")
# The number sits under the title, as on the scrap sheet; the buttons stay at the foot.
box(s, "countSheet", "countTop", "row", padding=0, flexWrap=True, gap=G)
COUNT_Q = QTY(stepper(s, "countTop", "countStep", "How many"))
gap(s, "countSheet")
box(s, "countSheet", "countFoot", "row", padding=0, flexWrap=True, justifyContent="flex-end", gap=G,
    style={"marginTop": "auto"})
box(s, "countFoot", "countBtns", "row", padding=0, width="auto", flexWrap=False, gap=G)
big(s, "countBtns", "countCancel", "CountCancel", "CANCEL", QUIET,
    [{"type": "transformation", "transformation": CLOSE}], size=22, height="88px", width=FOOT_W)
big(s, "countBtns", "countSave", "CountSave", T("\"ADD \" & " + COUNT_Q + " & \" GOOD\""), GO, act(
    "  $q := " + COUNT_Q + ";\n"
    "  " + OPT("$q", "0") + ";\n"
    "  " + CLOSE + "; " + FLASH.replace("{T}", "\"Adding \" & $q & \" good…\"").replace("{TONE}", "ok") + ";\n"
    "  " + then("$run(\"productionFunctions\", { \"REQUEST\": { \"ACTION\": \"PRODUCE\", \"DATA\": {\n"
    "    \"workunitId\": " + WID + ", \"productionSetupOutputId\": " + PSO + ".id, " + BY + ", \"output\": { \"producedQuantity\": $q } } } })",
    FLASH.replace("{T}", "$q & \" good added\"").replace("{TONE}", "ok") + ";\n  " + RELOAD)), size=22, height="88px", width=FOOT_W)

sheet(s, "helpSheet", "Andon", "Tap what you need: the call goes out at once and pages the right team. A lit tile is a call that is still open. Tap it once the problem is fixed to close the call.", "help")
# One tile per active andon reason (Maintenance, Material, Quality, Supervisor...). A tile is lit while this machine
# has an open MES Core andon request of that type; tapping it raises the request, or clears the open one.
ANDON_OPEN = "$components.HelpRequests.data.open[type = $card.data.name][0]"
# Lab 12's widget makes the calls once it is in the sheet: the learner hides this box then (hidden on in the designer).
box(s, "helpSheet", "andonTilesBox", "column", padding=0)
s.add("andonTilesBox", "andonTiles", "Cards", "AndonTiles", query={
    "api": "Application", "model": "AndonReason", "query": None, "dataPath": "edges", "autoLoad": True,
    "dataTransform": {"transform": "[edges.node]^(customData.priority)", "remote": True},
    "dataSubscription": {"enabled": False}, "fields": ["id", "code", "name", "customData"],
    "parameters": "{ \"filter\": { \"active\": { \"_eq\": true } }, \"first\": 20 }"},
    blockNavigationWhenDirty=False, padding=0, margin=0, flexDirection="row", flexWrap=True,
    alignItems="stretch", justifyContent="flex-start", height="auto", hidden=False,
    width="calc(50% - 8px)", flexGrow=False, shadow=False, borderRadius=0, gap="16px")
big(s, "andonTiles", "andonTile", "AndonTile",
    T("$exists(" + ANDON_OPEN + ") ? \"CANCEL \" & $uppercase($card.data.name) : $uppercase($card.data.name)"),
    T("$exists(" + ANDON_OPEN + ") ? \"" + TILE_ON + "\" : \"" + TILE_OFF + "\""), act(
    "  $o := " + ANDON_OPEN + "; $n := $card.data.name;\n"
    "  $exists($o)\n"
    "    ? $query({ \"statement\": \"mutation ($p: [AndonRequestDeletePayloadInput!]!) { deleteAndonRequest(payload: $p) { id } }\",\n"
    "               \"variables\": { \"p\": [{ \"where\": { \"id\": $o.id } }] } })\n"
    "    : $query({ \"statement\": \"mutation ($p: [AndonRequestCreatePayloadInput!]!) { createAndonRequest(payload: $p) { id } }\",\n"
    "               \"variables\": { \"p\": [{ \"create\": { \"type\": $n, \"source\": " + WID + " } }] } });\n"
    "  " + FLASH.replace("{T}", "$exists($o) ? $n & \" call canceled\" : $n & \" call raised\"").replace("{TONE}", "ok") + ";\n"
    "  " + CLOSE + "; $components.HelpRequests.fn.loadData()"), size=22, height="104px")
box(s, "helpSheet", "helpExtra", "column", padding=0, gap=G)  # Lab 12's andon widget goes here
# With Lab 12's widget in the sheet, a tap on its tile raises or clears the call inside the widget, which can't
# reach this page to close the sheet. So the page watches the widget's own list of this station's open calls (it
# reloads it after each tap): when the list changes while the sheet is open, the sheet closes and the band says so.
# A zero-height box whose style re-runs every 500 ms; it only reads, and writes the context only on a change.
box(s, "helpExtra", "andonWatch", padding=0, height="0px", flexGrow=False)
_aw = T(
    "( $w := $components.AndonCallWidget.components.StationCalls.data;\n"
    "  $exists($w.open) ? (\n"
    "    $sig := $join($sort([$w.open.id]), \",\"); $prev := $lookup($components.Screen.context, \"andonSig\");\n"
    "    $sig != $prev ? (\n"
    "      $components.Screen.fn.setContextValue(\"andonSig\", $sig);\n"
    "      $exists($prev) and $prev != \"-\" and " + SHEET + " = \"help\" ? (\n"
    "        " + FLASH.replace("{T}", "$count([$w.open]) > $count($split($prev, \",\")[$ != \"\"]) ? \"Andon call raised\" : \"Andon call resolved\"").replace("{TONE}", "ok") + ";\n"
    "        " + CLOSE + " ) ) );\n"
    "  { \"height\": \"0px\", \"overflow\": \"hidden\" } )", "andonWatchStyle")
_aw["__refreshInterval"] = 500
_aw["__dynamicFields"] = {"payload": None, "context": []}
s.design["andonWatch"]["props"]["style"] = _aw
gap(s, "helpSheet")
box(s, "helpSheet", "helpFoot", "row", padding=0, flexWrap=True, justifyContent="flex-end", style={"marginTop": "auto"})
big(s, "helpFoot", "helpDone", "HelpDone", "CANCEL", QUIET,
    [{"type": "transformation", "transformation": CLOSE}], size=22, height="88px", width=FOOT_W)

PANE_TAB = {'elsewhere': 1, 'reason': 2, 'resume': 3, 'scrap': 4, 'count': 5, 'help': 6, 'end': 7, 'signout': 8, 'endcheck': 9}  # the TabBar tab of each sheet (see PANES below)
# The rail: five fixed slots. Each holds the button its state needs, or nothing.
OPEN = lambda key: [{"type": "transformation", "transformation":
                     "($components.ScrapStepForm.fn.setValue(\"qty\", 1); $components.CountStepForm.fn.setValue(\"qty\", 1); $components.Screen.fn.setContextValue(\"pick\", " +
                     # the reason sheet opens with the reason already on the stop lit, so the operator sees what's saved
                     ("( $i := " + P + ".currentStateHistory.state.id; $i and $i != \"STOPPED\" ? $i : \"\" )" if key == "reason" else "\"\"") + "); "
                     "$components.Screen.fn.setContextValue(\"sheet\", \"" + key + "\"); $components.PanelPanes.fn.setTab(" + str(PANE_TAB[key]) + ")" +
                     ("; $components.ReasonTiles.fn.search()" if key == "reason" else
                      "; $components.ScrapTiles.fn.search()" if key == "scrap" else
                      "; $components.ResumeTiles.fn.search()" if key == "resume" else
                      "; $components.Screen.fn.setContextValue(\"andonSig\", \"-\"); $components.AndonCallWidget.components.StationCalls.fn.loadData(); $components.HelpRequests.fn.loadData(); $components.AndonTiles.fn.search()" if key == "help" else "") + ")"}]
# Core's unload with "complete" closes the order but can leave this machine's distribution Released with a negative
# balance (seen after counts ran far past the quantity), so a finished order never counts as next.
NEXT = ("( $p := " + P + "; $r := $p.distributions.edges.node[distributionStatusId = \"Released\" and balanceQuantity > 0 and\n"
        "    $not(workOrderProcess.workOrder.workOrderStatusId in [\"Complete\", \"Closed\", \"Cancelled\"])];\n"
        "  $sort($r, function($a, $b) { $a.dispatchSequence > $b.dispatchSequence })[0] )")
# The same choice from the records as they are now. A button reads the panel's list as it was at the click, and KEEP REST
# FOR LATER has put an order back in the queue since then. The made-up second id gets past the query cache.
NEXT_NOW = NEXT.replace(P + "; $r := $p.distributions.edges.node[", (
    "$query({ \"statement\": \"query ($w: WorkOrderProcessDistributionWhereInput) { workOrderProcessDistribution(where: $w, first: 500) "
    "{ edges { node { distributionStatusId balanceQuantity dispatchSequence workOrderProcess { workOrder { number workOrderStatusId } } } } } }\",\n"
    "    \"variables\": { \"w\": { \"workunitId\": { \"_in\": [" + WID + ", \"refresh-\" & $string($random())] }, \"distributionStatusId\": { \"_eq\": \"Released\" } } } });\n"
    "    $p := $p.data ? $p.data : $p; $r := $p.workOrderProcessDistribution.edges.node["))
assert NEXT_NOW != NEXT
START = (
    "  $loaded := " + PSO + ";\n"
    "  $next := " + NEXT + ";\n"
    "  $not($exists($loaded.id)) and $not($exists($next.id))\n"
    # The panel hears about its equipment's changes, not about a release, so its list can be older than the last release.
    "    ? ( $new := " + NEXT_NOW + ".workOrderProcess.workOrder.number;\n        " + RELOAD + ";\n"
    "        $new ? " + FLASH.replace("{T}", "$new & \" is released. Press START to run it.\"").replace("{TONE}", "ok") + "\n"
    "        : $showAlertDialog(\"No order is released to this equipment. Release one from Work Orders.\", " + ALERT + ") ) : (\n"
    "    " + then("($exists($loaded.id) ? true : $run(\"controlPanelWebFlow\", { \"REQUEST\": { \"ACTION\": \"DISPATCH\", \"DATA\": { \"id\": $next.id } } }))",
         then("$run(\"controlPanelWebFlow\", { \"REQUEST\": { \"ACTION\": \"RUN\", \"DATA\": { \"workunitId\": " + WID + " } } })",
              P + ".currentStateHistory.state.stateCategoryId != \"Running\" ? " + state_change("\"Running\"") + ";\n    " + RELOAD)) + " )")
# For equipment that isn't counted by a machine: stop the run, take the order off the machine, and set the machine Idle.
# Core's own unload asks its question in a small dialog; the sheet asks it with big buttons and calls Core's
# dispatchFunctions with the answer: "reset" puts the unmade balance back in the queue as Released, "complete" closes
# the order on this machine.
END_BY_HAND = (
    then("$run(\"controlPanelWebFlow\", { \"REQUEST\": { \"ACTION\": \"RUN\", \"DATA\": { \"workunitId\": " + WID + " } } })",
         then("($exists(" + PSO + ".workOrderProcessDistributionId) ? $run(\"dispatchFunctions\", { \"REQUEST\": { \"ACTION\": \"UNLOAD\",\n"
              "    \"DATA\": { \"id\": " + PSO + ".workOrderProcessDistributionId },\n"
              "    \"OPTIONS\": { \"CREATE_NEW_DISTRIBUTIONS\": $keep ? \"reset\" : \"complete\", \"CREATE_NEXT_PROCESS_DISTRIBUTIONS\": false } } }) : true)",
              "$done(\"Run ended\")")))


def ctx(name, expr):
    return "$components.Screen.fn.setContextValue(\"" + name + "\", " + expr + ")"


# Whether this machine's System 02 can end a run. A learner has machines from Lab 1 and builds System 02 in Lab 5, so the
# flow may be missing or not know END_RUN, and asking it would leave the order loaded. The handler that knows END_RUN
# keeps a run total on the machine's record from its first count for an order. Until that is there, the run ends by hand.
# The run total names the flow that keeps it, because a learner's System 02 has another id than the reference build's.
# If the record can't be read, the reference handler is asked, so that a failure is never taken for a missing handler.
CAN_END = (
    "  $can := function() {( $q := $query({ \"statement\": \"query ($w: String) { edgeMachine(where: { workunitId: { _eq: $w } }, first: 1) { edges { node { edgeState } } } }\",\n"
    "    \"variables\": { \"w\": " + WID + " } });\n"
    "    $q := $q.data ? $q.data : $q;\n"
    "    $h := $q.edgeMachine.edges[0].node.edgeState.run.handler;\n"
    "    $exists($q.edgeMachine) ? ($exists($h) ? $h : \"\") : \"mesDevCourseSysStandardSignalHandler\" )};\n")
# The message about how the run ended. $millis() is the moment of the click, and the end of a run takes several seconds
# of the 20 that a message stays; $moment() is the time now.
FLASH_NOW = FLASH.replace("$string($millis())", "$string($toMillis($moment().toISOString()))")
assert FLASH_NOW != FLASH


# What every end button runs, after a line of its own that says which order, whether the rest is kept, and whether to
# force it. Those are variables, not the screen's context: a click reads the context as it was before the click. On equipment that counts by itself, System 02 asks the machine for its final counters, books what is
# missing, and takes the order off when made and booked agree (or when the operator chose END ANYWAY). Any other answer
# opens the End check sheet with the order still loaded.
END_RUN = (
    "  $n := function($v) { $formatNumber($coalesce([$v, 0]), \"#,##0\") };\n"
    "  $units := function($c) { $n($c.good) & \" good, \" & $n($c.reject) & ($c.reject = 1 ? \" reject\" : \" rejects\") };\n"
    "  $done := function($text) {( " + state_change("\"Idle\"") + "; $next := " + NEXT_NOW + ".workOrderProcess.workOrder.number; " + CLOSE + ";\n"
    "    " + FLASH_NOW.replace("{T}", "$text & ($next ? \". Next up: \" & $next & \", press START\" : \"\")").replace("{TONE}", "ok") + ";\n"
    "    " + RELOAD + " )};\n"
    "  $byHand := function() {\n" + END_BY_HAND + " };\n"
    + CAN_END +
    "  $handler := $x.edge = true ? $can() : \"\";\n"
    "  $handler = \"\" ? $byHand() : (\n"
    "  " + CLOSE + "; " + FLASH.replace("{T}", "\"Checking the final count…\"").replace("{TONE}", "ok") + ";\n"
    "  $a := $executeFlow($handler, { \"ACTION\": \"END_RUN\", \"workunitId\": " + WID + ", \"outputId\": $output,\n"
    "    \"keep\": $keep, \"force\": $force, \"userId\": $metadata.user.id,\n"
    "    \"by\": $join([" + P + ".productionSetupOperators.edges.node.employeeFullName], \", \") });\n"
    "  $a := $exists($a.status) ? $a : $a.data;\n"
    "  $a.ended = true ? $done(\"Run ended\" & ($a.status != \"MATCH\" ? \", count not confirmed\" : \"\") & \". \" & $units($a.total) &\n"
    "      ($a.status = \"MATCH\" and $a.machineAsked ? \", confirmed by the equipment\" : \" recorded\"))\n"
    # With no answer from System 02 at all, END ANYWAY still takes the order off.
    "  : $a.status = \"NO_MACHINE\" or ($force and $not($exists($a.status))) ? $byHand()\n"
    "  : $a.status = \"GONE\" ? ( " + FLASH_NOW.replace("{T}", "\"This run has already ended\"").replace("{TONE}", "warn") + "; " + RELOAD + " )\n"
    "  : (\n"
    "    $off := $a.difference.good != 0 or $a.difference.reject != 0;\n"
    "    $counts := \"The equipment made \" & $units($a.made) & \". Recorded: \" & $units($a.booked) & \".\";\n"
    "    $min := $exists($a.lastCountAt) and $a.lastCountAt != null ? $floor(($millis() - $toMillis($a.lastCountAt)) / 60000) : null;\n"
    "    " + ctx("endTitle", "$a.status = \"DIFFERS\" ? \"The counts don't agree\" : $a.status = \"NO_ANSWER\" ? \"The equipment didn't answer\" : \"The run didn't end\"") + ";\n"
    "    " + ctx("endText", "( $a.status = \"DIFFERS\" ? $counts\n"
    "      : $a.status = \"NO_ANSWER\" ? ($min = null ? \"\" : \"Its last count was \" & ($min < 1 ? \"less than a minute\" : $string($min) & \" min\") & \" ago. \") &\n"
    "          ($off ? $counts : \"Recorded so far: \" & $units($a.total) & \".\")\n"
    "      : $exists($a.message) ? $a.message : \"The final count could not be checked.\" ) & \" The order is still loaded.\"") + ";\n"
    "    " + RELOAD + ";\n"
    "    " + ctx("sheet", "\"endcheck\"") + "; $components.PanelPanes.fn.setTab(" + str(PANE_TAB["endcheck"]) + ") ) )")


def END(keep):
    """The two answers to END RUN. The End check sheet needs them again, so they are also kept in the context."""
    return act("  $x := $components.Screen.context; $keep := " + ("true" if keep else "false") + "; $force := false; $output := " + PSO + ".id;\n"
               "  " + ctx("endKeep", "$keep") + "; " + ctx("endOutput", "$output") + ";\n" + END_RUN)


def END_AGAIN(force):
    return act("  $x := $components.Screen.context; $keep := $x.endKeep = true; $force := " + ("true" if force else "false") + "; $output := $x.endOutput;\n"
               + END_RUN)


SIGN_OUT = (
    "  $rows := " + P + ".productionSetupOperators.edges.node;\n"
    "  $mine := $rows[userId = $metadata.user.id];\n"
    "  $ids := $count($mine) > 0 ? $mine.id : $rows.id;\n"
    "  $map($ids, function($i) { $run(\"mesDevCourseScreenBadgeOut\", { \"id\": $i }) });\n"
    "  " + CLOSE + ";\n  " + RELOAD)
for key, title, hint, buttons in [
        ("end", "End this run?", "The order comes off this equipment and its counts stay recorded. Then press START on the rail to run the next released order.",
         [("KEEP REST FOR LATER", WARN, END(True)), ("ORDER FINISHED", STOP, END(False))]),
        ("signout", "Sign out of this equipment?", "The next operator signs in with their badge.",
         [("SIGN OUT", GO, SIGN_OUT)]),
        ("endcheck", "End check", "Try again asks the equipment once more. End anyway takes the order off now and marks its count as not confirmed.",
         [("TRY AGAIN", GO, END_AGAIN(False)), ("END ANYWAY", STOP, END_AGAIN(True))])]:
    sheet(s, key + "Sheet", title, hint, key)
    if key == "endcheck":
        # What the check found, in a small form of its own so that only these two lines redraw.
        form(s, "endcheckSheet", "endcheckForm", "EndCheck", "Workunit", wrap=False, auto=False, fields=["id"])
        box(s, "endcheckForm", "endcheckTexts", "column", padding=0, gap="0px")
        display(s, "endcheckTexts", "endcheckTitleText", "EndCheck", "", "$components.Screen.context.endTitle", path="endTitle", font="h5")
        display(s, "endcheckTexts", "endcheckText", "EndCheck", "", "$components.Screen.context.endText", path="endText", font="h6")
    gap(s, key + "Sheet")
    # Laid out right to left, so on a phone, where three buttons take two rows, the answers fill the first row and
    # Cancel drops below; on a wide screen they read Cancel, then the answers, at the right.
    box(s, key + "Sheet", key + "Foot", "row", padding=0, flexWrap=True, justifyContent="flex-start", gap=G,
        style={"marginTop": "auto", "flexDirection": "row-reverse"})
    for i, (label, color, body) in reversed(list(enumerate(buttons))):
        big(s, key + "Foot", key + "Confirm" + str(i or ""), key[0].upper() + key[1:] + "Confirm" + str(i or ""), label,
            color, body if isinstance(body, list) else act(body), size=22, height="88px", width=FOOT_W)
    big(s, key + "Foot", key + "Cancel", key[0].upper() + key[1:] + "Cancel", "CANCEL", QUIET,
        [{"type": "transformation", "transformation": CLOSE}], size=22, height="88px", width=FOOT_W)

# Open andon calls at this equipment: MES Core's andon requests, plus Lab 12's AndonCall once its widget is in the
# Andon sheet. The ANDON button wears the count as a badge, so a call raised at the station, on another device or
# from the andon board shows on the panel without opening the sheet.
ANDON_COUNT = ("( $count([$components.HelpRequests.data.open]) +"
               " $count([$components.AndonCallWidget.components.StationCalls.data.open]) )")


def andon_badge(s, parent, nid):
    """A red count in the button's top right corner, drawn as an SVG background (a Container shows no text). It sits
    first in the button's box, positioned over the button, and lets taps through to it. No calls, no badge."""
    svg = ("( $t := $string($n); $w := $length($t) > 1 ? 48 : 36;\n"
           "  \"data:image/svg+xml;charset=utf-8,\" & $encodeUrlComponent(\"<svg xmlns='http://www.w3.org/2000/svg' width='\" & $w & \"' height='36'>\" &\n"
           "  \"<rect x='1' y='1' width='\" & ($w - 2) & \"' height='34' rx='17' fill='#D32F2F' stroke='#FFFFFF' stroke-width='2'/>\" &\n"
           "  \"<text x='50%' y='50%' dy='.35em' text-anchor='middle' font-family='Roboto,Arial,sans-serif' font-size='19' font-weight='700' fill='#FFFFFF'>\" & $t & \"</text></svg>\") )")
    box(s, parent, nid, padding=0, height="0px", flexGrow=False)
    s.design[nid]["custom"]["elementName"] = nid[0].upper() + nid[1:]
    s.design[nid]["props"]["style"] = T(
        "( $n := " + ANDON_COUNT + ";\n"
        "  $n > 0 ? { \"position\": \"absolute\", \"top\": \"6px\", \"right\": \"6px\", \"zIndex\": 3, \"pointerEvents\": \"none\",\n"
        "    \"width\": ($n > 9 ? \"48px\" : \"36px\"), \"height\": \"36px\",\n"
        "    \"backgroundImage\": \"url(\\\"\" & " + svg + " & \"\\\")\", \"backgroundRepeat\": \"no-repeat\" }\n"
        "  : { \"display\": \"none\" } )", nid + "Style")


SLOTS = [
    # The button names the order it will start (the top released order, or the one still loaded), so the way on
    # after END RUN is plain.
    [("startRun", "StartRun", T("( $o := " + PSO + "; $n := $exists($o.id) ? $o.workOrderProcess.workOrder.number : " + NEXT + ".workOrderProcess.workOrder.number;\n  $n ? \"START \" & $n : \"START RUN\" )"), GO, act(START), ["idle"]),
     ("scrap", "ScrapButton", "SCRAP", STOP, OPEN("scrap"), ["running"]),
     ("setReason", "SetReason", "SET REASON", WARN, OPEN("reason"), ["down"])],
    [("callHelp1", "CallHelpIdle", "ANDON", WARN, OPEN("help"), ["idle"]),
     ("adjust", "AdjustCount", "ADJUST COUNT", QUIET, OPEN("count"), ["running"]),
     # A stop with no reason yet asks why before it resumes; a stop with a reason resumes at once.
     ("resume", "Resume", "RESUME", GO,
      act("  " + P + ".currentStateHistory.state.id = \"STOPPED\" ? " + OPEN("resume")[0]["transformation"] + " : (\n"
          "    " + then(state_change("\"Running\""), RELOAD) + " )"), ["down"])],
    [("callHelp3", "CallHelp", "ANDON", WARN, OPEN("help"), ["running", "down"])],
    [("stop", "StopButton", "STOP", STOP, act("  " + then(state_change("\"STOPPED\"", "\"Stopped from the control panel\""), RELOAD)), ["running"])],
    [("signOut", "SignOut", "SIGN OUT", QUIET, OPEN("signout"), ["idle"]),
     ("endRun", "EndRun", "END RUN", QUIET,
      OPEN("end"), ["running", "down"])],
]
for i, buttons in enumerate(SLOTS):
    slot = f"slot{i + 1}"
    box(s, "rail", slot, "column", padding=0, gap="0px", width="auto", height="auto", alignItems="stretch",
        # A fifth of the rail (FILL_H) less the gaps; the wrapper can't take a percentage of it, so this is in vh.
        # 96px tall beside the card; 80px on a phone, so the three rows under the card end above the status bar.
        style={"height": "max(" + SLOT_MIN + ", min(calc((100vh - 342px) / 5), " + WIDE + "))", "minHeight": SLOT_MIN,
               "width": "min(max(340px, calc(0px - " + WIDE + ")), calc(50cqw - " + G + " / 2))", "borderRadius": "6px",
               "boxSizing": "border-box", "overflow": "hidden"})
    # The dashed outline marks a slot that is empty in this state; signed out or with a sheet open, the whole rail
    # is empty, and five dashed boxes there read as broken, so the outline goes.
    s.design[slot]["props"]["style"] = T(
        "$merge([" + json.dumps(s.design[slot]["props"]["style"]) + ", { \"border\": ( $v := " + VIEW + "; $s := " + SHEET + ";"
        " $v in [\"idle\", \"running\", \"down\"] and ($not($exists($s)) or $s = \"\" or $s = null) ) ? \"1px dashed #2E2E2E\" : \"1px solid transparent\" }])",
        slot + "Style")
    for nid, ename, label, color, action, views in buttons:
        box(s, slot, nid + "Box", "column", padding=0, height="100%", alignItems="stretch", hidden=shown(views),
            # The badge's zero-height box sits above the button: no gap, so the button keeps its full height.
            **({"style": {"position": "relative"}, "gap": "0px"} if nid.startswith("callHelp") else {}))
        if nid.startswith("callHelp"):
            andon_badge(s, nid + "Box", nid + "Badge")
        big(s, nid + "Box", nid, ename, label, color, action)

# The card and every sheet live on their own tab of one TabBar (its tab strip clipped off), so each can be opened
# and edited on its own in the Fuuz designer: pick the tab, or set the bar's Default Tab Index. The actions that open
# and close a sheet switch the tab (fn.setTab); tabs stay mounted, so a switch is instant and nothing reloads. The
# order card and the sign-on pad share the first tab and swap by the view, as before. The sheets used to lie over the
# card, and on a phone over the rail too, so while a sheet is open the rail folds to nothing there and the card area
# takes its height.
PANES = [(["orderBox", "signOn"], "Order"), (["elsewhereSheet"], "Away"),
         (["reasonSheet"], "Reason"), (["resumeSheet"], "Resume"), (["scrapSheet"], "Scrap"),
         (["countSheet"], "Count"), (["helpSheet"], "Andon"), (["endSheet"], "End"), (["signoutSheet"], "Sign out"), (["endcheckSheet"], "End check")]
assert [n for ns, _ in PANES for n in ns] == s.design["left"]["nodes"], s.design["left"]["nodes"]
s.design["left"]["nodes"] = []
OPEN_SHEET = "( $s := " + SHEET + "; $exists($s) and $s != \"\" and $s != null )"
# An open sheet takes the rail's room on a phone too, but doesn't run past the bottom of the screen, down to 560px on a small phone, which every sheet needs (230px: the Fuuz
# header and status bar, and the page's top), so its buttons stay in sight and a long tile list scrolls inside it.
PANE_H = ("(" + OPEN_SHEET + " ? \"min(calc(" + LEFT_H + " + max(0px, min(268px + 2 * " + G
          + ", calc(0px - " + WIDE + ")))), max(calc(100vh - 230px), min(560px, calc(0px - " + WIDE + "))))\" : \"" + LEFT_H + "\")")
box(s, "left", "panesClip", "column", padding=0, gap="0px", height="100%", alignItems="stretch", flexGrow=True,
    style={"height": "100%", "overflow": "hidden"})
box(s, "panesClip", "panesShift", "column", padding=0, gap="0px", alignItems="stretch")
# Signed out, the rail is empty and the badge pad needs its room on a phone. Not capped at the screen: on a small one the
# page scrolls, and every key stays reachable.
SIGNED_OUT = "( " + VIEW + " = \"signon\" )"
PANE_H = ("(" + SIGNED_OUT + " ? \"calc(" + LEFT_H + " + max(0px, min(268px + 2 * " + G + ", calc(0px - " + WIDE
          + "))))\" : " + PANE_H + ")")
# The tab strip is lifted out of sight from the first frame, except in the designer, whose URL id is the screen
# version (mesCourseControlPanel-...) rather than an equipment id: there the strip shows and each pane can be picked.
s.design["panesShift"]["props"]["style"] = T("$not($contains($string($metadata.urlParameters.id), \"mesCourseControlPanel\")) ? { \"marginTop\": \"-48px\", \"height\": \"calc(100% + 48px)\" } : { \"height\": \"100%\" }", "panesShiftStyle")
pane_ids = tabs(s, "panesShift", "panes", "PanelPanes", [t for _, t in PANES])
s.design["panes"]["props"].update(tabWidth=47)  # all ten tabs fit a card in the designer
for (nids, _), tab in zip(PANES, pane_ids):
    # The tab's panel sizes to its content: give each tab the card area's height outright.
    s.design[tab]["props"].update(gap="0px", height="auto")
    s.design[tab]["props"]["style"] = T("{ \"height\": " + PANE_H + ", \"position\": \"relative\" }", tab + "Style")
    for nid in nids:
        s.design[tab]["nodes"].append(nid)
        s.design[nid]["parent"] = tab
        st = s.design[nid]["props"].get("style")
        if isinstance(st, dict):
            for k in ("position", "top", "left", "right", "zIndex", "minHeight"):
                st.pop(k, None)
            # A height of its own (100% of the tab's wrapper is no height): a long list of tiles then scrolls inside
            # the sheet and its buttons stay at the foot.
            st.update(height="100%", boxSizing="border-box", overflow="hidden")
            s.design[nid]["props"]["style"] = T("$merge([" + json.dumps(st) + ", { \"height\": " + PANE_H + " }])", nid + "PaneStyle")
        s.design[nid]["props"]["height"] = "100%"
        s.design[nid]["props"]["flexGrow"] = True
        if nid != "signOn":  # its tab shows it; no hidden rule, so the designer draws it too
            s.design[nid]["props"]["hidden"] = False
        else:  # it swaps with the order card by the view on the page; the designer shows both, one above the other
            h = s.design[nid]["props"]["hidden"]
            h["__transform"] = "$contains($string($metadata.urlParameters.id), \"mesCourseControlPanel\") ? false : " + h["__transform"]
# Under the sign-on pad the order card is only made invisible, never hidden: a frame whose page changes while its box is
# hidden (display: none) can come back blank, which happened after most sign-ins with a typed badge.
s.design["orderBox"]["props"]["style"] = T(
    "( $v := " + VIEW + "; $merge([{ \"height\": " + PANE_H + ", \"boxSizing\": \"border-box\", \"overflow\": \"hidden\" },\n"
    "  $v in [\"idle\", \"running\", \"down\"] or $contains($string($metadata.urlParameters.id), \"mesCourseControlPanel\") ? {} :\n"
    "  { \"visibility\": \"hidden\", \"position\": \"absolute\", \"top\": 0, \"left\": 0, \"width\": \"100%\" }]) )", "orderBoxStyle")
s.design["left"]["props"]["style"] = T(
    "$merge([" + json.dumps(s.design["left"]["props"]["style"]) + ", { \"height\": " + PANE_H + " }])", "leftStyle")
rail_st = dict(s.design["rail"]["props"]["style"], overflow="hidden", gap=G)
s.design["rail"]["props"]["style"] = T(
    "$merge([" + json.dumps(rail_st) + ", (" + OPEN_SHEET + " or " + SIGNED_OUT + ") ? { \"height\": \"max(0px, min(" + FILL_H + ", " + WIDE
    + "))\" } : {}])", "railStyle")
s.save("solution/screens")

# Lab 12's panel: a Fuuz substitute for the Machine Control Panel (SUBSTITUTES in tools/install.py), so every link to the
# panel opens it and the panel itself stays as the course ships it. It is the finished panel above with Lab 12's two
# changes, made here so it follows each change to the panel: the andon call widget in the Andon sheet, and the sheet's
# own tiles hidden, because the widget makes the calls now.
andon = copy.deepcopy(s.design)
andon["andonCallWidget"] = {
    "type": {"resolvedName": "ScreenWidget"}, "isCanvas": False, "displayName": "Widget",
    "props": {"screenId": "andonCallButton", "width": "100%", "height": "auto",
              "screenParams": {"__transform": "{ \"workunitId\": $metadata.urlParameters.id }",
                               "__dynamicFields": {"payload": None, "context": []}, "__cacheKey": "",
                               "__remote": False}},
    "custom": {"elementName": "AndonCallWidget"}, "parent": "helpExtra", "hidden": False,
    "nodes": [], "linkedNodes": {}}
andon["helpExtra"]["nodes"].append("andonCallWidget")
andon["andonTilesBox"]["props"]["hidden"] = True
andon["ROOT"]["custom"]["elementCounts"]["Widget"] = 1
write_screen("solution/core-extension/screens", s.name + "Andon", s.title, andon)
# ------------------------------------------------------------------ Line Setup (wire a new line to a PLC)
# A supervisor adds a line and its machines, connects a gateway device (a PLC or OPC UA server), browses its tags,
# wires each tag to a machine signal and watches the machine change state. System 03 does each step; Edge 05 is
# already listening to every subscription on each gateway device, so nothing is redeployed for a new line.
s = Screen("LineSetup", "Line Setup", page_load=None)
header(s, "Line setup", "Add a line and its equipment, connect its PLC through the gateway, wire tags to equipment "
       "signals, and watch the equipment change state from live data.")
LS = "$components.Screen.context"
LS_ALERT = "{ \"title\": \"Line setup\", \"icon\": \"x\", \"buttonColor\": \"red\" }"


def ls_act(body):
    """One transformation step. $run calls System 03; when it fails it shows the flow's message and returns null,
    so the body skips what follows. It never throws: a thrown error puts "A transform error occurred" in the bell."""
    return [{"type": "transformation", "transformation": (
        "(\n  $failed := " + FAILED + ";\n  $msg := " + MESSAGE + ";\n"
        "  $run := function($payload) {( $r := $executeFlow(\"mesDevCourseSysLineSetup\", $payload);\n"
        "    $failed($r) ? ($showAlertDialog($msg($r), " + LS_ALERT + "); null) :\n"
        "    ($components.Screen.fn.setContextValue(\"mapTick\", $millis()); $r) )};\n"
        + body + "\n)")}]


def use_line(id_expr):
    return ("$components.Screen.fn.setContextValue(\"lineId\", " + id_expr + ");\n  $wait(200);\n"
            "  $components.LineTable.fn.search(); $components.MachineTable.fn.search(); $components.WiredTable.fn.search(); "
            "$components.WatchCards.fn.search()")


# The line on show: the one picked on the page, else the route's line, else the newest line that isn't Line 1,
# else Line 1. Every table works it out itself too, so the first load doesn't wait for the page's context.
LINE_ID = ("(" + LS + ".lineId ? " + LS + ".lineId : $metadata.urlParameters.id ? $metadata.urlParameters.id : (\n"
           "  $l := $query({ \"statement\": \"query { workcenter(where: { productionLine: { _eq: true } }, first: 50) { edges { node { id code createdAt } } } }\" });\n"
           "  $n := ($l.data ? $l.data : $l).workcenter.edges.node;\n"
           "  $o := $sort($n[id != \"LINE1\"], function($a, $b) { $a.createdAt < $b.createdAt })[0];\n"
           "  $o ? $o.id : \"LINE1\" ))")
s.design["ROOT"]["props"]["pageLoadAction"] = "( $id := " + LINE_ID + ";\n  " + use_line("$id") + " )"
# Four steps, one tab each, with Back and Next at the foot of every step. The tabs stay mounted, so the equipment
# picked on step 1 and the tag picked on step 2 are still picked on step 3.
STEP_TABS = tabs(s, "ROOT", "lsSteps", "SetupSteps",
                 ["1 Equipment", "2 Wire tags", "3 Check", "4 Watch", "Map"], height="auto")
# 120px tabs fit side by side on a tablet (5 x 120 = 600px); a phone scrolls them, and Back and Next reach every step.
s.design["lsSteps"]["props"]["tabWidth"] = 120
# The space under the Fuuz header, the page's intro line and the step tabs, down to the status bar.
FULLH = "max(480px, calc(100vh - 250px))"
# Every step's card fills the monitor's height (never less than 480px), so switching tabs never moves the page
# and nothing scrolls on a normal monitor. A step taller than that (a phone) lets the page grow instead of
# scrolling inside the card.
# The extra bottom padding keeps Back and Next clear of the Fuuz status bar when a step grows past the screen (tablet, phone).
CARD_FIXED = {"minHeight": FULLH, "boxSizing": "border-box", "paddingBottom": "44px"}


def step_nav(card_id, step):
    """Back and Next for step 0..3: plain labeled buttons, Next in the primary color."""
    box(s, card_id, card_id + "Fill", padding=0, flexGrow=True)  # pushes Back and Next to the foot of the card
    box(s, card_id, card_id + "Nav", padding=0, gap="8px", justifyContent="flex-end")
    if step > 0:
        button(s, card_id + "Nav", card_id + "Back", card_id[2:] + "BackButton", "BACK",
               [{"type": "transformation", "transformation": f"$components.SetupSteps.fn.setTab({step - 1})"}],
               color="secondary")
    if step < 3:
        button(s, card_id + "Nav", card_id + "Next", card_id[2:] + "NextButton", "NEXT",
               [{"type": "transformation", "transformation": f"$components.SetupSteps.fn.setTab({step + 1})"}],
               color="primary")

# 1. Line and machines
card(s, STEP_TABS[0], "lsLineCard", style=CARD_FIXED)
section(s, "lsLineCard", "lsLineTitle", "Pick a line and its equipment",
        "Open a line, or add one, then add its equipment. Tick the equipment you want to wire next.")
LIST_H = "360px"
grid(s, "lsLineCard", "lsLineCols", 2, padding=0, min_cell="min(100%, 380px)", alignItems="start")
box(s, "lsLineCols", "lsLinesCol", "column", padding=0, gap="8px", alignItems="stretch")
box(s, "lsLineCols", "lsEquipCol", "column", padding=0, gap="8px", alignItems="stretch")
form(s, "lsLinesCol", "lsLH", "LinesHead", "Workcenter", auto=False)
display(s, "lsLH", "lsLHText", "LinesHead", "", "\"Lines\"", path="lhText", font="subtitle1")
s.design["lsLHText"]["props"].update(padding=0)
form(s, "lsLinesCol", "lsNew", "NewLineForm", "Workcenter", auto=False)
box(s, "lsNew", "lsNewRow", padding=0, flexWrap=True, gap="8px", alignItems="flex-end")
field(s, "lsNewRow", "lsLineCode", "TextInput", "NewLineForm", "lineCode", "New line code", "140px", padding=4)
field(s, "lsNewRow", "lsLineName", "TextInput", "NewLineForm", "lineName", "Line name", "200px", padding=4)
button(s, "lsNewRow", "lsAddLine", "AddLineButton", "ADD LINE", ls_act(
    "  $r := $run({ \"ACTION\": \"ADD_LINE\", \"code\": $components.NewLineForm.data.lineCode, \"name\": $components.NewLineForm.data.lineName });\n"
    "  $r ? (\n  $components.NewLineForm.fn.setValue(\"lineCode\", null); $components.NewLineForm.fn.setValue(\"lineName\", null);\n"
    "  $components.LineTable.fn.search();\n  " + use_line("$r.id") + " )"),
    disabled="$not($components.NewLineForm.data.lineCode and $components.NewLineForm.data.lineName)")
table(s, "lsLinesCol", "lsLines", "LineTable", "Workcenter", sort=("code", "asc"), height=LIST_H,
      parameters="{ \"filter\": { \"productionLine\": { \"_eq\": true } } }")
OPEN_LINE = {"__transform": ("( $on := data.id = " + LS + ".lineId;\n  { \"fontWeight\": $on ? 700 : 400, "
                            "\"boxShadow\": $on ? \"inset 4px 0 0 " + ACCENT_HEX + "\" : \"none\" } )"),
             "__dynamicFields": {"payload": ["data.id"], "context": ["components.Screen.context"]},
             "__cacheKey": "lsOpenLine", "__remote": False}
col(s, "lsLines", "lsLCode", "code", "Line", width=90)
s.design["lsLCode"]["props"]["style"] = OPEN_LINE
col(s, "lsLines", "lsLName", "name", "Name", width=160, flex=True)
s.design["lsLName"]["props"]["style"] = dict(OPEN_LINE, __transform=OPEN_LINE["__transform"].replace("\"boxShadow\": $on ? \"inset 4px 0 0 " + ACCENT_HEX + "\" : \"none\"", "\"x\": 0"))
menu_col(s, "lsLines", "lsLMenu", [{"title": "Open line", "action": [
    {"type": "transformation", "transformation": "( " + use_line("$$.rowData.id") + " )"}]},
    {"title": "Delete line", "action": ls_act(
    "  $row := $$.rowData;\n"
    "  $showConfirmDialog(\"Delete line \" & $row.code & \"? This can't be undone.\", { \"title\": \"Delete line\", \"buttonColor\": \"red\" }) ? (\n"
    "    $run({ \"ACTION\": \"DELETE_LINE\", \"lineId\": $row.id });\n"
    "    $components.LineTable.fn.search();\n"
    "    " + LS + ".lineId = $row.id ? (" + use_line("null") + ") : null ) : null")}], width=56)
form(s, "lsEquipCol", "lsOn", "LineShown", "Workcenter", auto=False)
display(s, "lsOn", "lsOnText", "LineShown", "", "\"Equipment on \" & " + LINE_ID,
        path="onText", font="subtitle1")
s.design["lsOnText"]["props"].update(padding=0)
form(s, "lsEquipCol", "lsNewM", "NewMachineForm", "Workunit", auto=False)
box(s, "lsNewM", "lsNewMRow", padding=0, flexWrap=True, gap="8px", alignItems="flex-end")
field(s, "lsNewMRow", "lsMCodeIn", "TextInput", "NewMachineForm", "machineCode", "New equipment code", "170px", padding=4)
field(s, "lsNewMRow", "lsMNameIn", "TextInput", "NewMachineForm", "machineName", "Equipment name", "200px", padding=4)
button(s, "lsNewMRow", "lsAddM", "AddMachineButton", "ADD EQUIPMENT", ls_act(
    "  $r := $run({ \"ACTION\": \"ADD_MACHINE\", \"lineId\": " + LS + ".lineId, \"code\": $components.NewMachineForm.data.machineCode, "
    "\"name\": $components.NewMachineForm.data.machineName });\n"
    "  $r ? (\n  $components.NewMachineForm.fn.setValue(\"machineCode\", null); $components.NewMachineForm.fn.setValue(\"machineName\", null);\n"
    "  $components.MachineTable.fn.search(); $components.WatchCards.fn.search() )"),
    disabled="$not(" + LS + ".lineId and $components.NewMachineForm.data.machineCode and $components.NewMachineForm.data.machineName)")
table(s, "lsEquipCol", "lsMachines", "MachineTable", "Workunit", selectable="single", height=LIST_H,
      parameters="{ \"filter\": { \"id\": { \"_eq\": \"-1\" } } }")
s.design["lsMachines"]["props"]["query"]["dataTransform"] = {"transform": (
    "( $id := " + LINE_ID + "; $id ? $query({ \"statement\": \"query ($l: String) { workunit(where: { workcenterId: { _eq: $l } }, first: 50) "
    "{ edges { node { id code name } } } }\", \"variables\": { \"l\": $id } }).workunit.edges.node^(code) : [] )"), "remote": True}
col(s, "lsMachines", "lsMCode", "code", "Equipment", width=100)
col(s, "lsMachines", "lsMName", "name", "Name", width=150, flex=True)
menu_col(s, "lsMachines", "lsMMenu", [{"title": "Delete equipment",
    "action": ls_act(
    "  $row := $$.rowData;\n"
    "  $showConfirmDialog(\"Delete equipment \" & $row.code & \"? This can't be undone.\", { \"title\": \"Delete equipment\", \"buttonColor\": \"red\" }) ? (\n"
    "    $run({ \"ACTION\": \"DELETE_MACHINE\", \"machineId\": $row.id });\n"
    "    $components.MachineTable.fn.search(); $components.WatchCards.fn.search() ) : null")}])

step_nav("lsLineCard", 0)

# 2. Connect: a gateway device and its tags
card(s, STEP_TABS[1], "lsDevCard", style=CARD_FIXED)
section(s, "lsDevCard", "lsDevTitle", "Connect the PLC and wire its tags",
        "Pick a device on the Fuuz gateway and browse its tags. Pick a subscribed tag, then say which signal it is. "
        "A number state uses the ControlLogix codes (0 stopped, 1 running, 2 idle, 3 starved, 4 blocked, 5 faulted); a bit means running.")
form(s, "lsDevCard", "lsDev", "DeviceForm", "Device", auto=False)
box(s, "lsDev", "lsDevRow", padding=0, flexWrap=True, gap="8px", alignItems="flex-end")
select(s, "lsDevRow", "lsDevice", "DeviceForm", "device", "Gateway device", "Device", "name", width="260px")
s.design["lsDevice"]["props"]["padding"] = 4
button(s, "lsDevRow", "lsBrowse", "BrowseButton", "BROWSE TAGS", ls_act(
    "  $r := $run({ \"ACTION\": \"BROWSE\", \"deviceId\": $components.DeviceForm.data.device.id });\n"
    "  $r ? (\n  $components.Screen.fn.setContextValue(\"browse\", { \"deviceId\": $r.deviceId, \"driver\": $r.driver, \"tags\": $r.tags });\n"
    "  $wait(200); $components.TagTable.fn.search() )"),
    disabled="$not($components.DeviceForm.data.device.id)")
table(s, "lsDevCard", "lsTags", "TagTable", "Device", selectable="single", height="300px",
      parameters="{ \"filter\": { \"id\": { \"_eq\": \"-1\" } } }")
s.design["lsTags"]["props"]["query"]["dataTransform"] = {"transform": (
    "( $b := " + LS + ".browse;\n"
    "  $w := $b.deviceId ? $query({ \"statement\": \"query ($d: String) { edgeTagMap(where: { deviceId: { _eq: $d } }, first: 2000) { edges { node { address signal edgeMachineId } } } }\", "
    "\"variables\": { \"d\": $b.deviceId } }).edgeTagMap.edges.node : [];\n"
    "  $b.tags ? $map($b.tags, function($t, $i) {( $m := $w[address = $t.address][0];\n"
    "    $merge([$t, { \"id\": $string($i), \"deviceId\": $b.deviceId, \"wired\": $m ? $m.edgeMachineId & \"  ·  \" & $m.signal : \"\" }]) )}) : [] )"),
    "remote": True}
# The rows come from the browse, not from the Device model: columns show them through data transforms. A column
# writes what it shows back to its own path, so none may use id: AG Grid keys the rows on it, and a status text
# there gave many rows the same key ("could not find row id=Not subscribed").
col(s, "lsTags", "lsTAddr", "name", "Tag", width=220, flex=True,
    data="data.address & (data.dataType ? \"  \u00b7  \" & data.dataType : \"\")")
col(s, "lsTags", "lsTWired", "description", "Wired to", width=170, data="data.wired",
    style="{ \"fontWeight\": 700 }")
col(s, "lsTags", "lsTSub", "deviceDriverId", "On the gateway", width=150,
    data="data.subscribed ? \"Subscribed\" : data.lab ? \"Used by the labs\" : \"Not subscribed\"",
    style="{ \"color\": data.subscribed ? \"" + OK_GREEN + "\" : \"" + SUB + "\", \"fontWeight\": data.subscribed ? 700 : 400 }")

MSEL = "$components.MachineTable.selectedRows[0]"
TSEL = "$components.TagTable.selectedRows[0]"
form(s, "lsDevCard", "lsWirePick", "WirePick", "Workunit", auto=False)
display(s, "lsWirePick", "lsPick", "WirePick", "",
        "( $m := " + MSEL + "; $t := " + TSEL + "; $line := " + LINE_ID + ";\n"
        "  $m and $line = \"LINE1\" ? $m.code & \" is on Line 1, which the labs' Edge flows already feed. Add a line and its equipment on step 1 to wire tags here.\" :\n"
        "  $m and $t and $t.lab ? $t.address & \" already feeds Line 1 through the labs' Edge flows. Pick a tag marked Subscribed.\" :\n"
        "  $m and $t and $not($t.subscribed) ? $t.address & \" isn't in the Line Setup tag pool. Pick a tag marked Subscribed.\" :\n"
        "  $m and $t and $t.wired ? $t.address & \" is already wired to \" & $t.wired & \". Unwire it on step 3 first.\" :\n"
        "  $m and $t ? \"Wire \" & $t.address & \"  to  \" & $m.code & \" as:\" :\n"
        "  $m ? \"Pick a tag marked Subscribed to wire to \" & $m.code : $t ? \"Tick equipment on step 1 first\" : \"Tick equipment on step 1, then pick a tag above\" )",
        path="pickText", font="subtitle1")
s.design["lsPick"]["props"].update(padding=0)
box(s, "lsDevCard", "lsWireBtns", padding=0, flexWrap=True, gap="8px")
for nid, ename, label, sig in [("lsWState", "WireStateButton", "AS STATE", "STATE"),
                               ("lsWGood", "WireGoodButton", "AS GOOD COUNT", "GOOD_COUNT"),
                               ("lsWReject", "WireRejectButton", "AS REJECT COUNT", "REJECT_COUNT"),
                               ("lsWFault", "WireFaultButton", "AS FAULT CODE", "FAULT")]:
    preset = ("( $d := " + TSEL + ".dataType; $d in [\"BOOL\", \"Boolean\"] ? \"running-bit\" : "
              "$contains($lowercase(" + TSEL + ".deviceId), \"s7\") ? \"s7-state\" : \"logix-state\" )"
              if sig == "STATE" else "null")
    button(s, "lsWireBtns", nid, ename, label, ls_act(
        "  $run({ \"ACTION\": \"WIRE\", \"machineId\": " + MSEL + ".id, \"signal\": \"" + sig + "\", \"deviceId\": " + TSEL + ".deviceId, "
        "\"address\": " + TSEL + ".address, \"dataType\": " + TSEL + ".dataType, \"preset\": " + preset + " });\n"
        "  $components.WiredTable.fn.search(); $components.TagTable.fn.search(); $components.WatchCards.fn.search()"),
        disabled="( $t := " + TSEL + "; $not(" + MSEL + ".id and $t.address and $t.subscribed and $not($t.wired)) or " + LINE_ID + " = \"LINE1\" )",
        color="primary")
step_nav("lsDevCard", 1)

# 3. Wire: the picked tag to the picked machine, as one signal
card(s, STEP_TABS[2], "lsWireCard", style=CARD_FIXED)
section(s, "lsWireCard", "lsWireTitle", "Check the wiring",
        "Every tag wired on this line, with the last value the PLC sent. A wiring mistake shows up here: unwire it and wire it again on step 2.")
table(s, "lsWireCard", "lsWired", "WiredTable", "EdgeTagMap", height="420px", parameters="{ \"filter\": { \"id\": { \"_eq\": \"-1\" } } }")
s.design["lsWired"]["props"]["query"]["dataTransform"] = {"transform": (
    "( $id := " + LINE_ID + "; $id ? $query({ \"statement\": \"query ($l: String) { edgeTagMap(where: { edgeMachine: { workunit: { workcenterId: { _eq: $l } } } }, first: 100) "
    "{ edges { node { id signal deviceId address lastValue lastSeenAt edgeMachineId } } } }\", \"variables\": { \"l\": $id } }).edgeTagMap.edges.node^(edgeMachineId, signal) : [] )"),
    "remote": True}
s.design["lsWired"]["props"]["query"]["dataSubscription"] = {
    "enabled": True, "topics": [{"topic": "mes.lineSetupTag"}], "valueTransform": throttled("Wired", "$components.WiredTable.fn.search()", 1000)}
col(s, "lsWired", "lsWMachine", "edgeMachineId", "Equipment", width=100)
col(s, "lsWired", "lsWSignal", "signal", "Signal", width=130)
col(s, "lsWired", "lsWTag", "address", "Tag", width=160, flex=True)
col(s, "lsWired", "lsWValue", "lastValue", "Live value", width=110,
    style="{ \"fontWeight\": 700, \"color\": \"" + OK_GREEN + "\" }")
col(s, "lsWired", "lsWSeen", "lastSeenAt", "Updated", width=120,
    data="$not($contains($string(data.lastSeenAt), \"T\")) ? (data.lastSeenAt ? data.lastSeenAt : \"No value yet\") : $moment(data.lastSeenAt).tz($metadata.settings.TimeZone).format(\"MMM D, HH:mm:ss\")",
    fields=["lastSeenAt"])
menu_col(s, "lsWired", "lsWMenu", [{"title": "Unwire tag", "action": ls_act(
    "  $run({ \"ACTION\": \"UNWIRE\", \"id\": $$.rowData.id }) ? $components.WiredTable.fn.search()")}])

step_nav("lsWireCard", 2)

# 4. Watch: each piece of equipment's live PLC state (from its wired tags, the moment it changes) and its MES Core
# state, which follows once System 02 has handled the signal. Down equipment sorts first, so a line of dozens
# still shows what needs attention at the top.
WATCH_DATA = (
    "( $id := " + LINE_ID + ";\n"
    "  $r := $id ? $query({ \"statement\": \"query ($l: String) { workunit(where: { workcenterId: { _eq: $l } }, first: 500) "
    "{ edges { node { id code name currentStateHistory { occurAt state { name } } } } } "
    "edgeTagMap(where: { edgeMachine: { workunit: { workcenterId: { _eq: $l } } } }, first: 2000) "
    "{ edges { node { edgeMachineId signal lastValue valueMap } } } }\", \"variables\": { \"l\": $id } }) : {};\n"
    "  $maps := $r.edgeTagMap.edges.node;\n"
    "  $NAMES := { \"EXECUTE\": \"Running\", \"IDLE\": \"Idle\", \"STOPPED\": \"Stopped\", \"SUSPENDED\": \"Starved or blocked\", "
    "\"HELD\": \"Held\", \"ABORTED\": \"Aborted\", \"true\": \"Running\", \"false\": \"Stopped\" };\n"
    "  $r.workunit.edges.node.(\n"
    "    $w := $;\n"
    "    $st := $maps[edgeMachineId = $w.id and signal = \"STATE\"][0];\n"
    "    $fc := $maps[edgeMachineId = $w.id and signal = \"FAULT\"][0];\n"
    "    $std := $st.lastValue ? ($m := $lookup($st.valueMap ? $st.valueMap : {}, $st.lastValue); $exists($m) ? $string($m) : $st.lastValue) : null;\n"
    "    $fault := $fc and $fc.lastValue and $fc.lastValue != \"0\" ? $fc.lastValue : null;\n"
    "    $plc := $fault ? \"Faulted  ·  code \" & $fault : $std ? ($n := $lookup($NAMES, $std); $exists($n) ? $n : $std) : null;\n"
    "    $shown := $plc ? $plc : $w.currentStateHistory.state.name;\n"
    "    $merge([$w, { \"plc\": $plc, \"shown\": $shown ? $shown : \"No state yet\",\n"
    "      \"rank\": $not($shown) ? 1 : $contains($shown, /^Running/) ? 2 : 0 }])\n"
    "  )^(rank, code) )")
WATCH_TONE = "$card.data.plc ? $card.data.plc : $card.data.currentStateHistory.state.name"
card(s, STEP_TABS[3], "lsWatchCard", style=CARD_FIXED)
section(s, "lsWatchCard", "lsWatchTitle", "Watch it run",
        "Each tile shows the PLC's state the moment a wired tag changes, with MES Core's state below it. "
        "Equipment that is down sorts first.")
s.add("lsWatchCard", "lsWatch", "Cards", "WatchCards", width="max(calc(25% - 9px), min(calc(50% - 6px), calc((900px - 100%) * 999)), min(100%, calc((480px - 100%) * 999)))",
      height="auto", query={"api": "Application", "model": "Workunit", "query": None, "dataPath": "edges",
      "dataTransform": {"transform": WATCH_DATA, "remote": True},
      "dataSubscription": subscription(WORKUNIT_TOPIC + ["mes.lineSetupTag"],
                                       throttled("Watch", "$components.WatchCards.fn.search()", 1000)),
      "autoLoad": True, "fields": ["id"], "parameters": "{ \"filter\": { \"id\": { \"_eq\": \"-1\" } } }"},
      flexDirection="row", flexWrap=True, alignItems="stretch", justifyContent="flex-start", padding=0, margin=0,
      gap="12px", flexGrow=False, shadow=False, borderRadius=0)
box(s, "lsWatch", "lsCard", "column", padding=10, gap="2px", alignItems="stretch",
    style=T(HOME_PILL.replace("$card.data.currentStateHistory.state.name", WATCH_TONE)
            .replace("\"padding\": \"14px 16px\"", "\"padding\": \"12px 14px\", \"minHeight\": \"108px\", \"boxSizing\": \"border-box\""), "lsCardPill"))
display(s, "lsCard", "lsCardName", "WatchCards", "", "$card.data.code & \"  ·  \" & $card.data.name", path="nameText", font="caption")
display(s, "lsCard", "lsCardState", "WatchCards", "", "$card.data.shown", path="stateText", font="h6")
display(s, "lsCard", "lsCardSince", "WatchCards", "",
        "( $c := $card.data.currentStateHistory; $m := $floor(($toMillis($now()) - $toMillis($c.occurAt)) / 60000);\n"
        "  $c.state.name ? \"MES Core: \" & $c.state.name & \" for \" & ($m < 1 ? \"under a minute\" : $m < 60 ? $string($m) & \" min\" : "
        "$string($floor($m / 60)) & \" h \" & $string($m % 60) & \" min\") : \"MES Core: no state yet\" )",
        path="sinceText", font="caption", clock=60000)
for nid in ("lsCardName", "lsCardState", "lsCardSince"):
    s.design[nid]["props"].update(padding=0, formElement=None)
step_nav("lsWatchCard", 3)

# Map: a wiring matrix (tools/dashboards/line-map.html): KPI tiles, then one row per piece of equipment with a cell
# per signal (wired tag, Edge flow or not wired) and where its data comes from (Scott's pick, 12-10 22:21Z).
# Any change made on the steps (add, wire, unwire, delete) bumps mapTick, which redraws it.
MAP_Q = """query {
  deviceGateway(first: 50) { edges { node { id name } } }
  deviceGatewayDevice(first: 500) { edges { node { deviceGatewayId deviceId } } }
  device(first: 500) { edges { node { id name deviceDriver { name } } } }
  edgeTagMap(first: 2000) { edges { node { id deviceId address signal lastValue lastSeenAt edgeMachineId } } }
  workunitDevice(first: 2000) { edges { node { workunitId deviceId } } }
  edgeMachine(first: 2000) { edges { node { id edgePath edgeState } } }
  workcenter(where: { productionLine: { _eq: true } }, first: 200) { edges { node { id code name } } }
  state(first: 500) { edges { node { id name } } }
  workunit(where: { workcenter: { productionLine: { _eq: true } } }, first: 2000) {
    edges { node { id code name workcenterId currentStateHistory { state { name } } } } }
}"""
card(s, STEP_TABS[4], "lsMapCard", style=dict(CARD_FIXED, paddingBottom="16px"))  # no Back and Next on the map
section(s, "lsMapCard", "lsMapTitle", "Wiring",
        "Each piece of equipment and its four signals: what is wired, where the data comes from, and the last value.")
dashboard(s, "lsMapCard", "lsMap", "line-map", MAP_Q, "{}", "{ \"tick\": " + LS + ".mapTick }",
          height="calc(" + FULLH + " - 74px)")
s.save("solution/screens")

# ------------------------------------------------------------------ Course Data (Starter package)
# Line 1's sample history (ids TEST-): how much there is, and buttons to load what's missing, reset it or remove it.
# Each button asks first, then runs System flow Course Data 01 with $executeFlow and shows its answer.
SAMPLE_COUNTS = ("( $r := $query({ \"statement\": \"query { s: workunitStateHistory(where: { id: { _startsWith: \\\"TEST-\\\" } }, "
                 "readPreference: primaryPreferred) { total } p: productionHistory(where: { id: { _startsWith: \\\"TEST-\\\" } }, "
                 "readPreference: primaryPreferred) { total } f: workunitStateHistory(where: { id: { _startsWith: \\\"TEST-\\\" } }, first: 1, "
                 "orderBy: [{ field: occurAt, direction: asc }], readPreference: primaryPreferred) { edges { node { occurAt } } } }\" });\n"
                 "  $components.Screen.fn.setContextValue(\"counts\", { \"states\": $r.s.total, \"counts\": $r.p.total,\n"
                 "    \"from\": $r.f.edges[0].node.occurAt }) )")
# Which lab models are deployed (System flow Course Data 03): the lab record buttons stay off until they are.
LAB_STATUS = ("( $l := $executeFlow(\"mesCourseDataLabRecords\", { \"ACTION\": \"status\" });\n"
              "  $components.Screen.fn.setContextValue(\"labs\", $exists($l.ready) ? $l.ready : $l.data.ready) )")
s = Screen("CourseData", "Course Data", page_load="(\n" + SAMPLE_COUNTS + ";\n" + LAB_STATUS + "\n)")
header(s, "Course data", "Start here: sample history for Line 1, so every screen has data before your own line runs.")
card(s, "ROOT", "aboutCard")
section(s, "aboutCard", "aboutTitle", "Sample history",
        "Equipment states, good counts and scrap with reasons on M1 to M4, in MES Core's own history: a week to start, "
        "up to 30 days. Every sample record's id starts with TEST-, so you can always tell it from what your line records, "
        "and Reset and Remove never touch your own records.")
C = "$components.Screen.context.counts"
form(s, "aboutCard", "kpis", "CourseDataKpis", "Workunit", auto=False)
grid(s, "kpis", "kpiRow", 3, padding=0, min_cell="220px")
kpi(s, "kpiRow", "kStates", "CourseDataKpis", "SAMPLE STATES", f"$exists({C}.states) ? $formatNumber({C}.states, \"#,##0\") : \"-\"", "statesText")
kpi(s, "kpiRow", "kCounts", "CourseDataKpis", "SAMPLE COUNTS", f"$exists({C}.counts) ? $formatNumber({C}.counts, \"#,##0\") : \"-\"", "countsText")
kpi(s, "kpiRow", "kFrom", "CourseDataKpis", "STARTS",
    f"$exists({C}.from) ? $fromMillis($toMillis({C}.from), \"[Y0001]-[M01]-[D01] [H01]:[m01]\") : \"No sample data\"", "fromText")
# Adding history on the left; the two that delete it on the right, set apart (their confirm dialogs carry the warning color; a red button read below 4.5:1).
box(s, "aboutCard", "buttons", padding=0, gap="8px 16px", justifyContent="space-between", flexWrap=True)
box(s, "buttons", "addButtons", padding=0, gap="8px", width="auto")
box(s, "buttons", "dropButtons", padding=0, gap="8px", width="auto")


def sample_action(action, title, question, color, icon):
    """Confirm (the dialog's title names the action, its button carries the action's icon), run the flow, then
    show the flow's summary in a snackbar and in the result line."""
    return [{"type": "confirmation", "title": title, "message": T(json.dumps(question + " Press " + icon[1] +
                                                                          " to go ahead, or X to cancel.")),
             "submitIcon": {"icon": icon[0], "variant": "solid"}, "buttonColor": color},
            {"type": "transformation", "transformation": (
                "(\n  $r := $executeFlow(\"mesCourseDataSampleHistory\", { \"ACTION\": \"" + action + "\" });\n"
                "  $m := $exists($r.message) ? $r.message : $r.data.message;\n"
                "  $components.Screen.fn.setContextValue(\"last\", $exists($m) ? $m : \"Done.\");\n"
                "  " + SAMPLE_COUNTS + "\n)")},
            {"type": "message", "title": title.rstrip("?"), "message": T("$components.Screen.context.last"),
             "severity": "success"}]


button(s, "addButtons", "loadButton", "GenerateButton", "Generate",
       sample_action("load", "Generate sample history?",
                     "Generate sample history for Line 1, from the last week up to now, wherever it's missing?",
                     "primary", ("check", "the check")))
button(s, "addButtons", "moreButton", "MoreButton", "Add a week",
       sample_action("more", "Add a week of sample history?",
                     "Add one more week of sample history before the oldest sample day (up to 30 days)?",
                     "primary", ("plus", "the plus")),
       color="secondary")
button(s, "dropButtons", "resetButton", "ResetButton", "Reset",
       sample_action("reset", "Reset sample history?",
                     "Delete all sample history and generate a fresh week up to now? Your own records stay. "
                     "Flows you built on new state or production records run for each sample record.",
                     "amber", ("rotate", "the arrow")), color="secondary")
button(s, "dropButtons", "removeButton", "RemoveButton", "Remove",
       sample_action("remove", "Remove sample history?",
                     "Delete all sample history? Your own records stay. Equipment showing a sample state loses "
                     "it until they run again.", "error", ("trash", "the trash can")), color="secondary")
form(s, "aboutCard", "result", "CourseDataResult", "Workunit", auto=False)
display(s, "result", "lastText", "CourseDataResult", "", "$components.Screen.context.last", path="lastText", font="body1")

# Lab records: rows a lab needs once its models exist, so no lab asks anyone to run a script.
LABS = "$components.Screen.context.labs"
card(s, "ROOT", "labCard")
section(s, "labCard", "labTitle", "Lab records",
        "Rows two labs ask for once you've built their models. Each button stays off until its models are deployed, "
        "adds only what's missing, and never changes a row you made.")
form(s, "labCard", "labInfo", "CourseDataLabs", "Workunit", auto=False)
display(s, "labInfo", "equipInfo", "CourseDataLabs", "LAB 1: LINE 1 EQUIPMENT",
        "\"One EdgeMachine row per machine: M1 and M2 STANDARD, M3 and M4 MAPPED, each with its edge path. \" & "
        f"({LABS}.equipment = true ? \"Ready: EdgeMachine is deployed.\" : \"Off until you deploy EdgeMachine.\")",
        path="equipInfo", font="body1")
display(s, "labInfo", "traceInfo", "CourseDataLabs", "LAB 12C: THE TRACED ORDER",
        "\"Order WO-TRACE-1 and finished lot FG-1208-01 with its material lots, suppliers, quality checks and the cap "
        "feeder stop on M2, for the trace queries. \" & "
        f"({LABS}.traced = true ? \"Ready: the lot models are deployed.\" : "
        "\"Off until you deploy MaterialLot, ProductionLot and MaterialConsumption.\")",
        path="traceInfo", font="body1")
box(s, "labCard", "labButtons", padding=0, gap="8px")


def lab_action(action, title, question):
    """Confirm, run Course Data 03, then show its answer and refresh which buttons are on."""
    return [{"type": "confirmation", "title": title, "message": T(json.dumps(question + " Press the check to go ahead, "
                                                                          "or X to cancel.")),
             "submitIcon": {"icon": "check", "variant": "solid"}, "buttonColor": "primary"},
            {"type": "transformation", "transformation": (
                "(\n  $r := $executeFlow(\"mesCourseDataLabRecords\", { \"ACTION\": \"" + action + "\" });\n"
                "  $m := $exists($r.message) ? $r.message : $r.data.message;\n"
                "  $components.Screen.fn.setContextValue(\"labMessage\", $exists($m) and $m != \"\" ? $m : \"Done.\");\n"
                "  " + LAB_STATUS + "\n)")},
            {"type": "message", "title": title.rstrip("?"), "message": T("$components.Screen.context.labMessage"),
             "severity": "success"}]


button(s, "labButtons", "equipButton", "AddEquipmentButton", "Add Lab 1 equipment",
       lab_action("equipment", "Add Lab 1 equipment?",
                  "Add an EdgeMachine row for each Line 1 machine that doesn't have one yet (M1 to M4, with their edge "
                  "paths and integration profiles)?"),
       disabled=f"$not({LABS}.equipment = true)")
button(s, "labButtons", "traceButton", "LoadTracedOrderButton", "Load the Lab 12c traced order",
       lab_action("traced", "Load the Lab 12c traced order?",
                  "Load order WO-TRACE-1, finished lot FG-1208-01, its material lots and consumptions, quality checks "
                  "and state history? Records already there stay as they are."),
       disabled=f"$not({LABS}.traced = true)", color="secondary")
form(s, "labCard", "labResult", "CourseDataLabResult", "Workunit", auto=False)
display(s, "labResult", "labText", "CourseDataLabResult", "", "$components.Screen.context.labMessage", path="labText",
        font="body1")
s.save("solution/course-data/screens")

# Optional: Line 1's screens for the Ignition add-on (solution/ignition).
line1_screens.build(sys.modules[__name__], "solution/ignition/screens")
print("ok")
