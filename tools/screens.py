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
import hashlib, json, os, re, sys

OUT = sys.argv[1]
CANVAS = {"Screen", "Container", "Form", "Table"}
DISPLAY = {"TableColumn": "Column", "RichText": "Text", "SelectInput": "Select", "ActionButton": "Action Button",
           "DisplayText": "Display Text", "TextInput": "Text Input", "IntegerInput": "Integer Input",
           "DateTimeInput": "Date Time Input", "DateInput": "Date Input", "ProgressBar": "Progress Bar",
           "ScreenWidget": "Screen Widget"}
INPUT_TYPES = {"TextInput": "text", "IntegerInput": "integer", "DateTimeInput": "datetime", "DateInput": "date",
               "SelectInput": "select", "DisplayText": "display", "ProgressBar": "progressBar"}


def T(expr, key=""):
    """Transform object, as the screen designer saves it."""
    context = sorted(set(re.sub(r"\.fn\..*$", "", m.lstrip("$"))
                         for m in re.findall(r"\$(?:components|metadata)(?:\.[A-Za-z0-9_]+)+", expr)))
    return {"__transform": expr, "__dynamicFields": {"payload": None, "context": context},
            "__cacheKey": key, "__remote": False}


class Screen:
    def __init__(self, name, title, page_load=None, widget=False):
        self.name, self.title, self.widget = name, title, widget
        self.counts = {}
        props = {"padding": 16, "margin": 0, "flexDirection": "column", "flexWrap": False, "alignItems": "stretch",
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
        self.design[nid] = {"type": {"resolvedName": kind}, "isCanvas": kind in CANVAS, "props": props,
                            "displayName": display, "custom": {"elementName": ename}, "parent": parent,
                            "hidden": False, "nodes": [], "linkedNodes": {}}
        self.design[parent]["nodes"].append(nid)
        return ename

    def save(self, folder):
        d = os.path.join(OUT, folder)
        os.makedirs(d, exist_ok=True)
        doc = {"components": [{"name": self.name, "tabTitle": self.title, "type": "canvas",
                               "props": {"design": self.design}}]}
        with open(os.path.join(d, f"{self.name}.json"), "w") as fh:
            json.dump(doc, fh, indent=2)
            fh.write("\n")


# ------------------------------------------------------------------ element helpers

def box(s, parent, nid, direction="row", **over):
    props = {"padding": 8, "margin": 0, "flexWrap": direction == "row", "flexDirection": direction,
             "justifyContent": "flex-start", "alignItems": "center" if direction == "row" else "stretch",
             "width": "100%", "height": "auto", "hidden": False, "flexGrow": False, "flexShrink": False,
             "shadow": False, "borderRadius": 0, "collapsible": False, "collapsedFooter": False, "collapsedSize": 0,
             "collapsedByDefault": False, "onClickTransform": False, "layout": "flex", "bordersInput": {},
             "justifyItems": "start", "style": {}}
    props.update(over)
    s.add(parent, nid, "Container", **props)


def card(s, parent, nid, direction="column", **over):
    box(s, parent, nid, direction, padding=16, margin=8, shadow=True, borderRadius=4, background="paper", **over)


def text(s, parent, nid, value, size=16, width="100%"):
    key = "t" + hashlib.sha1(f"{s.name}/{nid}".encode()).hexdigest()[:10]
    s.add(parent, nid, "RichText", width=width, height="auto", content={"blocks": [
        {"key": key, "text": value, "type": "unstyled", "depth": 0,
         "inlineStyleRanges": [{"offset": 0, "length": len(value), "style": f"fontsize-{size}"}],
         "entityRanges": [], "data": {}}], "entityMap": {}})


def form(s, parent, nid, ename, model, fields=None, parameters=None, auto=True, live=False, **over):
    q = {"api": "Application", "model": model, "query": None, "dataPath": "edges[0]",
         "dataTransform": {"transform": None, "remote": True}, "dataSubscription": {"enabled": live},
         "autoLoad": auto, "fields": fields or ["id"], "disableDataChangeIndicator": True}
    if parameters:
        q["parameters"] = parameters
    s.add(parent, nid, "Form", ename, query=q, blockNavigationWhenDirty=False, enableConfirmOnDataChanged=False,
          **over)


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
             "additionalFilter": T(filter_expr) if filter_expr else {}, "dataPath": relation, "field": relation,
             "description": "", "element": "SelectInput", "dataModel": model, "labelField": label_path,
             "labelPath": label_path, "additionalFields": ["id", label_path], "selectFields": [label_path],
             "orderByField": label_path, "orderByDirection": "asc", "query": {"fields": []},
             "target": {"dataPath": f"{relation}.id.{predicate}" if predicate else None}}
    if predicate:
        props["predicate"] = predicate
    s.add(parent, nid, "SelectInput", **props)


def display(s, parent, nid, form_name, label, data_expr=None, path="value", font="h4", width="100%"):
    props = {"padding": 8, "width": width, "height": "auto", "validation": {"required": False},
             "uniqueValidationEnabled": False, "visible": True, "type": "display", "label": label,
             "justifyContent": "flex-start", "alignTextItems": "start", "labelFontSize": "body2", "fontSize": font,
             "formElement": form_name, "target": {"dataPath": None}, "dataPath": path, "field": path,
             "query": {"fields": []}}
    if data_expr:
        props["data"] = T(data_expr)
    s.add(parent, nid, "DisplayText", **props)


def table(s, parent, nid, ename, model, parameters=None, filter_form=None, selectable="none", live=False,
          sort=None, name=None):
    q = {"api": "Application", "model": model, "query": None, "dataPath": "edges",
         "dataTransform": {"transform": None, "remote": True}, "dataSubscription": {"enabled": live},
         "autoLoad": True, "fields": ["id"], "disableDataChangeIndicator": False,
         "selectedDataChangeIndicator": None}
    if parameters:
        q["parameters"] = parameters
    props = {"margin": 0, "width": "100%", "height": "auto", "flexGrow": True, "query": q, "selectable": selectable,
             "showToolPanels": False, "showStatusBar": True, "enableGrouping": False, "enableCharts": False,
             "showColumnMenu": False, "enableRowDragging": False, "disableColumnDragging": True,
             "disableDragLeaveHidesColumns": True, "masterDetail": False, "hideTableHeader": False,
             "rowMultiSelectWithClick": selectable == "multiple", "limitToOneActiveDetail": False,
             "description": "", "tableName": name or ename}
    if filter_form:
        props["filterFormName"] = filter_form
    if sort:
        props["defaultSort"] = [{"field": sort[0], "direction": sort[1]}]
    s.add(parent, nid, "Table", ename, **props)


def col(s, tbl, nid, path, label, fmt="text", width=None):
    """Returns the column's element name, which defaultSort refers to."""
    props = {"label": label, "format": fmt, "sortable": True, "field": path.split(".")[0], "dataPath": path,
             "description": ""}
    if fmt == "datetime":
        props["timeZone"] = "setting"
    if width:
        props["width"] = width if isinstance(width, str) else f"{width}px"
    return s.add(tbl, nid, "TableColumn", **props)


def button(s, parent, nid, ename, label, action, disabled=None, color="primary", width="auto", height="48px"):
    s.add(parent, nid, "ActionButton", ename, margin=6, buttonColor=color,
          icon={"icon": None, "color": None, "variant": None, "size": None}, width=width, height=height,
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
OP = "mesDevCourseScreenOperatorActions"

# ------------------------------------------------------------------ Work Order List (Lab 3)
s = Screen("WorkOrderList", "Work Orders")
text(s, "ROOT", "title", "Work orders", 24)
form(s, "ROOT", "filterForm", "FilterForm", "WorkOrder", auto=False)
box(s, "filterForm", "filters")
field(s, "filters", "statusFilter", "TextInput", "FilterForm", "status", "Status", "200px", predicate="_eq")
select(s, "filters", "productFilter", "FilterForm", "product", "Product", "Product", "code", "240px", predicate="_eq")
field(s, "filters", "externalFilter", "TextInput", "FilterForm", "externalId", "ERP order", "200px",
      predicate="_contains")
box(s, "ROOT", "actions", justifyContent="flex-end")
button(s, "actions", "searchButton", "SearchButton", "Search",
       [{"type": "transformation", "transformation": "$components.WorkOrderTable.fn.search()"}])
button(s, "actions", "openButton", "OpenButton", "Open",
       nav(f"\"{MOD}/work-order/\" & $components.WorkOrderTable.selectedRows[0].id"),
       disabled="$count($components.WorkOrderTable.selectedRows) != 1", color="secondary")
button(s, "actions", "newButton", "NewButton", "New order", nav(f"\"{MOD}/work-order/new\""), color="secondary")
button(s, "actions", "releaseButton", "ReleaseButton", "Release selected",
       call_flow("mesDevCourseScreenReleaseOrders", "{ \"ids\": [$components.WorkOrderTable.selectedRows.id] }",
                 "$components.WorkOrderTable.fn.search()"),
       disabled="$count($components.WorkOrderTable.selectedRows) = 0")
table(s, "ROOT", "table", "WorkOrderTable", "WorkOrder", filter_form="FilterForm", selectable="multiple")
num = col(s, "table", "cNumber", "number", "Order", "integer", 100)
col(s, "table", "cExt", "externalId", "ERP order")
col(s, "table", "cProduct", "product.name", "Product")
col(s, "table", "cLine", "area.name", "Line")
col(s, "table", "cStatus", "status", "Status")
col(s, "table", "cPlanned", "plannedQuantity", "Planned", "integer")
col(s, "table", "cGood", "goodQuantity", "Good", "integer")
col(s, "table", "cScrap", "scrapQuantity", "Scrap", "integer")
col(s, "table", "cStart", "plannedStart", "Planned start", "datetime")
s.design["table"]["props"]["defaultSort"] = [{"field": num, "direction": "desc"}]
s.save("solution/screens")

# ------------------------------------------------------------------ Work Order Detail (Lab 3)
# Route /mesDevCourse/work-order/:id. The Save button calls an upsert, so the same screen creates and edits.
SAVE_WO = ("mutation ($payload: [WorkOrderUpsertPayloadInput!]!) { upsertWorkOrder(payload: $payload) { id } }")
SAVE_PRE = ("(\n  $d := $components.OrderForm.data;\n  $v := {\n    \"siteId\": $d.site.id, \"areaId\": $d.area.id, "
            "\"productId\": $d.product.id,\n    \"plannedQuantity\": $d.plannedQuantity, \"plannedStart\": $d.plannedStart\n  };\n"
            "  { \"payload\": [{ \"where\": { \"id\": $coalesce([$d.id, \"-1\"]) },\n"
            "    \"create\": $merge([$v, { \"status\": \"PLANNED\" }]), \"update\": $v }] }\n)")
s = Screen("WorkOrderDetail", "Work Order")
box(s, "ROOT", "bar", justifyContent="space-between")
box(s, "bar", "titleBox", "column", width="60%")
form(s, "titleBox", "titleForm", "TitleForm", "WorkOrder", auto=False)
display(s, "titleForm", "title", "TitleForm", "",
        "$components.OrderForm.data.number ? \"Work order \" & $components.OrderForm.data.number : \"New work order\"",
        font="h5")
box(s, "bar", "buttons", justifyContent="flex-end", width="40%")
button(s, "buttons", "back", "BackButton", "Back", nav(f"\"{MOD}/work-orders\""), color="secondary")
button(s, "buttons", "save", "SaveButton", "Save",
       [{"type": "mutation", "api": "Application", "mutation": SAVE_WO, "transforms": {"pre": SAVE_PRE}},
        {"type": "message", "title": "Saved", "message": "Work order saved", "severity": "success"},
        {"type": "transformation", "transformation": "$components.OrderForm.fn.loadData()"}],
       disabled="$components.OrderForm.formState.hasValidationErrors")
form(s, "ROOT", "form", "OrderForm", "WorkOrder",
     fields=["id", "number", "status", "externalId", "goodQuantity", "scrapQuantity", "actualStart", "actualEnd",
             "product.id", "product.code", "area.id", "area.name", "site.id", "site.name"],
     parameters="{\n  \"filter\": { \"id\": { \"_eq\": $coalesce([$metadata.urlParameters.id, \"-1\"]) } },\n  \"first\": 1\n}")
box(s, "form", "cols", alignItems="flex-start")
box(s, "cols", "left", "column", width="50%")
box(s, "cols", "right", "column", width="50%")
select(s, "left", "product", "OrderForm", "product", "Product", "Product", "code", required=True)
select(s, "left", "line", "OrderForm", "area", "Line", "Area", "name", required=True)
select(s, "left", "site", "OrderForm", "site", "Site", "Site", "name", required=True)
field(s, "left", "qty", "IntegerInput", "OrderForm", "plannedQuantity", "Planned quantity", required=True)
field(s, "left", "start", "DateTimeInput", "OrderForm", "plannedStart", "Planned start")
for nid, path, label in [("status", "status", "Status"), ("ext", "externalId", "ERP order"),
                         ("good", "goodQuantity", "Good"), ("scrap", "scrapQuantity", "Scrap"),
                         ("actualStart", "actualStart", "Actual start"), ("actualEnd", "actualEnd", "Actual end")]:
    display(s, "right", nid, "OrderForm", label, path=path, font="body1")
text(s, "ROOT", "recTitle", "Production records", 18)
table(s, "ROOT", "records", "RecordTable", "ProductionRecord",
      parameters="{\n  \"filter\": { \"workOrderId\": { \"_eq\": $coalesce([$metadata.urlParameters.id, \"-1\"]) } },\n"
                 "  \"orderBy\": [{ \"field\": \"timestamp\", \"direction\": \"desc\" }]\n}")
col(s, "records", "rTime", "timestamp", "Time", "datetime")
col(s, "records", "rWc", "workCenter.name", "Machine")
col(s, "records", "rGood", "goodCount", "Good", "integer")
col(s, "records", "rScrap", "scrapCount", "Scrap", "integer")
col(s, "records", "rReason", "reasonCode.name", "Scrap reason")
col(s, "records", "rSource", "source", "Source")
s.save("solution/screens")

# ------------------------------------------------------------------ Operator Station (Labs 4 and 7)
# Route /mesDevCourse/operator/:line, where line is the Area id.
ORDER = "$components.CurrentOrder.data"
s = Screen("OperatorStation", "Operator Station")
form(s, "ROOT", "orderForm", "CurrentOrder", "WorkOrder", live=True,
     fields=["id", "number", "status", "plannedQuantity", "goodQuantity", "scrapQuantity", "product.name"],
     parameters=("{\n  \"filter\": { \"areaId\": { \"_eq\": $metadata.urlParameters.line },\n"
                 "              \"status\": { \"_in\": [\"RUNNING\", \"PAUSED\", \"RELEASED\"] } },\n"
                 "  \"orderBy\": [{ \"field\": \"status\", \"direction\": \"desc\" }, { \"field\": \"plannedStart\", \"direction\": \"asc\" }],\n"
                 "  \"first\": 1\n}"))
card(s, "orderForm", "head", "row", justifyContent="space-between")
display(s, "head", "orderTitle", "CurrentOrder", "Order",
        f"{ORDER}.id ? {ORDER}.number & \" - \" & {ORDER}.product.name : \"No order released for this line\"",
        font="h4", width="70%")
display(s, "head", "orderStatus", "CurrentOrder", "Status", path="status", font="h4", width="25%")
box(s, "orderForm", "counts")
for nid, path, label in [("kPlanned", "plannedQuantity", "Planned"), ("kGood", "goodQuantity", "Good"),
                         ("kScrap", "scrapQuantity", "Scrap")]:
    display(s, "counts", nid, "CurrentOrder", label, path=path, font="h2", width="33%")
s.add("orderForm", "progress", "ProgressBar", padding=8, width="100%", height="auto",
      validation={"required": False}, uniqueValidationEnabled=False, visible=True, type="progressBar",
      label="Progress", formElement="CurrentOrder", dataPath="progress", target={"dataPath": None},
      data=T("data.plannedQuantity > 0 ? $round(data.goodQuantity / data.plannedQuantity * 100) : 0"),
      minNumber=0, maxNumber=100, barHeight=16)
box(s, "ROOT", "orderButtons")
base = f"\"workOrderId\": {ORDER}.id"
RELOAD = "$components.CurrentOrder.fn.loadData()"
button(s, "orderButtons", "startBtn", "StartButton", "Start",
       call_flow(OP, f"{{ \"ACTION\": \"start\", {base} }}", RELOAD),
       disabled=f"$not({ORDER}.status in [\"RELEASED\", \"PAUSED\"])", color="primary")
button(s, "orderButtons", "pauseBtn", "PauseButton", "Pause",
       call_flow(OP, f"{{ \"ACTION\": \"pause\", {base} }}", RELOAD),
       disabled=f"{ORDER}.status != \"RUNNING\"", color="secondary")
button(s, "orderButtons", "completeBtn", "CompleteButton", "Complete",
       call_flow(OP, f"{{ \"ACTION\": \"complete\", {base} }}", RELOAD),
       disabled=f"$not({ORDER}.status in [\"RUNNING\", \"PAUSED\"])", color="primary")

# Manual scrap
card(s, "ROOT", "scrapCard")
text(s, "scrapCard", "scrapTitle", "Report scrap", 18)
form(s, "scrapCard", "scrapForm", "ScrapForm", "ProductionRecord", auto=False)
box(s, "scrapForm", "scrapRow")
field(s, "scrapRow", "scrapQty", "IntegerInput", "ScrapForm", "scrapCount", "Quantity", "160px", required=True)
select(s, "scrapRow", "scrapReason", "ScrapForm", "reasonCode", "Reason", "ReasonCode", "name", "280px",
       required=True, filter_expr="{ \"category\": { \"_eq\": \"SCRAP\" }, \"active\": { \"_eq\": true } }")
select(s, "scrapRow", "scrapWc", "ScrapForm", "workCenter", "Machine", "WorkCenter", "name", "220px",
       required=True, filter_expr="{ \"areaId\": { \"_eq\": $metadata.urlParameters.line } }")
button(s, "scrapRow", "scrapBtn", "ScrapButton", "Report scrap",
       call_flow(OP, ("{ \"ACTION\": \"scrap\", " + base + ", \"currentScrap\": " + ORDER + ".scrapQuantity, "
                      "\"quantity\": $components.ScrapForm.data.scrapCount, "
                      "\"reasonCodeId\": $components.ScrapForm.data.reasonCode.id, "
                      "\"workCenterId\": $components.ScrapForm.data.workCenter.id }"),
                 RELOAD + ";\n$components.ScrapForm.fn.setValue(\"scrapCount\", null)"),
       disabled=(f"$not({ORDER}.id) or $not($components.ScrapForm.data.scrapCount > 0) "
                 "or $not($components.ScrapForm.data.reasonCode.id)"),
       color="error")

# Downtime
card(s, "ROOT", "downCard")
text(s, "downCard", "downTitle", "Downtime on this line", 18)
table(s, "downCard", "downTable", "DowntimeTable", "DowntimeEvent", selectable="single", live=True,
      parameters=("{\n  \"filter\": { \"workCenter\": { \"areaId\": { \"_eq\": $metadata.urlParameters.line } } },\n"
                  "  \"orderBy\": [{ \"field\": \"startTime\", \"direction\": \"desc\" }],\n  \"first\": 20\n}"))
col(s, "downTable", "dWc", "workCenter.name", "Machine")
col(s, "downTable", "dStart", "startTime", "Start", "datetime")
col(s, "downTable", "dEnd", "endTime", "End", "datetime")
col(s, "downTable", "dDur", "durationSeconds", "Seconds", "float")
col(s, "downTable", "dFault", "faultCode", "PLC fault", "integer")
col(s, "downTable", "dReason", "reasonCode.name", "Reason")
form(s, "downCard", "reasonForm", "ReasonForm", "DowntimeEvent", auto=False)
box(s, "reasonForm", "reasonRow")
select(s, "reasonRow", "reasonSel", "ReasonForm", "reasonCode", "Reason", "ReasonCode", "name", "280px",
       filter_expr="{ \"category\": { \"_eq\": \"DOWNTIME\" }, \"active\": { \"_eq\": true } }")
field(s, "reasonRow", "reasonComment", "TextInput", "ReasonForm", "comment", "Comment", "320px")
button(s, "reasonRow", "reasonBtn", "ReasonButton", "Assign reason",
       call_flow(OP, ("{ \"ACTION\": \"reason\", \"downtimeEventId\": $components.DowntimeTable.selectedRows[0].id, "
                      "\"reasonCodeId\": $components.ReasonForm.data.reasonCode.id, "
                      "\"comment\": $components.ReasonForm.data.comment }"),
                 "$components.DowntimeTable.fn.search()"),
       disabled="$count($components.DowntimeTable.selectedRows) != 1 or $not($components.ReasonForm.data.reasonCode.id)")
s.save("solution/screens")

# ------------------------------------------------------------------ OEE Dashboard (Lab 8)
TODAY = "$components.Screen.context.today"
s = Screen("OeeDashboard", "OEE", page_load=(
    "$components.Screen.fn.setContextValue(\"today\", $executeFlow(\"mesDevCourseScreenOeeToday\", {}))"))
text(s, "ROOT", "title", "Line 1 OEE", 24)
form(s, "ROOT", "tiles", "TodayTiles", "OeeShiftResult", auto=False)
box(s, "tiles", "tileRow")
for nid, key, label in [("tOee", "oee", "OEE today"), ("tA", "availability", "Availability"),
                        ("tP", "performance", "Performance"), ("tQ", "quality", "Quality")]:
    card(s, "tileRow", nid + "Card", width="23%")
    display(s, nid + "Card", nid, "TodayTiles", label, f"$string($round({TODAY}.{key} * 100, 1)) & \"%\"", font="h3")
form(s, "ROOT", "filterForm", "OeeFilter", "OeeShiftResult", auto=False)
box(s, "filterForm", "fRow")
select(s, "fRow", "fWc", "OeeFilter", "workCenter", "Machine", "WorkCenter", "name", "220px", predicate="_eq")
button(s, "fRow", "fSearch", "SearchButton", "Search",
       [{"type": "transformation", "transformation": "$components.OeeTable.fn.search()"}])
table(s, "ROOT", "table", "OeeTable", "OeeShiftResult", filter_form="OeeFilter")
date_col = col(s, "table", "oDate", "shiftDate", "Date", "date")
col(s, "table", "oShift", "shift.name", "Shift")
col(s, "table", "oWc", "workCenter.name", "Machine")
col(s, "table", "oGood", "goodCount", "Good", "integer")
col(s, "table", "oScrap", "scrapCount", "Scrap", "integer")
col(s, "table", "oDown", "downtimeSeconds", "Downtime (s)", "float")
for nid, path, label in [("oA", "availability", "Availability"), ("oP", "performance", "Performance"),
                         ("oQ", "quality", "Quality"), ("oO", "oee", "OEE")]:
    col(s, "table", nid, path, label, "float")
s.design["table"]["props"]["defaultSort"] = [{"field": date_col, "direction": "desc"}]
s.save("solution/screens")


# ------------------------------------------------------------------ Andon (Lab 12, on MES Core)
AN = "mesDevCourseCoreAndonActions"
WU = "$metadata.urlParameters.workunitId"
OPEN = "\"status\": { \"_in\": [\"OPEN\", \"ACKNOWLEDGED\"] }"

# Operator side: a widget screen (isWidget) with the call button. Embed it in the MES Core Control Panel with a
# Screen Widget whose screenParams are { "workunitId": $metadata.urlParameters.id }, so the operator never leaves
# the station. The widget reads its parameter as $metadata.urlParameters.workunitId.
s = Screen("AndonCallButton", "Andon Call", widget=True)
card(s, "ROOT", "raiseCard")
text(s, "raiseCard", "raiseTitle", "Need help?", 18)
form(s, "raiseCard", "raiseForm", "RaiseForm", "AndonCall", auto=False)
box(s, "raiseForm", "raiseRow")
select(s, "raiseRow", "raiseType", "RaiseForm", "andonType", "Help needed", "AndonType", "name", "220px",
       required=True, filter_expr="{ \"active\": { \"_eq\": true } }")
field(s, "raiseRow", "raiseComment", "TextInput", "RaiseForm", "comment", "Comment (optional)", "280px")
button(s, "raiseRow", "raiseBtn", "RaiseButton", "Call for help",
       call_flow(AN, ("{ \"ACTION\": \"raise\", \"workunitId\": " + WU + ", "
                      "\"andonTypeId\": $components.RaiseForm.data.andonType.id, "
                      "\"comment\": $components.RaiseForm.data.comment, \"userId\": $metadata.user.id }"),
                 "$components.LineCalls.fn.search();\n$components.RaiseForm.fn.setValue(\"comment\", null)"),
       disabled=f"$not({WU}) or $not($components.RaiseForm.data.andonType.id)", color="error", width="240px",
       height="64px")
table(s, "raiseCard", "lineCalls", "LineCalls", "AndonCall", live=True,
      parameters=("{\n  \"filter\": { \"workunitId\": { \"_eq\": $coalesce([" + WU + ", \"-1\"]) }, " + OPEN + " },\n"
                  "  \"orderBy\": [{ \"field\": \"raisedAt\", \"direction\": \"asc\" }]\n}"))
col(s, "lineCalls", "lcType", "andonType.name", "Help needed")
col(s, "lineCalls", "lcStatus", "status", "Status")
col(s, "lineCalls", "lcRaised", "raisedAt", "Raised", "datetime")
s.save("solution/core-extension/screens")

# Supervisor and responder side: every open call, acknowledged and resolved here. Calls are raised from the
# operator station, not here.
SELA = "$components.AndonTable.selectedRows[0]"
s = Screen("AndonBoard", "Andon")
text(s, "ROOT", "title", "Andon", 24)
card(s, "ROOT", "openCard")
text(s, "openCard", "openTitle", "Open calls", 18)
table(s, "openCard", "table", "AndonTable", "AndonCall", selectable="single", live=True,
      parameters="{\n  \"filter\": { " + OPEN + " },\n  \"orderBy\": [{ \"field\": \"raisedAt\", \"direction\": \"asc\" }]\n}")
col(s, "table", "aNum", "number", "Call", "integer", 90)
col(s, "table", "aWu", "workunit.code", "Workunit")
col(s, "table", "aWuName", "workunit.name", "Machine")
col(s, "table", "aType", "andonType.name", "Help needed")
col(s, "table", "aColor", "andonType.lightColor", "Light")
col(s, "table", "aStatus", "status", "Status")
col(s, "table", "aRaised", "raisedAt", "Raised", "datetime")
col(s, "table", "aComment", "comment", "Comment")
form(s, "openCard", "respForm", "ResolveForm", "AndonCall", auto=False)
box(s, "respForm", "respRow")
field(s, "respRow", "note", "TextInput", "ResolveForm", "resolutionNote", "What was done", "360px")
button(s, "respRow", "ackBtn", "AckButton", "Acknowledge",
       call_flow(AN, "{ \"ACTION\": \"acknowledge\", \"andonCallId\": " + SELA + ".id, \"userId\": $metadata.user.id }",
                 "$components.AndonTable.fn.search()"),
       disabled=f"{SELA}.status != \"OPEN\"", color="secondary")
button(s, "respRow", "resolveBtn", "ResolveButton", "Resolve",
       call_flow(AN, ("{ \"ACTION\": \"resolve\", \"andonCallId\": " + SELA + ".id, "
                      "\"resolutionNote\": $components.ResolveForm.data.resolutionNote, \"userId\": $metadata.user.id }"),
                 "$components.AndonTable.fn.search();\n$components.ResolveForm.fn.setValue(\"resolutionNote\", null)"),
       disabled=f"$not({SELA}.id) or $not($components.ResolveForm.data.resolutionNote)")
s.save("solution/core-extension/screens")

# ------------------------------------------------------------------ Scrap Pareto (Lab 12b, on MES Core)
# Scrap is MES Core ProductionHistory with scrap = true, grouped by ScrapReason, for one Workcenter (line).
PARETO = "$components.Screen.context.pareto"
s = Screen("ScrapPareto", "Scrap Pareto")
text(s, "ROOT", "title", "Scrap by reason", 24)
box(s, "ROOT", "filterBox")
form(s, "filterBox", "filterForm", "ParetoFilter", "ProductionHistory", auto=False)
box(s, "filterForm", "fRow")
field(s, "fRow", "fFrom", "DateTimeInput", "ParetoFilter", "from", "From", "220px", required=True)
field(s, "fRow", "fTo", "DateTimeInput", "ParetoFilter", "to", "To", "220px", required=True)
select(s, "fRow", "fLine", "ParetoFilter", "workcenter", "Line", "Workcenter", "name", "220px", required=True)
button(s, "fRow", "run", "ShowButton", "Show",
       [{"type": "transformation", "transformation": (
           "$components.Screen.fn.setContextValue(\"pareto\", $executeFlow(\"mesDevCourseCoreScrapPareto\", {\n"
           "  \"from\": $components.ParetoFilter.data.from,\n  \"to\": $components.ParetoFilter.data.to,\n"
           "  \"workcenterId\": $components.ParetoFilter.data.workcenter.id\n}))")}],
       disabled=("$not($components.ParetoFilter.data.from and $components.ParetoFilter.data.to "
                 "and $components.ParetoFilter.data.workcenter.id)"))
card(s, "ROOT", "chartCard")
form(s, "chartCard", "chartForm", "ParetoResult", "ProductionHistory", auto=False)
box(s, "chartForm", "chartBody", "column")
display(s, "chartBody", "total", "ParetoResult", "Scrapped units",
        f"{PARETO}.total > 0 ? $string({PARETO}.total) : \"Pick a time range and line, then Show.\"", font="h4")
display(s, "chartBody", "bars", "ParetoResult", "By reason, largest first",
        (f"$join({PARETO}.bars.(reason & \": \" & $string(qty) & \" (\" & $string($round(pct * 100)) & "
         "\"%, cumulative \" & $string($round(cumPct * 100)) & \"%)\"), \"\\n\")"), font="body1")
s.save("solution/core-extension/screens")
print("ok")
