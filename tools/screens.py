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


def row_T(expr, key):
    """A transform over the element's own row or form data (data.<path>), listed as payload fields."""
    payload = sorted(set(re.findall(r"\bdata(?:\.[A-Za-z0-9_]+)+", expr)))
    return {"__transform": expr, "__dynamicFields": {"payload": payload, "context": []}, "__cacheKey": key,
            "__remote": False}


class Screen:
    def __init__(self, name, title, page_load=None, widget=False):
        self.name, self.title, self.widget = name, title, widget
        self.counts = {}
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
             "justifyItems": "start", "style": {}, "gap": "8px"}
    props.update(over)
    s.add(parent, nid, "Container", **props)


def card(s, parent, nid, direction="column", **over):
    box(s, parent, nid, direction, **dict(dict(padding=16, margin=0, shadow=True, borderRadius=8, background="paper",
                                                 gap="12px", alignItems="stretch", flexWrap=False), **over))


def badge(s, tbl, nid, path, label, color_path, width):
    """A cell colored by a record's color field, as MES Core's control panel does (backgroundColorFieldPath)."""
    col(s, tbl, nid, path, label, width=width, fields=[path, color_path])
    s.design[nid]["props"].update(backgroundColorFieldPath=color_path, headerAlign="center",
                                  style={"justifyContent": "center", "alignItems": "center", "fontWeight": 600})


def grid(s, parent, nid, columns, rows=None, **over):
    """Equal cells: repeat(columns, 1fr), and repeat(rows, 1fr) when rows is given."""
    extra = {"layout": "grid", "columns": columns, "gap": "16px", "justifyItems": "stretch", "flexWrap": False}
    if rows:
        extra["rows"] = rows
    box(s, parent, nid, "row", **dict(extra, **over))


def header(s, title, size=24):
    """Title on the left and the screen's actions on the right, on one line. Returns the actions box."""
    box(s, "ROOT", "header", padding=0, flexWrap=False, justifyContent="space-between")
    text(s, "header", "title", title, size, width="auto")
    box(s, "header", "actions", padding=0, flexWrap=False, justifyContent="flex-end", width="auto")
    return "actions"


def text(s, parent, nid, value, size=16, width="100%"):
    key = "t" + hashlib.sha1(f"{s.name}/{nid}".encode()).hexdigest()[:10]
    s.add(parent, nid, "RichText", width=width, height="auto", content={"blocks": [
        {"key": key, "text": value, "type": "unstyled", "depth": 0,
         "inlineStyleRanges": [{"offset": 0, "length": len(value), "style": f"fontsize-{size}"}],
         "entityRanges": [], "data": {}}], "entityMap": {}})


def form(s, parent, nid, ename, model, fields=None, parameters=None, auto=True, live=False, wrap=True, **over):
    """A Form on its own takes a share of its parent's free space, leaving blank space above a growing table.
    wrap puts it in a content-sized container, so it is only as tall as its fields."""
    if wrap:
        box(s, parent, nid + "Box", "column", padding=0, gap="0px", width=over.get("width", "100%"))
        parent = nid + "Box"
    q = {"api": "Application", "model": model, "query": None, "dataPath": "edges[0]",
         "dataTransform": {"transform": None, "remote": True}, "dataSubscription": {"enabled": live},
         "autoLoad": auto, "fields": fields or ["id"], "disableDataChangeIndicator": True}
    if parameters:
        q["parameters"] = parameters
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
          sort=None, name=None, height=None, fit=False):
    """By default a table grows (flexGrow, height auto) into the rest of its parent, below the parent's title
    or toolbar; the parent must have a height of its own: a card that grows, or a grid cell. A 100% height would
    draw the table over that title. Pass a fixed height for a table in a card whose height follows its content."""
    q = {"api": "Application", "model": model, "query": None, "dataPath": "edges",
         "dataTransform": {"transform": None, "remote": True}, "dataSubscription": {"enabled": live},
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


def col(s, tbl, nid, path, label, fmt="text", width=None, data=None, style=None, fields=None):
    """Returns the column's element name, which defaultSort refers to. data and style are JSONata over the row
    (data.<field>); fields adds what they read to the table's query."""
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
    if width:
        props["width"] = int(str(width).rstrip("px"))  # AG Grid takes a number of pixels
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

# ------------------------------------------------------------------ Work Order List (Lab 3, MES Core WorkOrder)
# Layout used by every list screen: a title, then one card whose toolbar holds the filters and the actions, above a
# table sized to its rows.
s = Screen("WorkOrderList", "Work Orders")
header(s, "Work orders")
card(s, "ROOT", "listCard", flexGrow=True)
form(s, "listCard", "filterForm", "FilterForm", "WorkOrder", auto=False)
box(s, "filterForm", "filters", padding=0, flexWrap=False, alignItems="flex-end")
select(s, "filters", "statusFilter", "FilterForm", "workOrderStatus", "Status", "WorkOrderStatus", "name", "220px",
       predicate="_eq")
select(s, "filters", "productFilter", "FilterForm", "product", "Product", "Product", "name", "260px", predicate="_eq")
field(s, "filters", "externalFilter", "TextInput", "FilterForm", "externalId", "ERP order", "220px",
      predicate="_contains")
button(s, "filters", "searchButton", "SearchButton", "Search",
       [{"type": "transformation", "transformation": "$components.WorkOrderTable.fn.search()"}], color="secondary")
# The actions sit on the same toolbar, on the right, next to the rows they act on.
box(s, "filters", "filterActions", padding=0, flexWrap=False, justifyContent="flex-end", width="auto", flexGrow=True)
button(s, "filterActions", "openButton", "OpenButton", "Open",
       nav(f"\"{MOD}/workOrders/\" & $components.WorkOrderTable.selectedRows[0].id"),
       disabled="$count($components.WorkOrderTable.selectedRows) != 1", color="secondary")
button(s, "filterActions", "releaseButton", "ReleaseButton", "Release selected",
       call_flow("mesDevCourseScreenReleaseOrders", "{ \"ids\": [$components.WorkOrderTable.selectedRows.id] }",
                 "$components.WorkOrderTable.fn.search()"),
       disabled="$count($components.WorkOrderTable.selectedRows) = 0", color="secondary")
button(s, "filterActions", "newButton", "NewButton", "New order", nav(f"\"{MOD}/workOrders/new\""))
table(s, "listCard", "table", "WorkOrderTable", "WorkOrder", filter_form="FilterForm", selectable="multiple", fit=True)
num = col(s, "table", "cNumber", "number", "Order", width=180)
col(s, "table", "cExt", "externalId", "ERP order", width=180)
col(s, "table", "cProduct", "product.name", "Product", width=320)
col(s, "table", "cStatus", "workOrderStatus.name", "Status", width=160)
col(s, "table", "cQty", "quantity", "Quantity", "integer", width=140)
col(s, "table", "cCreated", "createdAt", "Created", "datetime", width=520)
s.design["table"]["props"]["defaultSort"] = [{"field": num, "direction": "desc"}]
s.save("solution/screens")

# ------------------------------------------------------------------ Work Order Detail (Lab 3)
# Route /mesDevCourse/workOrders/:id. The Save button calls an upsert, so the same screen creates and edits.
# New orders start Planned; Release (Screen 01 flow) dispatches them to the line.
SAVE_WO = ("mutation ($payload: [WorkOrderUpsertPayloadInput!]!) { upsertWorkOrder(payload: $payload) { id } }")
SAVE_PRE = ("(\n  $d := $components.OrderForm.data;\n  $v := {\n    \"number\": $d.number, \"productId\": $d.product.id,\n"
            "    \"quantity\": $d.quantity, \"scheduledStartAt\": $d.scheduledStartAt\n  };\n"
            "  { \"payload\": [{ \"where\": { \"id\": $coalesce([$d.id, $d.number]) },\n"
            "    \"create\": $merge([$v, { \"id\": $d.number, \"workOrderStatusId\": \"Planned\", \"active\": true }]), \"update\": $v }] }\n)")
s = Screen("WorkOrderDetail", "Work Order")
box(s, "ROOT", "header", padding=0, flexWrap=False, justifyContent="space-between")
form(s, "header", "titleForm", "TitleForm", "WorkOrder", auto=False, width="auto", wrap=False)
display(s, "titleForm", "title", "TitleForm", "",
        "$components.OrderForm.data.id ? \"Work order \" & $components.OrderForm.data.number : \"New work order\"",
        font="h5")
box(s, "header", "actions", padding=0, flexWrap=False, justifyContent="flex-end", width="auto")
button(s, "actions", "back", "BackButton", "Back", nav(f"\"{MOD}/workOrders\""), color="secondary")
button(s, "actions", "save", "SaveButton", "Save",
       [{"type": "mutation", "api": "Application", "mutation": SAVE_WO, "transforms": {"pre": SAVE_PRE}},
        {"type": "message", "title": "Saved", "message": "Work order saved", "severity": "success"},
        {"type": "transformation", "transformation": "$components.OrderForm.fn.loadData()"}],
       disabled="$components.OrderForm.formState.hasValidationErrors")
card(s, "ROOT", "orderCard")
form(s, "orderCard", "form", "OrderForm", "WorkOrder",
     fields=["id", "number", "quantity", "scheduledStartAt", "externalId", "createdAt", "updatedAt",
             "workOrderStatus.id", "workOrderStatus.name", "product.id", "product.name"],
     parameters="{\n  \"filter\": { \"id\": { \"_eq\": $coalesce([$metadata.urlParameters.id, \"-1\"]) } },\n  \"first\": 1\n}")
grid(s, "form", "cols", 2, alignItems="flex-start")
box(s, "cols", "left", "column", padding=0)
box(s, "cols", "right", "column", padding=0)
field(s, "left", "number", "TextInput", "OrderForm", "number", "Order number", required=True)
select(s, "left", "product", "OrderForm", "product", "Product", "Product", "name", required=True)
field(s, "left", "qty", "IntegerInput", "OrderForm", "quantity", "Quantity", required=True)
field(s, "left", "start", "DateTimeInput", "OrderForm", "scheduledStartAt", "Scheduled start")
# MES Core leaves actualStartAt and actualFinishAt empty, so the record's own times are shown.
STAMP = "data.{0} ? $fromMillis($toMillis(data.{0}), \"[M]/[D]/[Y] [H01]:[m01]\") & \" UTC\" : \"\""
for nid, path, label, expr in [
        ("status", "workOrderStatus.name", "Status", "$exists(data.workOrderStatus.name) ? data.workOrderStatus.name : \"New\""),
        ("ext", "externalId", "ERP order", "$exists(data.externalId) ? data.externalId : \"Entered in MES\""),
        ("created", "createdAt", "Created", STAMP.format("createdAt")), ("updated", "updatedAt", "Last change", STAMP.format("updatedAt"))]:
    display(s, "right", nid, "OrderForm", label, expr, path=path, font="body1")
card(s, "ROOT", "recCard")
text(s, "recCard", "recTitle", "Production history (MES Core)", 18)
table(s, "recCard", "records", "HistoryTable", "ProductionHistory", fit=True,
      parameters=("{\n  \"filter\": { \"workOrderProcessDistribution\": { \"workOrderProcess\": { \"workOrderId\": "
                  "{ \"_eq\": $coalesce([$metadata.urlParameters.id, \"-1\"]) } } } },\n"
                  "  \"orderBy\": [{ \"field\": \"occurAt\", \"direction\": \"desc\" }]\n}"))
col(s, "records", "rTime", "occurAt", "Time", "datetime", width=220)
col(s, "records", "rWu", "workunit.name", "Machine", width=380)
col(s, "records", "rQty", "quantity", "Quantity", "integer", width=140)
col(s, "records", "rScrap", "scrap", "Scrap", "checkmark", width=120)
col(s, "records", "rReason", "scrapReason.message", "Scrap reason", width=600)
s.save("solution/screens")

# ------------------------------------------------------------------ Line Board (Labs 4 and 7)
# Route /mesDevCourse/line/:line, where line is the MES Core Workcenter id (LINE1). Read only: operators run
# orders, states and scrap from MES Core's own control panel; this board shows what the edge and Core recorded.
LINE = "$metadata.urlParameters.line"
s = Screen("LineBoard", "Line Board")
acts = header(s, "Line board")
button(s, acts, "refresh", "RefreshButton", "Refresh",
       [{"type": "transformation", "transformation": "(\n  $components.WorkunitTable.fn.search();\n  $components.LoadedTable.fn.search();\n"
         "  $components.EdgeTable.fn.search();\n  $components.StateHistoryTable.fn.search()\n)"}], color="secondary")
box(s, "ROOT", "board", "column", padding=0, gap="16px")
card(s, "board", "wuCard")
text(s, "wuCard", "wuTitle", "Machines now", 18)
table(s, "wuCard", "wuTable", "WorkunitTable", "Workunit", fit=True,
      parameters=("{\n  \"filter\": { \"workcenterId\": { \"_eq\": " + LINE + " } },\n"
                  "  \"orderBy\": [{ \"field\": \"code\", \"direction\": \"asc\" }]\n}"))
col(s, "wuTable", "wCode", "code", "Machine", width=120)
col(s, "wuTable", "wName", "name", "Name", width=420)
badge(s, "wuTable", "wState", "currentStateHistory.state.name", "State", "currentStateHistory.state.color", 320)
col(s, "wuTable", "wMode", "currentStateHistory.mode.name", "Mode", width=240)
col(s, "wuTable", "wSince", "currentStateHistory.occurAt", "Since", "datetime", width=390)
card(s, "board", "loadCard")
text(s, "loadCard", "loadTitle", "Orders loaded on machines", 18)
table(s, "loadCard", "loadTable", "LoadedTable", "ProductionSetupOutput", fit=True,
      parameters="{\n  \"filter\": { \"workunit\": { \"workcenterId\": { \"_eq\": " + LINE + " } } }\n}")
col(s, "loadTable", "lWu", "workunit.code", "Machine", width=120)
col(s, "loadTable", "lOrder", "workOrderProcess.workOrder.number", "Order", width=220)
col(s, "loadTable", "lProduct", "workOrderProcess.workOrder.product.name", "Product", width=520)
col(s, "loadTable", "lQty", "quantity", "Planned", "integer", width=210)
col(s, "loadTable", "lGood", "produced", "Good", "integer", width=210)
col(s, "loadTable", "lScrap", "scrapped", "Scrap", "integer", width=210)
card(s, "board", "edgeCard")
text(s, "edgeCard", "edgeTitle", "Edge links (units counted with no order loaded)", 18)
table(s, "edgeCard", "edgeTable", "EdgeTable", "EdgeMachine", fit=True,
      parameters="{\n  \"filter\": { \"workunit\": { \"workcenterId\": { \"_eq\": " + LINE + " } } }\n}")
col(s, "edgeTable", "eWu", "workunit.code", "Machine", width=120)
col(s, "edgeTable", "ePath", "edgePath", "Edge path", width=480)
col(s, "edgeTable", "eProfile", "integrationProfile", "Profile", width=250)
col(s, "edgeTable", "eGood", "unloadedGoodCount", "No-order good", "integer", width=320)
col(s, "edgeTable", "eRej", "unloadedRejectCount", "No-order reject", "integer", width=320)
card(s, "board", "histCard")
text(s, "histCard", "histTitle", "State history on this line", 18)
table(s, "histCard", "histTable", "StateHistoryTable", "WorkunitStateHistory", fit=True,
      parameters=("{\n  \"filter\": { \"workunit\": { \"workcenterId\": { \"_eq\": " + LINE + " } } },\n"
                  "  \"orderBy\": [{ \"field\": \"occurAt\", \"direction\": \"desc\" }],\n  \"first\": 15\n}"))
col(s, "histTable", "hWu", "workunit.code", "Machine", width=120)
col(s, "histTable", "hAt", "occurAt", "At", "datetime", width=330)
badge(s, "histTable", "hState", "state.name", "State", "state.color", 400)
col(s, "histTable", "hCat", "state.stateCategory.name", "Category", width=340)
col(s, "histTable", "hShift", "schedule.name", "Shift", width=280)
s.save("solution/screens")

# ------------------------------------------------------------------ OEE Dashboard (Lab 8)
# $executeFlow reaches only backend flows. A Screen flow runs from an action's flow step, whose post transform
# receives the flow's response as $. The Refresh button holds that action, and the page load presses it.
s = Screen("OeeDashboard", "OEE", page_load="$components.LoadTodayButton.fn.execute()")
acts = header(s, "Line 1 OEE")
button(s, acts, "loadToday", "LoadTodayButton", "Refresh",
       [{"type": "transformation", "transformation": (
           "(\n  /* $executeFlow returns the flow's response */\n"
           "  $r := $executeFlow(\"mesDevCourseScreenOeeToday\", { \"variables\": {} });\n"
           "  $t := $exists($r.day) ? $r : $exists($r.data.day) ? $r.data : $r;\n"
           "  $pct := function($v) { $type($v) = \"number\" ? $string($round($v * 100, 1)) & \"%\" : \"-\" };\n"
           "  $f := $components.TodayTiles.fn;\n"
           "  $f.setValue(\"oee\", $pct($t.oee)); $f.setValue(\"availability\", $pct($t.availability));\n"
           "  $f.setValue(\"performance\", $pct($t.performance)); $f.setValue(\"quality\", $pct($t.quality))\n)")}],
       color="secondary")
form(s, "ROOT", "tiles", "TodayTiles", "OeeShiftResult", auto=False)
grid(s, "tiles", "tileRow", 4, padding=0)
for nid, key, label in [("tOee", "oee", "OEE, latest shift day"), ("tA", "availability", "Availability"),
                        ("tP", "performance", "Performance"), ("tQ", "quality", "Quality")]:
    card(s, "tileRow", nid + "Card", padding=20)
    display(s, nid + "Card", nid, "TodayTiles", label,
            f"$exists(data.{key}) ? data.{key} : \"-\"", path=key, font="h3")
card(s, "ROOT", "resultsCard")
form(s, "resultsCard", "filterForm", "OeeFilter", "OeeShiftResult", auto=False)
box(s, "filterForm", "fRow", padding=0, flexWrap=False, alignItems="flex-end")
text(s, "fRow", "resultsTitle", "Results by shift", 18, width="auto")
box(s, "fRow", "fRight", padding=0, flexWrap=False, justifyContent="flex-end", alignItems="flex-end", flexGrow=True,
    width="auto")
select(s, "fRight", "fWc", "OeeFilter", "workunit", "Machine", "Workunit", "name", "240px", predicate="_eq")
button(s, "fRight", "fSearch", "SearchButton", "Search",
       [{"type": "transformation", "transformation": "$components.OeeTable.fn.search()"}], color="secondary")
table(s, "resultsCard", "table", "OeeTable", "OeeShiftResult", filter_form="OeeFilter", fit=True)
date_col = col(s, "table", "oDate", "shiftDate", "Date", "date", width=120)
col(s, "table", "oShift", "schedule.name", "Shift", width=110)
col(s, "table", "oWc", "workunit.name", "Machine", width=330)
col(s, "table", "oGood", "goodCount", "Good", "integer", width=110)
col(s, "table", "oScrap", "scrapCount", "Scrap", "integer", width=110)
col(s, "table", "oDown", "downtimeSeconds", "Downtime (min)", "float", width=150,
    data="$round(data.downtimeSeconds / 60, 1)")
for nid, path, label in [("oA", "availability", "Availability"), ("oP", "performance", "Performance"),
                         ("oQ", "quality", "Quality"), ("oO", "oee", "OEE")]:
    col(s, "table", nid, path, label, "text", width=130,
        data=f"$type(data.{path}) = \"number\" ? $string($round(data.{path} * 100, 1)) & \"%\" : \"\"")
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
box(s, "raiseForm", "raiseRow", padding=0, flexWrap=False, alignItems="flex-end")
select(s, "raiseRow", "raiseType", "RaiseForm", "andonReason", "Help needed", "AndonReason", "name", "220px",
       required=True, filter_expr="{ \"active\": { \"_eq\": true } }")
field(s, "raiseRow", "raiseComment", "TextInput", "RaiseForm", "comment", "Comment (optional)", "280px")
button(s, "raiseRow", "raiseBtn", "RaiseButton", "Call for help",
       call_flow(AN, ("{ \"ACTION\": \"raise\", \"workunitId\": " + WU + ", "
                      "\"andonReasonId\": $components.RaiseForm.data.andonReason.id, "
                      "\"comment\": $components.RaiseForm.data.comment, \"userId\": $metadata.user.id }"),
                 "$components.LineCalls.fn.search();\n$components.RaiseForm.fn.setValue(\"comment\", null)"),
       disabled=f"$not({WU}) or $not($components.RaiseForm.data.andonReason.id)", color="error", width="240px",
       height="64px")
table(s, "raiseCard", "lineCalls", "LineCalls", "AndonCall", live=True, height="240px",
      parameters=("{\n  \"filter\": { \"workunitId\": { \"_eq\": $coalesce([" + WU + ", \"-1\"]) }, " + OPEN + " },\n"
                  "  \"orderBy\": [{ \"field\": \"raisedAt\", \"direction\": \"asc\" }]\n}"))
col(s, "lineCalls", "lcType", "andonReason.name", "Help needed")
col(s, "lineCalls", "lcStatus", "status", "Status")
col(s, "lineCalls", "lcRaised", "raisedAt", "Raised", "datetime")
s.save("solution/core-extension/screens")

# Supervisor and responder side: every open call, acknowledged and resolved here. Calls are raised from the
# operator station, not here.
SELA = "$components.AndonTable.selectedRows[0]"
LIGHT = ("( $c := data.andonReason.customData.lightColor;\n"
         "  { \"background\": $lookup({ \"RED\": \"#d32f2f\", \"AMBER\": \"#f9a825\", \"BLUE\": \"#1976d2\", "
         "\"GREEN\": \"#388e3c\", \"WHITE\": \"#eeeeee\" }, $c),\n"
         "    \"color\": $c in [\"WHITE\", \"AMBER\"] ? \"#212121\" : \"#fff\", \"fontWeight\": 600,\n"
         "    \"justifyContent\": \"center\", \"borderRadius\": \"4px\" } )")
s = Screen("AndonBoard", "Andon")
acts = header(s, "Andon")
button(s, acts, "refresh", "RefreshButton", "Refresh",
       [{"type": "transformation", "transformation": "$components.AndonTable.fn.search()"}], color="secondary")
card(s, "ROOT", "openCard", flexGrow=True)
# The response toolbar sits above the calls it acts on; its buttons wake up when a call is selected.
text(s, "openCard", "openTitle", "Open calls", 18)
form(s, "openCard", "respForm", "ResolveForm", "AndonCall", auto=False)
box(s, "respForm", "respRow", padding=0, flexWrap=False, alignItems="flex-end")
# Next to the title, at the left edge of the calls, not across the page from them.
box(s, "respRow", "respRight", padding=0, flexWrap=False, justifyContent="flex-start", alignItems="flex-end",
    width="auto")
field(s, "respRight", "note", "TextInput", "ResolveForm", "resolutionNote", "What was done", "420px",
      disabled=T(f"$not($exists({SELA}.id))", "noteDisabled"))
button(s, "respRight", "ackBtn", "AckButton", "Acknowledge",
       call_flow(AN, "{ \"ACTION\": \"acknowledge\", \"andonCallId\": " + SELA + ".id, \"userId\": $metadata.user.id }",
                 "$components.AndonTable.fn.search()"),
       disabled=f"$not($exists({SELA}.status) and {SELA}.status = \"OPEN\")", color="secondary")
button(s, "respRight", "resolveBtn", "ResolveButton", "Resolve",
       call_flow(AN, ("{ \"ACTION\": \"resolve\", \"andonCallId\": " + SELA + ".id, "
                      "\"resolutionNote\": $components.ResolveForm.data.resolutionNote, \"userId\": $metadata.user.id }"),
                 "$components.AndonTable.fn.search();\n$components.ResolveForm.fn.setValue(\"resolutionNote\", null)"),
       disabled=f"$not($exists({SELA}.id) and $exists($components.ResolveForm.data.resolutionNote) and "
                "$components.ResolveForm.data.resolutionNote != \"\")")
text(s, "openCard", "openHint", "Operators raise calls from the Andon widget on the MES Core control panel. "
     "Select a call here to acknowledge it, or describe what was done and resolve it.", 14)
table(s, "openCard", "table", "AndonTable", "AndonCall", selectable="single", fit=True,
      parameters="{\n  \"filter\": { " + OPEN + " },\n  \"orderBy\": [{ \"field\": \"raisedAt\", \"direction\": \"asc\" }]\n}")
col(s, "table", "aNum", "number", "Call", "integer", 90)
col(s, "table", "aWuName", "workunit.name", "Machine", width=260)
col(s, "table", "aType", "andonReason.name", "Help needed", width=200)
# customData is a JSON field: fetch it whole and show its lightColor as a colored badge.
col(s, "table", "aColor", "andonReason.customData", "Light", width=110,
    data="data.andonReason.customData.lightColor", style=LIGHT)
col(s, "table", "aStatus", "status", "Status", width=150)
col(s, "table", "aRaised", "raisedAt", "Raised", "datetime", width=200)
col(s, "table", "aComment", "comment", "Comment", width=480)
s.save("solution/core-extension/screens")

# ------------------------------------------------------------------ Scrap Pareto (Lab 12b, on MES Core)
# Scrap is MES Core ProductionHistory with scrap = true, grouped by ScrapReason, for one Workcenter (line).
s = Screen("ScrapPareto", "Scrap Pareto")
header(s, "Scrap by reason")
card(s, "ROOT", "filterCard")
form(s, "filterCard", "filterForm", "ParetoFilter", "ProductionHistory", auto=False)
box(s, "filterForm", "fRow", padding=0, flexWrap=False, alignItems="flex-end")
field(s, "fRow", "fFrom", "DateTimeInput", "ParetoFilter", "from", "From", "240px")
field(s, "fRow", "fTo", "DateTimeInput", "ParetoFilter", "to", "To", "240px")
select(s, "fRow", "fLine", "ParetoFilter", "workcenter", "Line", "Workcenter", "name", "240px")
box(s, "fRow", "fRight", padding=0, flexWrap=False, justifyContent="flex-start", width="auto")
button(s, "fRight", "run", "ShowButton", "Show",
       [{"type": "transformation", "transformation": (
           "(\n  $q := $components.ParetoFilter.data;\n"
           "  /* $executeFlow returns the flow's response: { total, bars } */\n"
           "  $r := $executeFlow(\"mesDevCourseCoreScrapPareto\", { \"variables\": {\n"
           "    \"from\": $q.from, \"to\": $q.to, \"workcenterId\": $q.workcenter.id } });\n"
           "  $p := $exists($r.total) ? $r : $r.data;\n  $f := $components.ParetoResult.fn;\n"
           "  $f.setValue(\"total\", $p.total > 0 ? $string($p.total) : \"None in that range\");\n"
                    "  /* one bar per reason, 40 blocks for the largest */\n"
           "  $top := $max($p.bars.qty);\n"
           "  $lines := [$p.bars.(reason & \"  \" & $pad(\"\", $round(40 * qty / $top), \"\u2588\") & \"  \" & $string(qty) & \" (\" & "
           "$string($round(pct * 100)) & \"%, cumulative \" & $string($round(cumPct * 100)) & \"%)\")];\n"
           "  /* a display shows one line, so each bar has its own row */\n"
           "  $map([1..6], function($i) { $f.setValue(\"bar\" & $i, $count($lines) >= $i ? $lines[$i - 1] : \"\") })\n)")}])
text(s, "filterCard", "filterHint", "Leave a field blank to use the last 7 days and every line.", 14)
card(s, "ROOT", "chartCard", flexGrow=True)
form(s, "chartCard", "chartForm", "ParetoResult", "ProductionHistory", auto=False)
grid(s, "chartForm", "chartBody", 2, padding=0, alignItems="flex-start")
display(s, "chartBody", "total", "ParetoResult", "Scrapped units",
        "$exists(data.total) ? data.total : \"Press Show.\"", path="total", font="h5")
box(s, "chartBody", "bars", "column", padding=0, gap="0px")
text(s, "bars", "barsTitle", "By reason, largest first", 14)
for i in range(1, 7):
    display(s, "bars", f"bar{i}", "ParetoResult", "", path=f"bar{i}", font="body1")
s.save("solution/core-extension/screens")
print("ok")
