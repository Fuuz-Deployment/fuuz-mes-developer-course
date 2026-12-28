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

# The course runs on MES Core: plant model, products, orders, production, state and downtime are Core's
# models. The course adds only what Core has no place for, in its own module.

# ---------- Edge link for each machine ----------
model("EdgeMachine", "edgeMachines", "setup",
      "How a MES Core workunit is reached at the edge: its golden standard path, whether its PLC follows the "
      "line standard, and the state the Edge flows keep between events. Kept in the course's own model so no "
      "Core model gains a field.",
      [idf()] + rel("workunitId", "Workunit", "MES Core workunit (machine) this edge link is for.") + [
          f("edgePath", "String!",
            "Golden standard path, e.g. demo/plant1/line1/m1. Standard signals carry it; the handler finds the "
            "workunit by it.", "required"),
          f("integrationProfile", "String!",
            "STANDARD when the PLC follows the line standard, MAPPED when an Edge mapping layer normalizes it.",
            defaultValue="STANDARD", enum=["STANDARD", "MAPPED"]),
          f("edgeState", "JSONObject",
            "Owned by the Standard Signal Handler: last counter values, last state and fault, used for deltas.",
            "exclude", True),
          f("mapperState", "JSONObject",
            "Owned by the brownfield mapper: last raw PLC values for MAPPED machines.", "exclude", True),
          f("unloadedGoodCount", "Int!",
            "Good units counted while no order was loaded on the workunit. Core records production only "
            "against a loaded order; OEE still counts these.", "exclude", True, defaultValue=0),
          f("unloadedRejectCount", "Int!", "Rejects counted while no order was loaded.", "exclude", True,
            defaultValue=0),
      ],
      label="edgePath",
      indices=[{"name": "unique_workunit", "unique": True, "fields": ["workunitId"]},
               {"name": "unique_edge_path", "unique": True, "fields": ["edgePath"]}])

# ---------- Tag map for lines wired on the Line Setup page ----------
model("EdgeTagMap", "edgeTagMaps", "setup",
      "One PLC tag wired to one machine signal on the Line Setup page: which gateway subscription carries it, "
      "which machine it belongs to, which golden standard signal it becomes and how raw values translate. "
      "Edge 05 forwards the raw tag; System 03 reads this map and publishes the standard signal, so a new "
      "line needs data, not a new flow.",
      [f("id", "ID!", "The gateway subscription id (DeviceSubscription) that carries the tag.", "include", False)]
      + rel("edgeMachineId", "EdgeMachine", "Machine (edge link) the tag belongs to.") + [
          f("signal", "String!", "Golden standard signal the tag becomes.", "required",
            enum=["STATE", "GOOD_COUNT", "REJECT_COUNT", "FAULT", "MODE"]),
          f("deviceId", "String!", "Gateway device (PLC or OPC UA server) the tag is read from.", "required"),
          f("address", "String!", "Tag address on the device: an OPC UA node id or a PLC tag name.", "required"),
          f("valueMap", "JSONObject",
            "Raw value to standard value, e.g. {\"1\": \"EXECUTE\", \"5\": \"HELD\"}. Empty passes the value "
            "through."),
          f("lastValue", "String", "Last raw value seen, for the Line Setup page's live view.", "exclude", True),
          f("lastSeenAt", "DateTime", "When the last raw value arrived.", "exclude", True),
          f("active", "Boolean!", "Whether the tag is mapped.", defaultValue=True),
      ],
      label="id")

# ---------- Per-shift OEE ----------
model("OeeShiftResult", "oeeShiftResults", "transactional",
      "OEE for one workunit and one shift (ISO 22400 definitions), from MES Core's state and production "
      "history. Written by the OEE rollup flow. Core's ProductionRun holds OEE per run, not per shift.",
      [idf()] + rel("workunitId", "Workunit", "MES Core workunit the result is for.")
      + rel("scheduleId", "Schedule", "Shift (platform schedule) the window comes from.")
      + [
          f("shiftDate", "Date!", "Local date the shift started.", "required"),
          f("windowStart", "DateTime!", "Start of the shift window.", "required"),
          f("windowEnd", "DateTime!", "End of the shift window.", "required"),
          f("plannedProductionSeconds", "Float!", "Shift length minus planned downtime.", "required"),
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
      indices=[{"name": "unique_wu_shift_date", "unique": True,
                "fields": ["workunitId", "scheduleId", "shiftDate"]}])


# ---------- Course add-on on MES Core (Lab 12): Andon call ----------
ANDON = {"id": "mesDevCourseAndon", "group": {"id": "mesDevCourse"}}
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
      + rel("andonReasonId", "AndonReason",
            "MES Core andon reason: the kind of help needed. Its customData holds priority, lightColor, "
            "and responseTargetSeconds.")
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
     "description": "The course's additions to MES Core for Line 1: edge links, the Edge flows and per-shift OEE.",
     "moduleGroupId": "mesDevCourse"},
    {"id": "mesDevCourseAndon", "name": "MES Developer Course Andon",
     "description": "Andon call and scrap Pareto add-on on MES Core.", "moduleGroupId": "mesDevCourse"},
    {"id": "mesDevCourseTrace", "name": "MES Developer Course Traceability",
     "description": "Material lots and lot traceability (optional Lab 12c).", "moduleGroupId": "mesDevCourse"},
])
setup("Sequence", [
    {"id": "andonCallNumber", "name": "Andon Call Number", "type": "Int", "increment": 1,
     "prefix": "", "suffix": "", "zeroPadding": 0},
])
# Core Ext 02 sends to this channel, and Fuuz emails its recipients. No recipient ships: everyone adds their own.
TEXT = {"type": "string"}
setup("NotificationChannel", [
    {"id": "andonCalls", "name": "Andon Calls", "description": "Sent when an operator raises an andon call.",
     "sendEmail": True,
     "inputSchema": {"type": "object", "properties": {"callId": TEXT, "machine": TEXT, "reason": TEXT, "link": TEXT},
                     "required": ["callId", "machine", "reason", "link"]},
     "emailTemplate": """\
"<p><b>" & machine & "</b> needs " & $lowercase(reason) & ".</p>" &
"<p><a href='" & link & "'>Open the call to acknowledge or resolve it</a></p>\""""},
])
print("ok")
