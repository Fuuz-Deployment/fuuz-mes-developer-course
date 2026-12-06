"""Generate Fuuz ModelDefinition package-data containers for the course reference app."""
import json, os, sys, uuid

OUT = sys.argv[1]
NS = uuid.UUID("6f1c2a4e-9b7d-4c1e-8a3f-2d5e7b9c0a11")
MODULE = {"id": "mesDevCourse", "group": {"id": "mesDevCourse"}}


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(parts)))


def mut(create="include", update=True):
    c = {"required": True} if create == "required" else {"include": create != "exclude"}
    return {"create": c, "update": {"include": update}}


def f(name, typ, desc, create="include", update=True, **extra):
    md = {"mutations": mut(create, update)}
    md.update(extra)
    return {"name": name, "type": typ, "description": desc, "metadata": {"mfgx": md}}


def idf():
    return f("id", "ID!", "Unique identifier.", "include", False)


def rel(fk, target, desc, required=True, behavior="prevent", update=True):
    bang = "!" if required else ""
    return [
        f(fk, "ID" + bang, f"Unique identifier of the {target}.", "required" if required else "include", update),
        {"name": fk[:-2], "type": target + bang, "description": desc,
         "metadata": {"mfgx": {"relation": {"fields": {"from": fk, "to": "id"},
                                            "deletionReferenceBehavior": behavior}}}},
    ]


def seq(name, seq_id, desc, key=None):
    s = {"id": seq_id}
    if key:
        s["keyField"] = key
    return {"name": name, "type": "Int!", "description": desc,
            "metadata": {"mfgx": {"sequence": s,
                                  "mutations": {"create": {"include": False}, "update": {"include": False}}}}}


CODE_TRIGGER = "$isNilOrEmpty($.id) ? $~>|$|{\"id\": $uppercase($.code)}| : $"


def model(name, collection, typ, desc, fields, label="name", indices=None, triggers=None,
          change_capture=False, module=MODULE, folder="data-models"):
    mfgx = {
        "module": module,
        "exposed": True, "mutable": True,
        "mutations": {"create": True, "update": True, "del": True},
        "labelField": label,
        "customFields": {"exposed": True},
        "dataChangePublishEnabled": True,
    }
    if indices:
        mfgx["indices"] = indices
    if triggers:
        mfgx["triggers"] = triggers
    if change_capture:
        mfgx["dataChangeCapture"] = {"enabled": True}
    hid, vid = uid("model", name), uid("model", name, "v1")
    doc = {
        "header": {"id": hid, "name": name, "description": desc, "dataModelKindId": "reference"},
        "version": {
            "id": vid, "number": 1, "dataModelId": hid, "dataModelTypeId": typ,
            "modelDefinition": {"name": name, "kind": "Reference", "description": desc,
                                "metadata": {"mfgx": mfgx, "mongo": {"collection": collection}},
                                "fields": fields},
        },
        "migration": "$",
        "migrations": [{"dataModelVersionId": vid, "dataModelVersion": {"number": 1}, "mappingExpression": "$"}],
    }
    d = os.path.join(OUT, folder)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{name}.json"), "w") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")
    return name


def code_name(entity):
    return [
        idf(),
        f("code", "String!", f"Unique {entity} code.", "required",
          schema={"type": "string", "minLength": 1, "maxLength": 50}),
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
            schema={"type": "string", "enum": ["STANDARD", "MAPPED"]}),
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
          f("startTime", "Time!", "Local start time, e.g. 06:00:00.", "required"),
          f("endTime", "Time!", "Local end time; may be earlier than startTime for overnight shifts.", "required"),
          f("plannedBreakMinutes", "Int!", "Planned break time excluded from planned production time.",
            defaultValue=30),
      ],
      indices=UNIQUE_CODE, triggers={"create": CODE_TRIGGER})

model("ReasonCode", "reasonCodes", "setup", "A downtime or scrap reason.",
      code_name("reason") + [
          f("category", "String!", "DOWNTIME or SCRAP.", "required",
            schema={"type": "string", "enum": ["DOWNTIME", "SCRAP"]}),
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
          f("plannedQuantity", "Int!", "Quantity to make.", "required", schema={"type": "integer", "minimum": 1}),
          f("goodQuantity", "Int!", "Good units reported so far.", "exclude", False, defaultValue=0),
          f("scrapQuantity", "Int!", "Scrapped units reported so far.", "exclude", False, defaultValue=0),
          f("status", "String!", "Lifecycle status.", defaultValue="PLANNED",
            schema={"type": "string", "enum": WO_STATUS}),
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
            schema={"type": "string", "enum": ["EDGE", "MQTT", "MANUAL"]}),
      ],
      label="timestamp",
      indices=[{"name": "wc_time", "unique": False, "fields": ["workCenterId", "timestamp"]},
               {"name": "wo", "unique": False, "fields": ["workOrderId"]}])

STATES = ["STOPPED", "IDLE", "EXECUTE", "HELD", "SUSPENDED", "ABORTED", "CHANGEOVER"]
model("MachineStateEvent", "machineStateEvents", "transactional",
      "A change of machine state (golden standard G3). Drives downtime and availability.",
      [idf()] + rel("workCenterId", "WorkCenter", "Machine whose state changed.") + [
          f("timestamp", "DateTime!", "Source timestamp of the change.", "required"),
          f("state", "String!", "New state.", "required", schema={"type": "string", "enum": STATES}),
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
            schema={"type": "string", "enum": ["RED", "AMBER", "BLUE", "WHITE"]}),
          f("notifyEmails", "[String!]", "Responders emailed when a call of this type is raised."),
          f("responseTargetSeconds", "Int!", "Target time to acknowledge.", defaultValue=300),
      ],
      indices=UNIQUE_CODE, triggers={"create": CODE_TRIGGER},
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
      + rel("workCenterId", "WorkCenter",
            "Machine where help is needed. With MES Core, point this at Core's work center model.")
      + rel("andonTypeId", "AndonType", "Kind of help needed.")
      + [
          f("status", "String!", "OPEN, then ACKNOWLEDGED, then RESOLVED.", defaultValue="OPEN",
            schema={"type": "string", "enum": ["OPEN", "ACKNOWLEDGED", "RESOLVED"]}),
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
      indices=[{"name": "wc_status", "unique": False, "fields": ["workCenterId", "status"]}],
      triggers={"update": ANDON_TRIGGER},
      module=ANDON, folder="core-extension/data-models")
print("ok")
