"""Generate Fuuz ModelDefinition package-data containers for the course reference app."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuuzmodel import f, idf, rel, seq, container, write  # noqa: E402

OUT = sys.argv[1]
MODULE = {"id": "mesDevCourse", "group": {"id": "mesDevCourse"}}
CODE_TRIGGER = "$isNilOrEmpty($.id) ? $~>|$|{\"id\": $uppercase($.code)}| : $"


def model(name, collection, typ, desc, fields, label="name", indices=None, triggers=None,
          change_capture=False, module=MODULE, folder="data-models"):
    write(os.path.join(OUT, folder, f"{name}.json"),
          container(name, collection, typ, desc, fields, module, label, indices, triggers, change_capture))
    return name


def code_name(entity):
    return [
        idf(),
        f("code", "String!", f"Unique {entity} code.", "required"),
        f("name", "String!", f"{entity.capitalize()} display name.", "required"),
        f("active", "Boolean!", "Whether the record is in use.", defaultValue=True),
    ]


UNIQUE_CODE = [{"name": "unique_code", "unique": True, "fields": ["code"]}]

# ---------- Setup: plant model (ISA-95) ----------
model("Site", "sites", "setup", "A manufacturing site (ISA-95 site).",
      code_name("site") + [f("timeZone", "TimeZone!", "IANA time zone used for shift boundaries.", "required")],
      indices=UNIQUE_CODE, triggers={"create": CODE_TRIGGER})

model("Area", "areas", "setup", "An area or production line within a site (ISA-95 area / line).",
      code_name("area") + rel("siteId", "Site", "The site this area belongs to."),
      indices=UNIQUE_CODE, triggers={"create": CODE_TRIGGER})

model("WorkCenter", "workCenters", "setup",
      "A machine or work cell on a line (ISA-95 work cell). Maps 1:1 to an Edge Gateway device path.",
      code_name("work center") + rel("areaId", "Area", "The line this work center belongs to.") + [
          f("sequence", "Int!", "Position on the line, 1 = first machine.", "required"),
          f("edgePath", "String!",
            "Golden standard path, e.g. demo/plant1/line1/m1. Edge flows use it to route signals.", "required"),
          f("integrationProfile", "String!",
            "STANDARD when the PLC follows the line standard, MAPPED when an Edge mapping layer normalizes it.",
            defaultValue="STANDARD",
            enum=["STANDARD", "MAPPED"]),
          f("idealCycleTimeSeconds", "Float",
            "Fallback ideal cycle time when the product has none for this work center."),
          f("isConstraint", "Boolean!", "True for the line's bottleneck; its counts are the line output.",
            defaultValue=False),
          f("deviceId", "ID",
            "Edge Gateway device that represents this machine; used to write order context (G7, G8)."),
          f("edgeState", "JSONObject",
            "Owned by the Standard Signal Handler: last counter values and last state, used for deltas.",
            "exclude", True),
          f("mapperState", "JSONObject",
            "Owned by the brownfield mapper: last raw PLC bits and words for MAPPED machines.",
            "exclude", True),
      ],
      indices=UNIQUE_CODE + [{"name": "unique_area_sequence", "unique": True, "fields": ["areaId", "sequence"]},
                             {"name": "unique_edge_path", "unique": True, "fields": ["edgePath"]}],
      triggers={"create": CODE_TRIGGER})

model("Shift", "shifts", "setup", "A shift pattern for a site, used for OEE and handover windows.",
      code_name("shift") + rel("siteId", "Site", "The site this shift applies to.") + [
          f("startTime", "String!", "Wall-clock start time in the site's time zone, HH:MM:SS, e.g. 06:00:00.", "required"),
          f("endTime", "String!", "Wall-clock end time, HH:MM:SS; earlier than startTime for an overnight shift.", "required"),
          f("plannedBreakMinutes", "Int!", "Planned break time excluded from planned production time.",
            defaultValue=30),
      ],
      indices=UNIQUE_CODE, triggers={"create": CODE_TRIGGER})

model("ReasonCode", "reasonCodes", "setup", "A downtime or scrap reason.",
      code_name("reason") + [
          f("category", "String!", "DOWNTIME or SCRAP.", "required",
            enum=["DOWNTIME", "SCRAP"]),
          f("planned", "Boolean!", "Planned downtime is excluded from availability loss.", defaultValue=False),
          f("faultCode", "Int", "PLC fault code that maps to this reason, when the machine reports one."),
      ],
      indices=UNIQUE_CODE + [{"name": "category_fault", "unique": False, "fields": ["category", "faultCode"]}],
      triggers={"create": CODE_TRIGGER})

# ---------- Master ----------
model("Product", "products", "master", "A finished good made on the line.",
      code_name("product") + [
          f("idealCycleTimeSeconds", "Float!", "Ideal seconds per unit at the constraint machine.", "required"),
          f("packQuantity", "Int!", "Units per carton.", defaultValue=12),
      ],
      indices=UNIQUE_CODE, triggers={"create": CODE_TRIGGER})

# ---------- Transactional ----------
WO_STATUS = ["PLANNED", "RELEASED", "RUNNING", "PAUSED", "COMPLETE", "CLOSED"]
model("WorkOrder", "workOrders", "transactional", "A production order for one product on one line.",
      [idf(), seq("number", "workOrderNumber", "Auto-generated work order number per site.", key="siteId")]
      + rel("siteId", "Site", "Site that owns the order.")
      + rel("areaId", "Area", "Line the order runs on.")
      + rel("productId", "Product", "Product being made.")
      + [
          f("externalId", "String", "Order number in the ERP, when the order came from Lab 9 integration."),
          f("plannedQuantity", "Int!", "Quantity to make.", "required"),
          f("goodQuantity", "Int!", "Good units reported so far.", "exclude", False, defaultValue=0),
          f("scrapQuantity", "Int!", "Scrapped units reported so far.", "exclude", False, defaultValue=0),
          f("status", "String!", "Lifecycle status.", defaultValue="PLANNED",
            enum=WO_STATUS),
          f("plannedStart", "DateTime", "Scheduled start."),
          f("actualStart", "DateTime", "When the order first started running."),
          f("actualEnd", "DateTime", "When the order completed."),
          f("erpSyncedAt", "DateTime", "Last time completion was posted back to the ERP."),
      ],
      label="number",
      indices=[{"name": "status_area", "unique": False, "fields": ["status", "areaId"]},
               {"name": "external_id", "unique": False, "fields": ["externalId"]}],
      triggers={
          "update": ("$.status = \"RUNNING\" and $isNilOrEmpty($before.actualStart) ? "
                     "$~>|$|{\"actualStart\": $now()}| : "
                     "$.status = \"COMPLETE\" and $isNilOrEmpty($before.actualEnd) ? "
                     "$~>|$|{\"actualEnd\": $now()}| : $")
      },
      change_capture=True)

model("ProductionRecord", "productionRecords", "transactional",
      "Good and scrap units produced at a work center for a work order, one record per count delta.",
      [idf()] + rel("workOrderId", "WorkOrder", "Order the units count against.", required=False, behavior="setNull")
      + rel("workCenterId", "WorkCenter", "Machine that reported the units.")
      + rel("reasonCodeId", "ReasonCode", "Scrap reason, when scrap is reported with one.", required=False,
            behavior="setNull")
      + [
          f("timestamp", "DateTime!", "Source timestamp of the count change.", "required"),
          f("goodCount", "Int!", "Good units in this delta.", defaultValue=0),
          f("scrapCount", "Int!", "Scrap units in this delta.", defaultValue=0),
          f("source", "String!", "EDGE, MQTT or MANUAL.", defaultValue="EDGE",
            enum=["EDGE", "MQTT", "MANUAL"]),
      ],
      label="timestamp",
      indices=[{"name": "wc_time", "unique": False, "fields": ["workCenterId", "timestamp"]},
               {"name": "wo", "unique": False, "fields": ["workOrderId"]}])

STATES = ["STOPPED", "IDLE", "EXECUTE", "HELD", "SUSPENDED", "ABORTED", "CHANGEOVER"]
model("MachineStateEvent", "machineStateEvents", "transactional",
      "A change of machine state (golden standard G3). Drives downtime and availability.",
      [idf()] + rel("workCenterId", "WorkCenter", "Machine whose state changed.") + [
          f("timestamp", "DateTime!", "Source timestamp of the change.", "required"),
          f("state", "String!", "New state.", "required", enum=STATES),
          f("previousState", "String", "State before the change."),
          f("faultCode", "Int", "Active fault code at the time of the change."),
          f("derived", "Boolean!", "True when the Edge mapping layer derived the state (brownfield).",
            defaultValue=False),
      ],
      label="state",
      indices=[{"name": "wc_time", "unique": False, "fields": ["workCenterId", "timestamp"]}])

model("DowntimeEvent", "downtimeEvents", "transactional",
      "A period a machine was not producing. Opened and closed by the downtime Document flow.",
      [idf()] + rel("workCenterId", "WorkCenter", "Machine that was down.")
      + rel("workOrderId", "WorkOrder", "Order running when the machine went down.", required=False,
            behavior="setNull")
      + rel("reasonCodeId", "ReasonCode", "Reason, set by the PLC fault map or the operator.", required=False,
            behavior="setNull")
      + [
          f("startTime", "DateTime!", "When the machine left EXECUTE.", "required"),
          f("endTime", "DateTime", "When the machine returned to EXECUTE; null while open."),
          f("durationSeconds", "Float", "Computed when the event closes.", "exclude", False),
          f("faultCode", "Int", "PLC fault code at the start of the event."),
          f("comment", "String", "Operator comment."),
      ],
      label="startTime",
      indices=[{"name": "wc_open", "unique": False, "fields": ["workCenterId", "endTime"]}],
      triggers={
          "update": ("$exists($.endTime) and $exists($after.startTime) ? "
                     "$~>|$|{\"durationSeconds\": ($toMillis($.endTime) - $toMillis($after.startTime)) / 1000}| : $")
      })

model("OeeShiftResult", "oeeShiftResults", "transactional",
      "OEE for one work center and one shift (ISO 22400 definitions). Written by the OEE rollup flow.",
      [idf()] + rel("workCenterId", "WorkCenter", "Machine the result is for.")
      + rel("shiftId", "Shift", "Shift pattern the window comes from.")
      + [
          f("shiftDate", "Date!", "Local date the shift started.", "required"),
          f("windowStart", "DateTime!", "Start of the shift window.", "required"),
          f("windowEnd", "DateTime!", "End of the shift window.", "required"),
          f("plannedProductionSeconds", "Float!", "Shift length minus planned breaks and planned downtime.",
            "required"),
          f("downtimeSeconds", "Float!", "Unplanned downtime in the window.", "required"),
          f("goodCount", "Int!", "Good units.", "required"),
          f("scrapCount", "Int!", "Scrap units.", "required"),
          f("idealCycleTimeSeconds", "Float!", "Ideal cycle time used for performance.", "required"),
          f("availability", "Float!", "Run time / planned production time.", "required"),
          f("performance", "Float!", "(Ideal cycle time x total count) / run time.", "required"),
          f("quality", "Float!", "Good count / total count.", "required"),
          f("oee", "Float!", "Availability x performance x quality.", "required"),
      ],
      label="shiftDate",
      indices=[{"name": "unique_wc_shift_date", "unique": True,
                "fields": ["workCenterId", "shiftId", "shiftDate"]}])


# ---------- Course add-on on MES Core (Lab 12): Andon call ----------
ANDON = {"id": "mesDevCourseAndon", "group": {"id": "mesDevCourse"}}
model("AndonType", "andonTypes", "setup",
      "A kind of andon call (maintenance, quality, material, supervisor) with its light color and who gets notified.",
      code_name("andon type") + [
          f("priority", "Int!", "1 = highest. The highest-priority open call sets the stack light.", "required"),
          f("lightColor", "String!", "Stack light color for this call type.", "required",
            enum=["RED", "AMBER", "BLUE", "WHITE"]),
          f("notifyEmails", "[String!]", "Responders emailed when a call of this type is raised."),
          f("responseTargetSeconds", "Int!", "Target time to acknowledge.", defaultValue=300),
      ],
      indices=UNIQUE_CODE, triggers={"create": CODE_TRIGGER},
      module=ANDON, folder="core-extension/data-models")

model("AndonLight", "andonLights", "setup",
      "Which device drives the stack light at a workunit. Kept in the add-on's own model so MES Core's models stay untouched.",
      [idf()]
      + rel("workunitId", "Workunit", "MES Core workunit (machine or station) with a stack light.")
      + [
          f("deviceId", "ID!", "Fuuz device whose setAndonLight function drives this workunit's stack light.", "required"),
      ],
      label="deviceId",
      indices=[{"name": "unique_workunit", "unique": True, "fields": ["workunitId"]}],
      module=ANDON, folder="core-extension/data-models")

ANDON_TRIGGER = (
    "(\n"
    "  $t := $now();\n"
    "  $.status = \"ACKNOWLEDGED\" and $before.status = \"OPEN\" ?\n"
    "    $~>|$|{\"acknowledgedAt\": $t, \"responseSeconds\": ($toMillis($t) - $toMillis($before.raisedAt)) / 1000}| :\n"
    "  $.status = \"RESOLVED\" and $before.status != \"RESOLVED\" ?\n"
    "    $~>|$|{\"resolvedAt\": $t, \"resolutionSeconds\": ($toMillis($t) - $toMillis($before.raisedAt)) / 1000}| :\n"
    "  $\n"
    ")")
model("AndonCall", "andonCalls", "transactional",
      "A call for help raised at a machine. Lights the stack light and notifies responders until resolved.",
      [idf(), seq("number", "andonCallNumber", "Auto-generated call number.")]
      + rel("workunitId", "Workunit", "MES Core workunit (machine or station) where help is needed.")
      + rel("andonTypeId", "AndonType", "Kind of help needed.")
      + [
          f("status", "String!", "OPEN, then ACKNOWLEDGED, then RESOLVED.", defaultValue="OPEN",
            enum=["OPEN", "ACKNOWLEDGED", "RESOLVED"]),
          f("raisedAt", "DateTime!", "When the operator raised the call.", "required"),
          f("raisedByUserId", "ID", "Operator who raised the call."),
          f("comment", "String", "What the operator needs."),
          f("acknowledgedAt", "DateTime", "Set by the model trigger.", "exclude", False),
          f("acknowledgedByUserId", "ID", "Responder who acknowledged.", "exclude", True),
          f("responseSeconds", "Float", "Raised to acknowledged. Set by the model trigger.", "exclude", False),
          f("resolvedAt", "DateTime", "Set by the model trigger.", "exclude", False),
          f("resolvedByUserId", "ID", "Responder who resolved.", "exclude", True),
          f("resolutionSeconds", "Float", "Raised to resolved. Set by the model trigger.", "exclude", False),
          f("resolutionNote", "String", "What was done."),
      ],
      label="number",
      indices=[{"name": "workunit_status", "unique": False, "fields": ["workunitId", "status"]}],
      triggers={"update": ANDON_TRIGGER},
      module=ANDON, folder="core-extension/data-models")


# ---------- Setup records the models and flows rely on ----------
# Same shape as the MES Core package export's data/ files: { api, modelName, payload }.
# Load them before the models: a model's module and a sequence field's sequence must already exist.
def setup(model_name, payload):
    write(os.path.join(OUT, "setup", f"{model_name}.json"),
          {"api": "application", "modelName": model_name,
           "payload": [dict(p, _customFields={"_externalId": None}) for p in payload]})


setup("ModuleGroup", [
    {"id": "mesDevCourse", "name": "MES Developer Course", "icon": "industry",
     "description": "Reference solution for the Fuuz MES Developer course."},
])
setup("Module", [
    {"id": "mesDevCourse", "name": "MES Developer Course",
     "description": "The line MES built from scratch: plant model, orders, counts, downtime and OEE.",
     "moduleGroupId": "mesDevCourse"},
    {"id": "mesDevCourseAndon", "name": "MES Developer Course Andon",
     "description": "Andon call and scrap Pareto add-on on MES Core.", "moduleGroupId": "mesDevCourse"},
    {"id": "mesDevCourseTrace", "name": "MES Developer Course Traceability",
     "description": "Material lots and lot traceability (optional Lab 12c).", "moduleGroupId": "mesDevCourse"},
])
setup("Sequence", [
    {"id": "workOrderNumber", "name": "Work Order Number", "type": "Int", "increment": 1,
     "prefix": "", "suffix": "", "zeroPadding": 0},
    {"id": "andonCallNumber", "name": "Andon Call Number", "type": "Int", "increment": 1,
     "prefix": "", "suffix": "", "zeroPadding": 0},
])
print("ok")
