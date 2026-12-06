"""Generate Fuuz screen (Craft.js flat node map) files for the course reference app."""
import json, os, re, sys

OUT = sys.argv[1]
CANVAS = {"Screen", "Container", "Form", "Table", "ButtonsGroup", "GridCell", "Cards"}


class Screen:
    def __init__(self, name, title, root_props=None):
        self.name, self.title = name, title
        self.counts = {}
        self.design = {"ROOT": {
            "type": {"resolvedName": "Screen"}, "isCanvas": True,
            "props": dict({"padding": 16, "margin": 0, "flexDirection": "column", "flexWrap": False,
                           "alignItems": "stretch", "justifyContent": "flex-start", "width": "100%",
                           "height": "100%", "hidden": False, "flexGrow": False, "shadow": False,
                           "borderRadius": 0, "gap": "12px"}, **(root_props or {})),
            "displayName": "Screen", "custom": {"elementName": "Screen", "elementCounts": self.counts},
            "parent": None, "hidden": False, "nodes": [], "linkedNodes": {}}}

    def add(self, parent, nid, kind, element_name=None, **props):
        display = {"TableColumn": "Column", "RichText": "Text", "SelectInput": "Select"}.get(kind, kind)
        self.counts[kind] = self.counts.get(kind, 0) + 1
        ename = element_name or f"{kind}{self.counts[kind]}"
        defaults = {}
        if kind not in CANVAS and kind not in ("TableColumn", "RichText", "FlowButton", "ActionButton"):
            defaults = {"padding": 8, "width": "100%", "height": "auto", "validation": {"required": False},
                        "uniqueValidationEnabled": False, "visible": True}
        self.design[nid] = {"type": {"resolvedName": kind}, "isCanvas": kind in CANVAS,
                            "props": dict(defaults, **props), "displayName": display,
                            "custom": {"elementName": ename}, "parent": parent, "hidden": False,
                            "nodes": [], "linkedNodes": {}}
        self.design[parent]["nodes"].append(nid)
        return nid

    def save(self, folder):
        d = os.path.join(OUT, folder)
        os.makedirs(d, exist_ok=True)
        doc = {"components": [{"name": self.name, "tabTitle": self.title, "type": "canvas",
                               "props": {"design": self.design}}]}
        with open(os.path.join(d, f"{self.name}.json"), "w") as fh:
            json.dump(doc, fh, indent=2)
            fh.write("\n")


def T(expr, key, payload=(), context=None):
    """Transform object. Context paths are found automatically from $components / $metadata references."""
    if context is None:
        context = sorted(set(m.lstrip("$") for m in re.findall(r"\$(?:components|metadata)(?:\.[A-Za-z0-9_]+)+", expr)))
        context = [re.sub(r"\.fn\..*$", "", c) for c in context]
    return {"__transform": expr, "__dynamicFields": {"payload": list(payload), "context": list(context)},
            "__cacheKey": key, "__remote": False}


ROW = {"layout": "flex", "flexDirection": "row", "flexWrap": True, "alignItems": "center", "gap": "8px",
       "width": "100%", "padding": 0}
BAR = dict(ROW, flexWrap=False, justifyContent="flex-end")
CARD = {"padding": 16, "background": "paper", "shadow": True, "borderRadius": 8, "flexDirection": "column",
        "gap": "8px", "width": "100%"}
NO_FIELDS = {"fields": []}


def nav(url_expr):
    return [{"type": "navigation", "navigationType": "New Webpage", "target": T(url_expr, "navTarget"),
             "newWindow": False}]


def heading(s, parent, nid, text):
    s.add(parent, nid, "RichText", content=T(f"'<h2>{text}</h2>'", nid))


def col(s, table, nid, path, label, fmt="text", **kw):
    s.add(table, nid, "TableColumn", dataPath=path, label=label, format=fmt, sortable=True,
          query=NO_FIELDS, **kw)


def flow_button(s, parent, nid, ename, label, flow_id, flow_input, disabled=None, color=None, confirm=None,
                on_success=None):
    props = {"label": label, "flowId": flow_id, "flowInput": T(flow_input, nid + "Input"), "variant": "filled",
             "size": "md", "loading": True}
    if disabled:
        props["disabled"] = T(disabled, nid + "Disabled")
    if color:
        props["color"] = color
    if confirm:
        props["confirmMessage"] = confirm
    if on_success:
        props["onSuccess"] = on_success
    s.add(parent, nid, "FlowButton", ename, **props)


MOD = "/mesDevCourse"

# ------------------------------------------------------------------ Work Order List (Lab 3)
s = Screen("WorkOrderList", "Work Orders")
heading(s, "ROOT", "title", "Work orders")
s.add("ROOT", "filterForm", "Form", "FilterForm", query={"model": "WorkOrder", "autoLoad": False, "fields": []})
s.add("filterForm", "filters", "Container", **ROW)
s.add("filters", "statusFilter", "SelectInput", dataPath="status", label="Status", formElement="FilterForm",
      predicate="_in", multi=True, optionSource="static", width="240px",
      staticOptions=[{"label": v.title(), "value": v} for v in
                     ["PLANNED", "RELEASED", "RUNNING", "PAUSED", "COMPLETE", "CLOSED"]])
s.add("filters", "productFilter", "SelectInput", dataPath="productId", label="Product", formElement="FilterForm",
      predicate="_eq", optionSource="model", optionModel="Product", optionLabelField="name",
      optionValueField="id", width="240px")
s.add("filters", "externalFilter", "TextInput", dataPath="externalId", label="ERP order", formElement="FilterForm",
      predicate="_contains", width="200px")
s.add("ROOT", "actions", "Container", **BAR)
s.add("actions", "searchButton", "SearchButton", label="Search", tableElement="WorkOrderTable")
s.add("actions", "openButton", "ActionButton", label="Open", variant="outline",
      disabled=T("$count($components.WorkOrderTable.selectedRows) != 1", "openDisabled"),
      action=nav(f"'{MOD}/work-order?id=' & $components.WorkOrderTable.selectedRows[0].id"))
s.add("actions", "newButton", "ActionButton", label="New order", variant="outline",
      action=nav(f"'{MOD}/work-order'"))
flow_button(s, "actions", "releaseButton", "ReleaseButton", "Release selected", "mesDevCourseScreenReleaseOrders",
            "{ \"ids\": $components.WorkOrderTable.selectedRows.id }",
            disabled="$count($components.WorkOrderTable.selectedRows) = 0",
            on_success=[{"type": "transformation", "transformation": "$components.WorkOrderTable.fn.load()",
                         "remote": False}])
s.add("ROOT", "table", "Table", "WorkOrderTable",
      query={"api": "Application", "model": "WorkOrder", "autoLoad": True, "dataPath": "edges",
             "fields": ["id", "number", "externalId", "status", "plannedQuantity", "goodQuantity", "scrapQuantity",
                        "plannedStart", "product.code", "product.name", "area.name"]},
      filterForm="FilterForm", selectable="multiple", multiSelect=True, striped=True, highlightOnHover=True,
      defaultSort=[{"field": "number", "direction": "desc"}], pageSize=25)
col(s, "table", "cNumber", "number", "Order", "integer")
col(s, "table", "cExt", "externalId", "ERP order")
col(s, "table", "cProduct", "product.name", "Product")
col(s, "table", "cLine", "area.name", "Line")
col(s, "table", "cStatus", "status", "Status", "badge")
col(s, "table", "cPlanned", "plannedQuantity", "Planned", "integer")
col(s, "table", "cGood", "goodQuantity", "Good", "integer")
col(s, "table", "cScrap", "scrapQuantity", "Scrap", "integer")
col(s, "table", "cStart", "plannedStart", "Planned start", "datetime")
s.save("solution/screens")

# ------------------------------------------------------------------ Work Order Detail (Lab 3)
s = Screen("WorkOrderDetail", "Work Order")
s.add("ROOT", "bar", "Container", **dict(BAR, justifyContent="space-between"))
s.add("bar", "title", "RichText", content=T(
    "$components.OrderForm.data.number ? '<h2>Work order ' & $components.OrderForm.data.number & '</h2>' : '<h2>New work order</h2>'",
    "detailTitle"))
s.add("bar", "buttons", "Container", **BAR)
s.add("buttons", "back", "ActionButton", label="Back", variant="subtle",
      action=[{"type": "navigation", "navigationType": "Back", "back": True}])
s.add("buttons", "save", "ActionButton", label="Save", variant="filled",
      disabled=T("$not($components.OrderForm.formState.dirty)", "saveDisabled"),
      action=[{"type": "transformation", "transformation": "$components.OrderForm.fn.save()", "remote": False},
              {"type": "message", "title": "Saved", "message": "Work order saved", "severity": "success"}])
s.add("ROOT", "form", "Form", "OrderForm",
      query={"api": "Application", "model": "WorkOrder", "autoLoad": True, "dataPath": "edges[0]",
             "fields": ["id", "status"],
             "parameters": T("{ \"filter\": { \"id\": { \"_eq\": $metadata.urlParameters.id } }, \"first\": 1 }",
                             "orderParams")})
s.add("form", "cols", "Container", **dict(ROW, alignItems="flex-start", gap="16px"))
s.add("cols", "left", "Container", flexDirection="column", width="48%", flexGrow=True)
s.add("cols", "right", "Container", flexDirection="column", width="48%", flexGrow=True)
s.add("left", "product", "SelectInput", dataPath="productId", label="Product", formElement="OrderForm",
      optionSource="model", optionModel="Product", optionLabelField="name", optionValueField="id",
      validation={"required": True}, disabled=T("data.status != 'PLANNED' and $exists(data.id)", "lockProduct",
                                                 payload=["data.status", "data.id"]))
s.add("left", "line", "SelectInput", dataPath="areaId", label="Line", formElement="OrderForm",
      optionSource="model", optionModel="Area", optionLabelField="name", optionValueField="id",
      validation={"required": True})
s.add("left", "site", "SelectInput", dataPath="siteId", label="Site", formElement="OrderForm",
      optionSource="model", optionModel="Site", optionLabelField="name", optionValueField="id",
      validation={"required": True})
s.add("left", "qty", "IntegerInput", dataPath="plannedQuantity", label="Planned quantity", formElement="OrderForm",
      validation={"required": True, "minValue": "1", "disallowNegative": True})
s.add("left", "start", "DateTimeInput", dataPath="plannedStart", label="Planned start", formElement="OrderForm")
s.add("right", "status", "DisplayText", dataPath="status", label="Status", formElement="OrderForm")
s.add("right", "ext", "DisplayText", dataPath="externalId", label="ERP order", formElement="OrderForm")
s.add("right", "good", "DisplayText", dataPath="goodQuantity", label="Good", formElement="OrderForm")
s.add("right", "scrap", "DisplayText", dataPath="scrapQuantity", label="Scrap", formElement="OrderForm")
s.add("right", "actualStart", "DisplayText", dataPath="actualStart", label="Actual start", formElement="OrderForm")
s.add("right", "actualEnd", "DisplayText", dataPath="actualEnd", label="Actual end", formElement="OrderForm")
s.add("ROOT", "recTitle", "RichText", content=T("'<h3>Production records</h3>'", "recTitle"))
s.add("ROOT", "records", "Table", "RecordTable",
      query={"api": "Application", "model": "ProductionRecord", "autoLoad": True, "dataPath": "edges",
             "fields": ["id", "timestamp", "goodCount", "scrapCount", "source", "workCenter.name", "reasonCode.name"],
             "filterPredicate": T("{ \"workOrderId\": { \"_eq\": $metadata.urlParameters.id } }", "recFilter")},
      defaultSort=[{"field": "timestamp", "direction": "desc"}], pageSize=10, striped=True)
col(s, "records", "rTime", "timestamp", "Time", "datetime")
col(s, "records", "rWc", "workCenter.name", "Machine")
col(s, "records", "rGood", "goodCount", "Good", "integer")
col(s, "records", "rScrap", "scrapCount", "Scrap", "integer")
col(s, "records", "rReason", "reasonCode.name", "Scrap reason")
col(s, "records", "rSource", "source", "Source", "badge")
s.save("solution/screens")

# ------------------------------------------------------------------ Operator Station (Labs 4 and 7)
OP = "mesDevCourseScreenOperatorActions"
ORDER = "$components.CurrentOrder.data"
s = Screen("OperatorStation", "Operator Station", {"background": "dark"})
s.add("ROOT", "head", "Container", **dict(CARD, flexDirection="row", alignItems="center",
                                          justifyContent="space-between"))
s.add("head", "orderTitle", "RichText", content=T(
    f"{ORDER}.id ? '<h1>Order ' & {ORDER}.number & ' - ' & {ORDER}.product.name & '</h1>' : '<h1>No order released for this line</h1>'",
    "orderTitle"))
s.add("head", "orderStatus", "RichText", content=T(f"'<h2>' & {ORDER}.status & '</h2>'", "orderStatus"))
s.add("ROOT", "orderForm", "Form", "CurrentOrder",
      query={"api": "Application", "model": "WorkOrder", "autoLoad": True, "dataPath": "edges[0]",
             "fields": ["id", "number", "status", "plannedQuantity", "goodQuantity", "scrapQuantity", "product.name"],
             "parameters": T(("{ \"filter\": { \"areaId\": { \"_eq\": $metadata.urlParameters.line }, "
                              "\"status\": { \"_in\": [\"RUNNING\", \"PAUSED\", \"RELEASED\"] } }, "
                              "\"orderBy\": [{ \"field\": \"status\", \"direction\": \"desc\" }, { \"field\": \"plannedStart\", \"direction\": \"asc\" }], "
                              "\"first\": 1 }"), "currentOrderParams"),
             "dataSubscription": {"enabled": True, "topics": ["WorkOrder"]}})
s.add("orderForm", "counts", "Container", **dict(ROW, layout="grid", columns=3, gap="12px"))
for nid, path, label in [("kPlanned", "plannedQuantity", "Planned"), ("kGood", "goodQuantity", "Good"),
                         ("kScrap", "scrapQuantity", "Scrap")]:
    s.add("counts", nid, "DisplayText", dataPath=path, label=label, formElement="CurrentOrder", fontSize="48px",
          query=NO_FIELDS)
s.add("orderForm", "progress", "ProgressBar", dataPath="goodQuantity", label="Progress", formElement="CurrentOrder",
      query=NO_FIELDS, value=T("data.plannedQuantity > 0 ? data.goodQuantity / data.plannedQuantity * 100 : 0",
                                "progressValue", payload=["data.goodQuantity", "data.plannedQuantity"]))
s.add("ROOT", "orderButtons", "Container", **dict(BAR, justifyContent="flex-start"))
base = f"\"workOrderId\": {ORDER}.id"
flow_button(s, "orderButtons", "startBtn", "StartButton", "Start", OP, f"{{ \"ACTION\": \"start\", {base} }}",
            disabled=f"$not({ORDER}.status in ['RELEASED', 'PAUSED'])", color="green")
flow_button(s, "orderButtons", "pauseBtn", "PauseButton", "Pause", OP, f"{{ \"ACTION\": \"pause\", {base} }}",
            disabled=f"{ORDER}.status != 'RUNNING'", color="amber")
flow_button(s, "orderButtons", "completeBtn", "CompleteButton", "Complete", OP,
            f"{{ \"ACTION\": \"complete\", {base} }}",
            disabled=f"$not({ORDER}.status in ['RUNNING', 'PAUSED'])", color="primary")

# Manual scrap
s.add("ROOT", "scrapCard", "Container", **CARD)
s.add("scrapCard", "scrapTitle", "RichText", content=T("'<h3>Report scrap</h3>'", "scrapTitle"))
s.add("scrapCard", "scrapForm", "Form", "ScrapForm", query={"model": "ProductionRecord", "autoLoad": False,
                                                            "fields": []})
s.add("scrapForm", "scrapRow", "Container", **ROW)
s.add("scrapRow", "scrapQty", "IntegerInput", dataPath="scrapCount", label="Quantity", formElement="ScrapForm",
      width="160px", validation={"required": True, "minValue": "1"})
s.add("scrapRow", "scrapReason", "SelectInput", dataPath="reasonCodeId", label="Reason", formElement="ScrapForm",
      optionSource="model", optionModel="ReasonCode", optionLabelField="name", optionValueField="id", width="280px",
      optionFilter=T("{ \"category\": { \"_eq\": \"SCRAP\" }, \"active\": { \"_eq\": true } }", "scrapReasons"),
      validation={"required": True})
s.add("scrapRow", "scrapWc", "SelectInput", dataPath="workCenterId", label="Machine", formElement="ScrapForm",
      optionSource="model", optionModel="WorkCenter", optionLabelField="name", optionValueField="id", width="220px",
      optionFilter=T("{ \"areaId\": { \"_eq\": $metadata.urlParameters.line } }", "lineMachines"),
      validation={"required": True})
flow_button(s, "scrapRow", "scrapBtn", "ScrapButton", "Report scrap", OP,
            ("{ \"ACTION\": \"scrap\", " + base + ", \"currentScrap\": " + ORDER + ".scrapQuantity, "
             "\"quantity\": $components.ScrapForm.data.scrapCount, \"reasonCodeId\": $components.ScrapForm.data.reasonCodeId, "
             "\"workCenterId\": $components.ScrapForm.data.workCenterId }"),
            disabled=f"$not({ORDER}.id) or $not($components.ScrapForm.data.scrapCount > 0) or $not($components.ScrapForm.data.reasonCodeId)",
            color="red")

# Downtime
s.add("ROOT", "downCard", "Container", **CARD)
s.add("downCard", "downTitle", "RichText", content=T("'<h3>Downtime on this line</h3>'", "downTitle"))
s.add("downCard", "downTable", "Table", "DowntimeTable",
      query={"api": "Application", "model": "DowntimeEvent", "autoLoad": True, "dataPath": "edges",
             "fields": ["id", "startTime", "endTime", "durationSeconds", "faultCode", "comment", "workCenter.name",
                        "reasonCode.name"],
             "filterPredicate": T("{ \"workCenter\": { \"areaId\": { \"_eq\": $metadata.urlParameters.line } } }",
                                  "downFilter"),
             "dataSubscription": {"enabled": True, "topics": ["DowntimeEvent"]}},
      defaultSort=[{"field": "startTime", "direction": "desc"}], pageSize=8, selectable="single", striped=True)
col(s, "downTable", "dWc", "workCenter.name", "Machine")
col(s, "downTable", "dStart", "startTime", "Start", "datetime")
col(s, "downTable", "dEnd", "endTime", "End", "datetime")
col(s, "downTable", "dDur", "durationSeconds", "Seconds", "float")
col(s, "downTable", "dFault", "faultCode", "PLC fault", "integer")
col(s, "downTable", "dReason", "reasonCode.name", "Reason")
s.add("downCard", "reasonForm", "Form", "ReasonForm", query={"model": "DowntimeEvent", "autoLoad": False,
                                                              "fields": []})
s.add("reasonForm", "reasonRow", "Container", **ROW)
s.add("reasonRow", "reasonSel", "SelectInput", dataPath="reasonCodeId", label="Reason", formElement="ReasonForm",
      optionSource="model", optionModel="ReasonCode", optionLabelField="name", optionValueField="id", width="280px",
      optionFilter=T("{ \"category\": { \"_eq\": \"DOWNTIME\" }, \"active\": { \"_eq\": true } }", "downReasons"))
s.add("reasonRow", "reasonComment", "TextInput", dataPath="comment", label="Comment", formElement="ReasonForm",
      width="320px")
flow_button(s, "reasonRow", "reasonBtn", "ReasonButton", "Assign reason", OP,
            ("{ \"ACTION\": \"reason\", \"downtimeEventId\": $components.DowntimeTable.selectedRows[0].id, "
             "\"reasonCodeId\": $components.ReasonForm.data.reasonCodeId, \"comment\": $components.ReasonForm.data.comment }"),
            disabled="$count($components.DowntimeTable.selectedRows) != 1 or $not($components.ReasonForm.data.reasonCodeId)")
s.save("solution/screens")

# ------------------------------------------------------------------ OEE Dashboard (Lab 8)
s = Screen("OeeDashboard", "OEE", {
    "pageLoadAction": [{"type": "transformation", "remote": False, "transformation": (
        "( $r := $query({ \"api\": \"Application\", \"statement\": \"query ($d: Date!) { oeeShiftResult(where: { shiftDate: { _gte: $d } }, first: 2000) { edges { node { availability performance quality oee goodCount scrapCount } } } }\", "
        "\"variables\": { \"d\": $substring($now(), 0, 10) } }).oeeShiftResult.edges.node;\n"
        "  $components.Screen.fn.setContext({ \"today\": { "
        "\"oee\": $count($r) ? $average($r.oee) : 0, \"availability\": $count($r) ? $average($r.availability) : 0, "
        "\"performance\": $count($r) ? $average($r.performance) : 0, \"quality\": $count($r) ? $average($r.quality) : 0, "
        "\"good\": $sum($r.goodCount), \"scrap\": $sum($r.scrapCount) } }) )")}]})
heading(s, "ROOT", "title", "Line 1 OEE")
s.add("ROOT", "tiles", "Container", **dict(ROW, layout="grid", columns=4, gap="12px"))
for nid, key, label in [("tOee", "oee", "OEE today"), ("tA", "availability", "Availability"),
                        ("tP", "performance", "Performance"), ("tQ", "quality", "Quality")]:
    s.add("tiles", nid, "Container", **CARD)
    s.add(nid, nid + "L", "RichText", content=T(f"'<p>{label}</p>'", nid + "L"))
    s.add(nid, nid + "V", "RichText", content=T(
        f"'<h1>' & $numeral($components.Screen.context.today.{key} * 100).format('0.0') & '%</h1>'", nid + "V"))
s.add("ROOT", "filterForm", "Form", "OeeFilter", query={"model": "OeeShiftResult", "autoLoad": False, "fields": []})
s.add("filterForm", "fRow", "Container", **ROW)
s.add("fRow", "fDate", "DateInput", dataPath="shiftDate", label="From shift date", formElement="OeeFilter",
      predicate="_gte", width="200px")
s.add("fRow", "fWc", "SelectInput", dataPath="workCenterId", label="Machine", formElement="OeeFilter",
      predicate="_eq", optionSource="model", optionModel="WorkCenter", optionLabelField="name",
      optionValueField="id", width="220px")
s.add("fRow", "fSearch", "SearchButton", label="Search", tableElement="OeeTable")
s.add("ROOT", "table", "Table", "OeeTable",
      query={"api": "Application", "model": "OeeShiftResult", "autoLoad": True, "dataPath": "edges",
             "fields": ["id", "shiftDate", "goodCount", "scrapCount", "downtimeSeconds", "availability", "performance",
                        "quality", "oee", "workCenter.name", "shift.name"]},
      filterForm="OeeFilter", defaultSort=[{"field": "shiftDate", "direction": "desc"}], pageSize=25, striped=True)
col(s, "table", "oDate", "shiftDate", "Date", "date")
col(s, "table", "oShift", "shift.name", "Shift")
col(s, "table", "oWc", "workCenter.name", "Machine")
col(s, "table", "oGood", "goodCount", "Good", "integer")
col(s, "table", "oScrap", "scrapCount", "Scrap", "integer")
col(s, "table", "oDown", "downtimeSeconds", "Downtime (s)", "float")
for nid, path, label in [("oA", "availability", "Availability"), ("oP", "performance", "Performance"),
                         ("oQ", "quality", "Quality"), ("oO", "oee", "OEE")]:
    col(s, "table", nid, path, label, "percent")
s.save("solution/screens")


# ------------------------------------------------------------------ Andon Board (Lab 12, on MES Core)
AN = "mesDevCourseCoreAndonActions"
SELA = "$components.AndonTable.selectedRows[0]"
# Operator side: an embeddable widget with the andon call button. Drop it into the operator station with a
# ScreenWidget (screenParams: { "line": $metadata.urlParameters.line }), so the operator never leaves the station.
s = Screen("AndonCallButton", "Andon Call")
s.add("ROOT", "raiseCard", "Container", **dict(CARD, background="paper"))
s.add("raiseCard", "raiseTitle", "RichText", content=T("'<h3>Need help?</h3>'", "raiseTitle"))
s.add("raiseCard", "raiseForm", "Form", "RaiseForm", query={"model": "AndonCall", "autoLoad": False, "fields": []})
s.add("raiseForm", "raiseRow", "Container", **ROW)
s.add("raiseRow", "raiseWc", "SelectInput", dataPath="workCenterId", label="Machine", formElement="RaiseForm",
      optionSource="model", optionModel="WorkCenter", optionLabelField="name", optionValueField="id", width="220px",
      optionFilter=T("{ \"areaId\": { \"_eq\": $metadata.urlParameters.line } }", "andonMachines"),
      validation={"required": True})
s.add("raiseRow", "raiseType", "SelectInput", dataPath="andonTypeId", label="Help needed", formElement="RaiseForm",
      optionSource="model", optionModel="AndonType", optionLabelField="name", optionValueField="id", width="220px",
      optionFilter=T("{ \"active\": { \"_eq\": true } }", "andonTypes"), validation={"required": True})
s.add("raiseRow", "raiseComment", "TextInput", dataPath="comment", label="Comment (optional)",
      formElement="RaiseForm", width="280px")
flow_button(s, "raiseRow", "raiseBtn", "RaiseButton", "Call for help", AN,
            ("{ \"ACTION\": \"raise\", \"workCenterId\": $components.RaiseForm.data.workCenterId, "
             "\"andonTypeId\": $components.RaiseForm.data.andonTypeId, \"comment\": $components.RaiseForm.data.comment }"),
            disabled="$not($components.RaiseForm.data.workCenterId) or $not($components.RaiseForm.data.andonTypeId)",
            color="red")
s.design["raiseBtn"]["props"].update({"size": "xl", "width": "240px",
                                      "onSuccess": [{"type": "transformation",
                                                     "transformation": "$components.RaiseForm.fn.reset()",
                                                     "remote": False}]})
s.add("raiseCard", "lineCalls", "Table", "LineCalls",
      query={"api": "Application", "model": "AndonCall", "autoLoad": True, "dataPath": "edges",
             "fields": ["id", "status", "raisedAt", "workCenter.name", "andonType.name"],
             "filterPredicate": T(("{ \"status\": { \"_in\": [\"OPEN\", \"ACKNOWLEDGED\"] }, "
                                   "\"workCenter\": { \"areaId\": { \"_eq\": $metadata.urlParameters.line } } }"),
                                  "lineCalls"),
             "dataSubscription": {"enabled": True, "topics": ["AndonCall"]}},
      defaultSort=[{"field": "raisedAt", "direction": "asc"}], pageSize=5, striped=True)
col(s, "lineCalls", "lcWc", "workCenter.name", "Machine")
col(s, "lineCalls", "lcType", "andonType.name", "Help needed")
col(s, "lineCalls", "lcStatus", "status", "Status", "badge")
col(s, "lineCalls", "lcRaised", "raisedAt", "Raised", "datetime")
s.save("solution/core-extension/screens")

# Supervisor and responder side: the andon board shows every open call and is where calls are acknowledged and
# resolved. Calls are raised from the operator station, not here.
s = Screen("AndonBoard", "Andon")
heading(s, "ROOT", "title", "Andon")
s.add("ROOT", "openCard", "Container", **CARD)
s.add("openCard", "openTitle", "RichText", content=T("'<h3>Open calls</h3>'", "openTitle"))
s.add("openCard", "table", "Table", "AndonTable",
      query={"api": "Application", "model": "AndonCall", "autoLoad": True, "dataPath": "edges",
             "fields": ["id", "number", "status", "raisedAt", "comment", "responseSeconds", "workCenter.name",
                        "andonType.name", "andonType.lightColor", "andonType.responseTargetSeconds"],
             "filterPredicate": T("{ \"status\": { \"_in\": [\"OPEN\", \"ACKNOWLEDGED\"] } }", "openCalls"),
             "dataSubscription": {"enabled": True, "topics": ["AndonCall"]}},
      defaultSort=[{"field": "raisedAt", "direction": "asc"}], pageSize=20, selectable="single", striped=True)
col(s, "table", "aNum", "number", "Call", "integer")
col(s, "table", "aWc", "workCenter.name", "Machine")
col(s, "table", "aType", "andonType.name", "Help needed")
col(s, "table", "aColor", "andonType.lightColor", "Light", "badge")
col(s, "table", "aStatus", "status", "Status", "badge")
col(s, "table", "aRaised", "raisedAt", "Raised", "datetime")
col(s, "table", "aComment", "comment", "Comment")
s.add("openCard", "respForm", "Form", "ResolveForm", query={"model": "AndonCall", "autoLoad": False, "fields": []})
s.add("respForm", "respRow", "Container", **ROW)
s.add("respRow", "note", "TextInput", dataPath="resolutionNote", label="What was done", formElement="ResolveForm",
      width="360px")
flow_button(s, "respRow", "ackBtn", "AckButton", "Acknowledge", AN,
            "{ \"ACTION\": \"acknowledge\", \"andonCallId\": " + SELA + ".id }",
            disabled=f"{SELA}.status != 'OPEN'", color="amber")
flow_button(s, "respRow", "resolveBtn", "ResolveButton", "Resolve", AN,
            ("{ \"ACTION\": \"resolve\", \"andonCallId\": " + SELA + ".id, "
             "\"resolutionNote\": $components.ResolveForm.data.resolutionNote }"),
            disabled=f"$not({SELA}.id) or $not($components.ResolveForm.data.resolutionNote)", color="green")
s.save("solution/core-extension/screens")

# ------------------------------------------------------------------ Scrap Pareto (Lab 12 stretch)
PARETO = (
    "(\n"
    "  $f := $components.ParetoFilter.data;\n"
    "  $r := $query({ \"api\": \"Application\", \"statement\": \"query ($from: DateTime!, $to: DateTime!, $area: ID!) { "
    "productionRecord(where: { timestamp: { _gte: $from, _lt: $to }, scrapCount: { _gt: 0 }, workCenter: { areaId: { _eq: $area } } }, first: 10000) "
    "{ edges { node { scrapCount reasonCode { name } } } } }\", "
    "\"variables\": { \"from\": $f.from, \"to\": $f.to, \"area\": $f.areaId } }).productionRecord.edges.node;\n"
    "  $total := $sum($r.scrapCount);\n"
    "  $g := $r{ ($exists(reasonCode.name) ? reasonCode.name : 'Unassigned'): $sum(scrapCount) };\n"
    "  $bars := [$sort($each($g, function($v, $k) { { 'reason': $k, 'qty': $v } }), function($a, $b) { $a.qty < $b.qty })];\n"
    "  $withCum := [$map($bars, function($b, $i) { $merge([$b, { 'pct': $b.qty / $total, "
    "'cumPct': $sum($bars[[0..$i]].qty) / $total }]) })];\n"
    "  $components.Screen.fn.setContextValue('pareto', { 'total': $total, 'bars': $total > 0 ? $withCum : [] })\n"
    ")")
s = Screen("ScrapPareto", "Scrap Pareto")
heading(s, "ROOT", "title", "Scrap by reason")
s.add("ROOT", "filterForm", "Form", "ParetoFilter", query={"model": "ProductionRecord", "autoLoad": False, "fields": []})
s.add("filterForm", "fRow", "Container", **ROW)
s.add("fRow", "fFrom", "DateTimeInput", dataPath="from", label="From", formElement="ParetoFilter", width="220px",
      validation={"required": True})
s.add("fRow", "fTo", "DateTimeInput", dataPath="to", label="To", formElement="ParetoFilter", width="220px",
      validation={"required": True})
s.add("fRow", "fLine", "SelectInput", dataPath="areaId", label="Line", formElement="ParetoFilter",
      optionSource="model", optionModel="Area", optionLabelField="name", optionValueField="id", width="220px",
      validation={"required": True})
s.add("fRow", "run", "ActionButton", label="Show", variant="filled",
      disabled=T("$not($components.ParetoFilter.data.from and $components.ParetoFilter.data.to and $components.ParetoFilter.data.areaId)",
                 "paretoDisabled"),
      action=[{"type": "transformation", "remote": False, "transformation": PARETO}])
s.add("ROOT", "chartCard", "Container", **CARD)
s.add("chartCard", "chart", "RichText", content=T(
    ("$components.Screen.context.pareto.total > 0 ? "
     "'<p>' & $components.Screen.context.pareto.total & ' scrapped units</p>' & "
     "$join($components.Screen.context.pareto.bars.("
     "'<div style=\"display:flex;align-items:center;gap:8px;margin:4px 0\">' & "
     "'<span style=\"width:180px\">' & reason & '</span>' & "
     "'<span style=\"background:#d9480f;height:18px;width:' & $round(pct * 400) & 'px\"></span>' & "
     "'<span>' & qty & ' (' & $round(pct * 100) & '%, cumulative ' & $round(cumPct * 100) & '%)</span></div>')) "
     ": '<p>Pick a time range and line, then Show.</p>'"),
    "paretoChart"))
s.save("solution/core-extension/screens")
print("ok")
