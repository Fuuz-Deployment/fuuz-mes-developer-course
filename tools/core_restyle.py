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
    "Tabs1Detail0": {"style": {"gap": "16px"}},
    "Container65": {"style": {"gap": "16px"}},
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
    # Sign-in: one compact card instead of a 550px black box.
    "Container59": {"height": "auto", "padding": 16},
    "Container61": {"height": "auto", "flexGrow": False, "margin": 0, "padding": 16},
    "Container60": dict(CARD, padding=16),
    "Text23": {"height": "auto"},
    "Scan2": {"padding": 8, "height": "auto"},
}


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
        p.update(PATCH.get(node["custom"].get("elementName"), {}))
        if kind == "Container" and p.get("layout", "flex") != "grid" and p.get("gap"):
            st = p.get("style")
            if isinstance(st, dict) and "__transform" not in st:
                p["style"] = dict(st, gap=p["gap"])
    text = json.dumps(d)
    for old, new in COLORS.items():
        text = re.sub(re.escape(old), new, text, flags=re.I)
    return json.loads(text)


def main():
    api = Api("https://api.build.mfgx.fuuz.app", os.environ["FUUZ_API_TOKEN"])
    got, errs = api.gql("query ($id: String) { screenDeployment(where: { screenId: { _eq: $id } }) "
                  "{ edges { node { screenVersion { design } } } } }", {"id": SOURCE})
    if errs:
        sys.exit("; ".join(errs))
    edges = got["screenDeployment"]["edges"]
    if not edges:
        sys.exit(f"MES Core's {SOURCE} screen is not deployed in this application")
    doc = edges[0]["node"]["screenVersion"]["design"]
    comp = doc["components"][0]
    comp["props"]["design"] = restyle(comp["props"]["design"])
    comp.update(name="MachineControlPanel", tabTitle=TARGET["name"])
    api.upsert("Screen", dict(TARGET, active=True, isWidget=False), TARGET["name"])
    version_then_deploy(api, "Screen", {"id": TARGET["id"] + "-1", "number": "1", "screenId": TARGET["id"],
                                        "design": doc}, "screenVersionId", TARGET["name"])
    api.upsert("Route", ROUTE, f"Route {ROUTE['path']}")


if __name__ == "__main__":
    main()
