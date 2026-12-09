"""Install a restyled course copy of MES Core's IP SubAssy control panel into a Fuuz application.

MES Core's screen is read from the application it is installed in, so no MES Core source lives in this repository.
The copy keeps every element, flow and action of the original and changes only its look, so it matches the
course screens: no black kiosk background, paper cards instead of hard borders, the platform's own text colors,
the shared UI kit's status colors, and a readable sign-in prompt. MES Core's own screen is left as it ships.

    FUUZ_API_TOKEN=... python3 tools/core_restyle.py

Opens at /mesDevCourse/controlPanel/<workunit id>; the course Production Home links each machine to it.
"""
import copy
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from install import Api, version_then_deploy  # noqa: E402

SOURCE = "controlPanelIpSubAssy"
TARGET = {"id": "mesCourseControlPanel", "name": "Machine Control Panel", "moduleId": "mesDevCourse"}
ROUTE = {"id": "mesDevCourseControlPanelRoute", "title": "Control Panel", "path": "/mesDevCourse/controlPanel/:id",
         "screenId": TARGET["id"], "moduleId": "mesDevCourse", "isMenuAccessible": False}

# MES Core's literal colors to the shared UI kit's status colors (light-theme graphics, which carry white text).
COLORS = {"#ff0000": "#D92C26", "#42a048": "#188B3F", "#f5ff00": "#FFD04D", "#f4ff00": "#FFD04D"}
HARD_BORDER = re.compile(r"#(000000|2c00ff|0004f9|228be7)", re.I)

# MES Core's two oversized check marks around "Complete!" are dropped.
DROP = {"Icon1", "Icon2"}
# Layout fixes by element name: even 16px spacing, panels that size to their content, and no oversized graphics.
CARD = {"background": "paper", "borderRadius": 8, "shadow": True, "bordersInput": {}}
PATCH = {
    "Tabs1Detail0": {"style": {"gap": "16px"}, "height": "auto"},
    "Container65": {"style": {"gap": "16px"}, "height": "auto", "flexGrow": False},
    "Container102": {"flexGrow": False},
    "Container105": {"padding": 16},
    "Container74": dict(CARD, padding=16),
    "Container89": {"flexDirection": "row", "flexWrap": False, "style": {"gap": "16px"}},
    "Container90": dict(CARD, padding=8),
    "Table1": {"margin": 0},
    "StepsContainer": {"padding": 16, "margin": 0, "borderRadius": 8},
    "StepsCompleteContainer": {"alignItems": "center", "alignContent": "center", "height": "auto"},
    "Text42": {"width": "100%", "height": "auto"},
    "Container111": {"margin": 0, "height": "auto"},
    "Container109": {"margin": 0, "padding": 0},
    "Container107": {"width": "100%", "alignItems": "stretch"},
    # Request Maintenance posts to a separate CMMS application through a connection the course app doesn't have.
    "Action48": {"hidden": True},
    # Sign-in: one compact card instead of a 550px black box.
    "Tabs1Detail20": {"height": "auto", "borderRadius": 8, "shadow": True},
    "Container59": {"height": "auto", "padding": 16},
    "Container61": {"height": "auto", "flexGrow": False, "margin": 0, "padding": 16},
    "Container60": dict(CARD, padding=16),
    "Text23": {"height": "auto"},
    "Scan2": {"padding": 8, "height": "auto"},
}


LOG_OUT = """(
  $row := $exists($.rowData) ? $.rowData : $components.Table6.data[0];
  $res := $executeFlow("mesDevCourseScreenBadgeOut", { "id": $row.id });
  $components.Table6.fn.loadData();
  $res.SUCCESS = true ? $res : $showAlertDialog($string($res.MESSAGE), { "title": "Log Out", "icon": "x", "buttonColor": "red" })
)"""


def restyle(design):
    d = copy.deepcopy(design)
    for key in [k for k, n in d.items() if n["custom"].get("elementName") in DROP]:
        parent = d[d[key]["parent"]]
        parent["nodes"] = [c for c in parent["nodes"] if c != key]
        del d[key]
    for node in d.values():
        p = node["props"]
        kind = node["type"]["resolvedName"]
        if kind == "Screen":
            for k in ("background", "customBackground"):
                p.pop(k, None)
            p.update(padding=12, gap="16px", width="100%", height="100%", removeOuterMargin=False)
        if p.get("background") == "custom" and p.get("customBackground") == "#000000":
            p["background"] = "paper"
            p.pop("customBackground")
            p.update(borderRadius=8, shadow=True)
        if HARD_BORDER.search(json.dumps(p.get("bordersInput") or {})):
            p["bordersInput"] = {}
            if p.get("background") == "paper":
                p.update(borderRadius=8, shadow=True)
        if kind in ("DisplayText", "Timer"):
            p.pop("fontColor", None)
            if kind == "Timer":
                p.pop("color", None)
        if kind == "TabBar":
            p.pop("tabBarColor", None)
        if kind == "RichText":
            for b in p.get("content", {}).get("blocks", []):
                for r in b["inlineStyleRanges"]:
                    m = re.match(r"fontsize-(\d+)", r["style"])
                    if m and int(m.group(1)) > 40:
                        r["style"] = "fontsize-34"
                    elif m and int(m.group(1)) > 20:
                        r["style"] = "fontsize-20"
                b["text"] = b["text"].strip()
        if kind == "RichText" and node["custom"].get("elementName") == "Text42":
            for b in p["content"]["blocks"]:
                b["text"] = "All steps complete"
                b["inlineStyleRanges"] = [{"offset": 0, "length": len(b["text"]), "style": "fontsize-20"}]
        name = node["custom"].get("elementName")
        if name == "Table6":
            # The sign-out list asked for the operator's name through customFields and failed; select it directly.
            q = p["query"]
            q["fields"] = list(dict.fromkeys(q.get("fields", []) + ["employeeFullName", "createdAt"]))
            p["fontSize"] = "16px"
        if name in ("TableColumn27", "TableColumn28"):
            p.pop("style", None)
            p["query"] = {"fields": [p["field"]]}
        if name == "TableColumn29":
            # MES Core 1.0.12's BADGE_OUT asks for employeeFullName as a custom field and fails, so LOG OUT
            # calls the course's Screen 03 - Badge Out, which does the same work, then refreshes the list.
            for a in p.get("actions", []):
                steps = a.get("action", [])
                if steps and steps[0].get("type") == "flow":
                    steps[0] = {"type": "transformation", "transformation": LOG_OUT}
        p.update(PATCH.get(name, {}))
        if kind == "Container" and p.get("layout", "flex") != "grid" and p.get("gap"):
            st = p.get("style")
            if isinstance(st, dict) and "__transform" not in st:
                p["style"] = dict(st, gap=p["gap"])
    text = json.dumps(d)
    for old, new in COLORS.items():
        text = re.sub(re.escape(old), new, text, flags=re.I)
    return json.loads(text)


def relayout(d):
    """MES Core lays the panel out in percentage boxes, so its header buttons come out in four sizes with gaps
    between them. This regroups the same elements, with the same actions and rules: a status row (station,
    who is signed in, mode and state), one row of equal action tiles, and the order's four numbers in four
    equal columns. Element names are MES Core 1.0.12's."""
    key = {n["custom"].get("elementName"): k for k, n in d.items()}
    if not all(x in key for x in ("Container105", "Container140", "Action24", "Container78")):
        return d  # another MES Core version: keep its own layout rather than guess

    def node(name):
        return d[key[name]]

    template = copy.deepcopy(node("Container140"))

    def move(name, parent, **props):
        k = key[name]
        old = d[d[k]["parent"]]
        old["nodes"] = [c for c in old["nodes"] if c != k]
        d[k]["parent"] = key[parent]
        node(parent)["nodes"].append(k)
        d[k]["props"].update(props)

    def drop(name):
        k = key.pop(name)
        old = d[d[k]["parent"]]
        old["nodes"] = [c for c in old["nodes"] if c != k]
        assert not d[k]["nodes"], name
        del d[k]

    def box(name, parent, direction, **props):
        n = copy.deepcopy(template)
        k = "course" + name
        n.update(parent=key[parent], nodes=[], custom={"elementName": name})
        n["props"].update(dict(dict(flexDirection=direction, flexWrap=False, width="100%", height="auto",
                                    alignItems="center", style={"gap": "16px"}), **props))
        d[k] = n
        key[name] = k
        node(parent)["nodes"].append(k)

    head = node("Container105")
    head["props"].update(flexDirection="column", flexWrap=False, height="auto", padding=16, style={"gap": "16px"})
    box("CourseStatusRow", "Container105", "row")
    # No wrapping: a wrapping row is measured as if its tiles took two lines, which leaves a gap under the card.
    # Equal tiles spread edge to edge: width is ignored when given as calc(), so the spacing comes from
    # space-between instead of a gap (about 16px at common widths, flush with the card's 16px padding).
    box("CourseTileRow", "Container105", "row", flexWrap=False, alignItems="stretch", justifyContent="space-between",
        style={"gap": "0px"})
    # Status row: the station, who is signed in (with labeled sign-in and sign-out buttons), mode and state.
    move("Container134", "CourseStatusRow", width="auto", height="auto", flexGrow=True)
    node("Text54")["props"].update(height="auto", padding=0)
    move("Container132", "CourseStatusRow", width="auto", height="auto", flexGrow=True, margin=0)
    node("Container133")["props"].update(height="auto", flexWrap=False, alignItems="center", style={"gap": "24px"})
    node("Text55")["props"].update(width="auto", height="auto", padding=0)
    for name, label in (("Action44", "SIGN IN"), ("Action41", "SIGN OUT")):
        node(name)["props"].update(width="120px", height="44px", margin=0, text=label, buttonColor="default",
                                   icon={"icon": None, "color": None, "variant": None, "size": None})
    move("Action49", "CourseStatusRow", width="380px", height="56px", margin=0)  # fits "PRODUCTION / STOPPED, NO REASON" on one line
    # One row of equal tiles: start or stop, work instructions, material, and the two andon requests (each with
    # its clear button, shown in its place once a request is open).
    for name in ("Action24", "Action40", "Action38", "Action45", "Action50", "Action51", "Action52", "Action48"):
        move(name, "CourseTileRow", width="19%", height="80px", margin=0)
    for name in ("Container148", "ContainerRequestForms"):
        move(name, "Container105")
    for name in ("Container140", "Container104", "Container138", "Container144"):
        drop(name)
    head["nodes"] = [key["CourseStatusRow"], key["CourseTileRow"]] + \
        [k for k in head["nodes"] if k not in (key["CourseStatusRow"], key["CourseTileRow"])]
    # The order: number, part, quantity and balance in four equal columns, then Load and Unload.
    strip = node("Container78")
    strip["props"].update(flexWrap=False, alignItems="flex-start", style={"gap": "16px"})
    for name in ("Text34", "Text35", "Text38", "Text52"):
        move(name, "Container78", width="25%", height="auto", padding=0)
    drop("Container76")
    move("Container77", "Container78", width="auto", height="auto")  # setup and run hours, attachments
    node("Container74")["props"].update(style={"gap": "16px"})
    node("Cards7")["props"].update(flexWrap=False)  # a wrapping list is measured as if wrapped: empty card below
    node("Container82")["props"].update(style={"gap": "16px"})
    node("Container81")["props"].update(height="auto", style={"gap": "16px", "marginTop": "16px"})
    for name in ("Container79", "Container80"):
        node(name)["props"].update(height="auto")
    for name in ("Action13", "Action14"):
        node(name)["props"].update(height="56px", margin=0)
    buttons_and_transitions(node, key)
    state_picker_row(d, key)
    strip_icons(d)
    return d


# One button system for the panel, in the shared UI kit's dark-theme status colors (light fills that carry dark
# text, never blue): color means state. Green starts or records good work, red stops or scraps, amber marks a
# defect or an open request, and everything else is a quiet neutral that lets those stand out.
GO, STOP, WARN, QUIET, IDLE = "#5ED67C", "#FF9890", "#FFD04D", "#4A4A4A", "#C9C9C9"
# Icons sit on top of the label in an ActionButton; at these text sizes they collide, so the words carry it.
NO_ICON = {"icon": None, "color": None, "variant": None, "size": None}
NO_RUN = "$isNilOrEmpty($components.FormControlPanelHeader.data.currentProductionRunId)"


def _t(expr):
    return {"__transform": expr, "__dynamicFields": {"payload": None, "context": []}, "__cacheKey": "", "__remote": False}


def _paint(p, color, size=16, **props):
    p.update(dict(buttonColor="primary", customButtonColor=color, customTextSize=size, margin=0), **props)


def buttons_and_transitions(node, key):
    # Pages (sign in, run screen, state picker, BOM) stay mounted, so switching between them is instant instead
    # of rebuilding the page and reloading every form, which is what made each change slow and jumpy.
    node("Tabs1")["props"]["alwaysKeepTabsMounted"] = True
    # The Tasks grid sits in a quarter-width card: Code and Expected share what's left after Status, so nothing
    # hides behind a horizontal scrollbar.
    for name in ("TableColumn2", "TableColumn3"):
        if name in key:
            node(name)["props"].update(width="auto", columnProperties={"flex": 1, "minWidth": 72})
    if "TableColumn1" in key:
        node("TableColumn1")["props"].update(width="80px")
    # The run area is always there, with fixed heights, so starting or stopping a run changes what the buttons
    # do, not where anything sits. Good, defect and scrap are disabled until a run is started.
    node("Container89")["props"].update(hidden=False, height="216px")
    # When a run starts or an operator signs on, the header and order forms reload; sized to their content they
    # collapse for a moment and everything below jumps. Fixed heights (their content's height) keep them still.
    node("Container102")["props"].update(height="184px")
    node("Container105")["props"].update(height="184px")
    node("Container74")["props"].update(height="176px")
    node("Cards7")["props"].update(height="144px")
    node("Container109")["props"]["hidden"] = _t(
        "$exists($components.Table1.data[productionSetupOutputStepStatusId != \"passed\"].productionSetupOutputStepStatusId)")
    node("Container107")["props"].update(height="96px")
    for name, color in (("Action25", GO), ("Action26", WARN), ("Action27", STOP)):
        p = node(name)["props"]
        old = p.get("disabled")
        old = old["__transform"] if isinstance(old, dict) else "false"
        _paint(p, color, 22, height="84px", margin=6, disabled=_t(NO_RUN + " or (" + old + ")"), icon=NO_ICON)
    # Header: start or stop the run, the machine's state as a status chip, and quiet tiles for everything else.
    _paint(node("Action24")["props"], _t("$components.FormControlPanelHeader.data.currentProductionRunId ? \"" + STOP
                                         + "\" : \"" + GO + "\""), 20, icon=NO_ICON)
    _paint(node("Action49")["props"], _t(
        "(\n  $c := $lowercase($string($trim($components.FormControlPanelHeader.data.currentStateHistory.state.color)));\n"
        "  $c in [\"green\", \"lime\", \"lightgreen\"] ? \"" + GO + "\" :\n"
        "  $c in [\"red\", \"maroon\", \"tomato\", \"coral\", \"fuchsia\"] ? \"" + STOP + "\" :\n"
        "  $c in [\"yellow\", \"gold\", \"orange\", \"khaki\", \"olive\"] ? \"" + WARN + "\" : \"" + IDLE + "\"\n)"), 16)
    # Text sized to the button: 18px on the 80px tiles, 16px on the 44px sign-in buttons, 20px on Load/Unload.
    for name in ("Action40", "Action38", "Action45", "Action51"):
        _paint(node(name)["props"], QUIET, 18)
    node("Action38")["props"]["text"] = "MATERIAL"
    node("Action45")["props"]["text"] = "CALL SUPERVISOR"
    node("Action51")["props"]["text"] = "CALL QUALITY"
    node("Action40")["props"]["icon"] = {"icon": None, "color": None, "variant": None, "size": None}  # it drew over the label
    for name in ("Action50", "Action52"):  # an open request: amber until someone clears it
        _paint(node(name)["props"], WARN, 18)
    for name in ("Action44", "Action41"):
        _paint(node(name)["props"], QUIET, 16)
    _paint(node("Action13")["props"], GO, 20, height="56px")
    _paint(node("Action14")["props"], QUIET, 20, height="56px")
    # Back buttons on the other pages: one size, quiet, at the top left, not stretched to fill their box.
    for name in ("Action33", "Action35", "Action36", "Action43", "Action59"):
        if name in key:
            _paint(node(name)["props"], QUIET, 18, width="160px", height="48px", icon=NO_ICON)
    node("Action35")["props"]["hidden"] = True  # a second Back under the state picker, which led to the sign-out page


# The pickers the control panel opens: each gets a course copy, and the panel opens the copy.
PICKERS = [{"source": "defectSelectModalNote", "id": "mesCourseDefectSelect", "name": "Select Defects"},
           {"source": "scrapSelectModal", "id": "mesCourseScrapSelect", "name": "Select Scrap Reason"},
           {"source": "defectSelectModalSuspectMaterial", "id": "mesCourseSuspectSelect",
            "name": "Select Suspect Material Defects"},
           {"source": "modeStateChangeModal", "id": "mesCourseModeState", "name": "Change Mode And State"}]
# A picked defect turns green, as in MES Core, but as a tint of the shared UI kit's green on the card surface.
PICKED = ("$card.data.selected = true ? \"rgba(94,214,124,0.22)\" : \"rgba(128,128,128,0.10)\"")


def restyle_picker(design):
    """MES Core's pickers: yellow and light-green cards with blue text become quiet cards (tinted green once
    picked), the platform's text color, and one button style."""
    d = copy.deepcopy(design)
    for node in d.values():
        p, name = node["props"], node["custom"].get("elementName")
        if name == "Cards2":
            # A percent width is taken of a narrow box (cards came out ~200px, the name running into ADD): a fixed
            # width keeps the name and the button apart, three to a row on a 1440px panel.
            p.update(width="360px", height="auto", style={"gap": "16px"})
        if name == "Container5":
            cb = p["customBackground"]
            p.update(width="100%", height="auto", background="custom", borderRadius=8, shadow=False, bordersInput={},
                     customBackground=dict(cb, __transform=PICKED),
                     style={"padding": "12px 12px 12px 16px", "gap": "8px", "boxSizing": "border-box"})
            p["height"] = "128px"  # room for the note field a pick shows, so picking doesn't resize the card
        if node["type"]["resolvedName"] == "DisplayText" and node["parent"] in d and \
                d[node["parent"]]["custom"].get("elementName") == "Container7":
            p.pop("fontColor", None)
            p.update(fontSize="h6", padding=0, justifyContent="start", alignTextItems="start")
        if name == "Container7":
            p.update(width="auto", height="auto", flexGrow=True, alignItems="flex-start")
        if name == "Container8":
            p.update(width="120px", height="auto")
        if name == "Action7":  # pick or unpick; the card itself turns green once picked
            _paint(p, QUIET, 16, height="56px", icon=NO_ICON)
        text = p.get("text") if isinstance(p.get("text"), str) else ""
        if node["type"]["resolvedName"] == "ActionButton" and text.upper() in ("CANCEL", "SUBMIT"):
            _paint(p, GO if text.upper() == "SUBMIT" else QUIET, 18, width="160px", height="56px",
                   icon={"icon": None, "color": None, "variant": None, "size": None})
        if name in ("Container6", "Container10"):
            p.update(padding=16, style={"gap": "16px"}, bordersInput={})
        if name == "Container10":
            p.update(justifyContent="flex-end")
    return strip_icons(d)


MODE_STATE_SAVE = """(
  $f := $components.Widget4.components.Form1.data;
  $isNilOrEmpty($f.state) or $isNilOrEmpty($f.note)
    ? $showAlertDialog("Pick a state and type a note first.", { "title": "Mode and state", "icon": "x", "buttonColor": "red" })
    : (
  $res := $executeFlow("workunitFunctions", {
    "ACTION": "STATE_CHANGE",
    "REQUEST": { "DATA": {
      "modeId": $f.currentStateHistory.mode.id,
      "stateId": $f.state,
      "starvingWorkunit": $f.starvingWorkunitId,
      "blockingWorkunit": $f.blockingWorkunitId,
      "workunitId": $metadata.urlParameters.id,
      "note": $f.note
    } }
  });
  $res.SUCCESS = true
    ? ($components.FormControlPanelHeader.fn.loadData(); $components.Tabs1.fn.setTab(2))
    : $showAlertDialog($string($res.MESSAGE), { "title": "Mode and state", "icon": "x", "buttonColor": "red" })
  )
)"""


def strip_icons(d):
    """One rule across the panel and its pickers: a button with a label carries no icon. Only icon-only buttons
    (no label) keep theirs. MES Core mixes the two, which reads as inconsistent."""
    for n in d.values():
        if n["type"]["resolvedName"] == "ActionButton" and not n["props"].get("useIconButton"):
            n["props"]["icon"] = dict(NO_ICON)
    return d


def state_picker_row(d, key):
    """The state picker is an embedded screen, and an embedded screen can't reach the panel around it: MES Core's
    confirm button saved the change but left the operator on the picker. The confirm button moves to the panel,
    on one row with Back, where it can save, refresh the header and go back to the run screen. The panel reads
    the picker's form through the widget's element name (Widget4), not the picker's screen id."""
    if "Container137" not in key or "Action36" not in key:
        return
    row = d[key["Container137"]]
    row["props"].update(flexDirection="row", flexWrap=False, justifyContent="space-between", alignItems="center")
    btn = copy.deepcopy(d[key["Action36"]])
    _paint(btn["props"], GO, 18, width="200px", height="48px", text="CHANGE STATE", title="Change state",
           icon=NO_ICON, action=[{"type": "transformation", "transformation": MODE_STATE_SAVE}])
    btn.update(parent=key["Container137"], nodes=[], custom={"elementName": "CourseChangeState"})
    d["courseChangeState"] = btn
    key["CourseChangeState"] = "courseChangeState"
    row["nodes"].append("courseChangeState")


def restyle_mode_state(design):
    """MES Core's mode and state picker: a labeled green confirm button sized like the panel's, on a padded card."""
    d = copy.deepcopy(design)
    for node in d.values():
        p, name = node["props"], node["custom"].get("elementName")
        if name == "ActionButton1":  # replaced by the panel's CHANGE STATE button (see state_picker_row)
            p["hidden"] = True
        if name == "Container1":
            p.update(padding=16, borderRadius=8, alignItems="center", style={"gap": "16px"})
        if name in ("Select1", "Select2"):
            p.update(width="48%")
        if name == "Container2":
            p.update(padding="0 16px 16px 16px")
    return strip_icons(d)


def add_andon_widget(design):
    """Lab 12's one change to the control panel: the AndonCallButton widget under the running view, for this machine."""
    design["andonCallWidget"] = {
        "type": {"resolvedName": "ScreenWidget"}, "isCanvas": False, "displayName": "Widget",
        "props": {"screenId": "andonCallButton", "width": "100%", "height": "auto",
                  "screenParams": {"__transform": "{ \"workunitId\": $metadata.urlParameters.id }",
                                   "__dynamicFields": {"payload": None, "context": []}, "__cacheKey": "",
                                   "__remote": False}},
        "custom": {"elementName": "AndonCallWidget"}, "parent": "g-taByrmhg", "hidden": False,
        "nodes": [], "linkedNodes": {}}
    design["g-taByrmhg"]["nodes"].append("andonCallWidget")


def core_design(api, screen_id):
    got, errs = api.gql("query ($id: String) { screen(where: { id: { _eq: $id } }) "
                        "{ edges { node { currentDeployment { screenVersion { design } } } } } }", {"id": screen_id})
    if errs:
        sys.exit("; ".join(errs))
    edges = got["screen"]["edges"]
    if not edges or not edges[0]["node"].get("currentDeployment"):
        sys.exit(f"MES Core's {screen_id} screen is not deployed in this application")
    return edges[0]["node"]["currentDeployment"]["screenVersion"]["design"]


def install(api, target, doc, name):
    api.upsert("Screen", dict(target, active=True, isWidget=False), target["name"])
    version_then_deploy(api, "Screen", {"id": target["id"] + "-1", "number": "1", "screenId": target["id"],
                                        "design": doc}, "screenVersionId", target["name"])


def install_control_panel(api):
    """Install the course's pickers, the restyled control panel and its route. Needs MES Core in the application."""
    for picker in PICKERS:
        doc = core_design(api, picker["source"])
        comp = doc["components"][0]
        comp["props"]["design"] = (restyle_mode_state if picker["source"] == "modeStateChangeModal"
                                    else restyle_picker)(comp["props"]["design"])
        install(api, {"id": picker["id"], "name": picker["name"], "moduleId": "mesDevCourse"}, doc, picker["name"])

    doc = core_design(api, SOURCE)
    comp = doc["components"][0]
    # The panel opens the course's pickers in place of MES Core's.
    text = json.dumps(comp["props"]["design"])
    for picker in PICKERS:
        # The dialog's screen id is also how the panel reads it back: $components.<screen id>.components...
        text = text.replace('"' + picker["source"] + '"', '"' + picker["id"] + '"')
        text = text.replace("$components." + picker["source"] + ".", "$components." + picker["id"] + ".")
    # The pickers carry their own Cancel and Submit, so the dialog's footer (a second, smaller pair) goes.
    text = re.sub(r'("canvasDialog": \{[^{}]*?)"includeSubmit": true, "includeCancel": true', r'\1"includeSubmit": false, "includeCancel": false', text)
    design = json.loads(text)
    comp["props"]["design"] = relayout(restyle(design))
    # With the Andon add-on installed, the copy carries Lab 12's call button, so the andon screens can be tried.
    got, _ = api.gql("{ screen(where: { id: { _eq: \"andonCallButton\" } }) { edges { node { currentDeploymentId } } } }")
    if any(e["node"].get("currentDeploymentId") for e in ((got or {}).get("screen") or {}).get("edges", [])):
        add_andon_widget(comp["props"]["design"])
    comp.update(name="MachineControlPanel", tabTitle=TARGET["name"])
    install(api, TARGET, doc, TARGET["name"])
    api.upsert("Route", ROUTE, f"Route {ROUTE['path']}")


def main():
    install_control_panel(Api(os.environ.get("FUUZ_API_URL", "https://api.build.mfgx.fuuz.app"),
                              os.environ["FUUZ_API_TOKEN"]))


if __name__ == "__main__":
    main()
