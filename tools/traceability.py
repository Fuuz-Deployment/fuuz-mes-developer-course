"""Generate the optional lot traceability extension (Lab 12c).

Writes:
  solution/traceability/data-models/*.json   Material, MaterialLot, MaterialConsumption,
                                             ProductionLot, QualityCheck, and WorkOrder v2
  starter/traceability-seed.json             one traced order with its lots, checks and downtime

Run after tools/models.py, because WorkOrder v2 is built from solution/data-models/WorkOrder.json:

    python tools/traceability.py .
"""
import copy
import json
import os
import sys
import uuid

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
NS = uuid.UUID("6f1c2a4e-9b7d-4c1e-8a3f-2d5e7b9c0a11")  # same namespace as tools/models.py
MODULE = {"id": "mesDevCourseTrace", "group": {"id": "mesDevCourse"}}
OUT = os.path.join(ROOT, "solution", "traceability", "data-models")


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


def rel(fk, target, desc, required=True, behavior="prevent"):
    bang = "!" if required else ""
    return [
        f(fk, "ID" + bang, f"Unique identifier of the {target}.", "required" if required else "include"),
        {"name": fk[:-2], "type": target + bang, "description": desc,
         "metadata": {"mfgx": {"relation": {"fields": {"from": fk, "to": "id"},
                                            "deletionReferenceBehavior": behavior}}}},
    ]


def many(name, target, fk, desc):
    """One-to-many relation: the related records whose `fk` points at this record's id."""
    return {"name": name, "type": f"[{target}!]", "description": desc,
            "metadata": {"mfgx": {"relation": {"fields": {"from": "id", "to": fk}}}}}


def write(name, doc):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"{name}.json"), "w") as fh:
        json.dump(doc, fh, indent=2)
        fh.write("\n")


def model(name, collection, typ, desc, fields, label, indices=None):
    mfgx = {
        "module": MODULE,
        "exposed": True, "mutable": True,
        "mutations": {"create": True, "update": True, "del": True},
        "labelField": label,
        "customFields": {"exposed": True},
        "dataChangePublishEnabled": True,
    }
    if indices:
        mfgx["indices"] = indices
    hid, vid = uid("model", name), uid("model", name, "v1")
    write(name, {
        "header": {"id": hid, "name": name, "description": desc, "dataModelKindId": "reference"},
        "version": {
            "id": vid, "number": 1, "dataModelId": hid, "dataModelTypeId": typ,
            "modelDefinition": {"name": name, "kind": "Reference", "description": desc,
                                "metadata": {"mfgx": mfgx, "mongo": {"collection": collection}},
                                "fields": fields},
        },
        "migration": "$",
        "migrations": [{"dataModelVersionId": vid, "dataModelVersion": {"number": 1}, "mappingExpression": "$"}],
    })


def unique(field):
    return [{"name": f"unique_{field}", "unique": True, "fields": [field]}]


# ---------- New models ----------
model("Material", "materials", "master", "A purchased material or component, such as a cap, preform or carton.",
      [idf(),
       f("code", "String!", "Unique material code.", "required", schema={"type": "string", "minLength": 1, "maxLength": 50}),
       f("name", "String!", "Material display name.", "required"),
       f("unit", "String!", "Unit of measure for quantities, such as EA or KG.", defaultValue="EA")],
      label="name", indices=unique("code"))

model("MaterialLot", "materialLots", "transactional", "A received lot of one material from one supplier.",
      [idf(),
       f("lotNumber", "String!", "Supplier or receiving lot number.", "required"),
       *rel("materialId", "Material", "The material in this lot."),
       f("supplierName", "String!", "The supplier that shipped the lot.", "required"),
       f("receivedAt", "DateTime", "When the lot was received."),
       f("quantity", "Float", "Quantity received, in the material's unit."),
       f("status", "String!", "AVAILABLE, HOLD or CONSUMED.", defaultValue="AVAILABLE",
         schema={"type": "string", "enum": ["AVAILABLE", "HOLD", "CONSUMED"]}),
       many("consumptions", "MaterialConsumption", "materialLotId", "Where this lot was consumed.")],
      label="lotNumber", indices=unique("lotNumber"))

model("MaterialConsumption", "materialConsumptions", "transactional",
      "A quantity of one material lot consumed by one work order.",
      [idf(),
       *rel("workOrderId", "WorkOrder", "The order that consumed the material."),
       *rel("materialLotId", "MaterialLot", "The lot that was consumed."),
       *rel("workCenterId", "WorkCenter", "The machine where it was loaded.", required=False, behavior="setNull"),
       f("quantity", "Float!", "Quantity consumed, in the material's unit.", "required"),
       f("consumedAt", "DateTime!", "When the lot was loaded or scanned.", "required")],
      label="id")

model("ProductionLot", "productionLots", "transactional", "A lot of finished goods made by one work order.",
      [idf(),
       f("lotNumber", "String!", "Finished goods lot number.", "required"),
       *rel("workOrderId", "WorkOrder", "The order that made the lot."),
       f("quantity", "Int!", "Units in the lot.", "required"),
       f("producedAt", "DateTime!", "When the lot was closed.", "required"),
       f("status", "String!", "RELEASED, HOLD or SHIPPED.", defaultValue="RELEASED",
         schema={"type": "string", "enum": ["RELEASED", "HOLD", "SHIPPED"]})],
      label="lotNumber", indices=unique("lotNumber"))

model("QualityCheck", "qualityChecks", "transactional", "One quality check recorded against a work order.",
      [idf(),
       *rel("workOrderId", "WorkOrder", "The order that was checked."),
       *rel("materialLotId", "MaterialLot", "The material lot the check points to, if any.",
            required=False, behavior="setNull"),
       *rel("workCenterId", "WorkCenter", "Where the check was taken.", required=False, behavior="setNull"),
       f("characteristic", "String!", "What was checked, such as Cap torque.", "required"),
       f("result", "String!", "PASS or FAIL.", "required", schema={"type": "string", "enum": ["PASS", "FAIL"]}),
       f("value", "Float", "Measured value, if the check is variable data."),
       f("checkedAt", "DateTime!", "When the check was taken.", "required")],
      label="characteristic")

# ---------- WorkOrder v2: add the one-to-many relations the trace follows ----------
with open(os.path.join(ROOT, "solution", "data-models", "WorkOrder.json")) as fh:
    wo = json.load(fh)
v1 = wo["version"]["id"]
v2 = uid("model", "WorkOrder", "v2")
md = copy.deepcopy(wo["version"]["modelDefinition"])
md["fields"] += [
    many("productionLots", "ProductionLot", "workOrderId", "Finished goods lots made by this order."),
    many("materialConsumptions", "MaterialConsumption", "workOrderId", "Material lots consumed by this order."),
    many("qualityChecks", "QualityCheck", "workOrderId", "Quality checks recorded against this order."),
    many("downtimeEvents", "DowntimeEvent", "workOrderId", "Downtime recorded while this order ran."),
]
wo["version"] = {**wo["version"], "id": v2, "number": 2, "modelDefinition": md}
wo["migration"] = "$"
wo["migrations"] = [
    {"dataModelVersionId": v1, "dataModelVersion": {"number": 1}, "mappingExpression": "$"},
    {"dataModelVersionId": v2, "dataModelVersion": {"number": 2}, "mappingExpression": "$"},
]
write("WorkOrder", wo)

# ---------- Seed data: one traced order ----------
seed = {
    "Material": [
        {"id": "CAP-28", "code": "CAP-28", "name": "28 mm cap", "unit": "EA"},
        {"id": "PREFORM-500", "code": "PREFORM-500", "name": "500 ml preform", "unit": "EA"},
        {"id": "CARTON-12", "code": "CARTON-12", "name": "12-pack carton", "unit": "EA"},
    ],
    "MaterialLot": [
        {"id": "L-7712", "lotNumber": "L-7712", "materialId": "CAP-28", "supplierName": "Northline Closures",
         "receivedAt": "2026-12-01T10:00:00Z", "quantity": 50000},
        {"id": "L-7781", "lotNumber": "L-7781", "materialId": "CAP-28", "supplierName": "Northline Closures",
         "receivedAt": "2026-12-05T10:00:00Z", "quantity": 50000},
        {"id": "P-5510", "lotNumber": "P-5510", "materialId": "PREFORM-500", "supplierName": "Lakeside Preforms",
         "receivedAt": "2026-12-03T10:00:00Z", "quantity": 80000},
        {"id": "K-2204", "lotNumber": "K-2204", "materialId": "CARTON-12", "supplierName": "Ridge Packaging",
         "receivedAt": "2026-12-02T10:00:00Z", "quantity": 10000},
    ],
    "WorkOrder": [
        {"id": "WO-TRACE-1", "siteId": "PLANT1", "areaId": "LINE1", "productId": "SPARK-12",
         "plannedQuantity": 400, "status": "COMPLETE",
         "actualStart": "2026-12-08T08:22:00Z", "actualEnd": "2026-12-08T14:00:00Z"},
    ],
    "MaterialConsumption": [
        {"id": "MC-1", "workOrderId": "WO-TRACE-1", "materialLotId": "P-5510", "workCenterId": "M1",
         "quantity": 4800, "consumedAt": "2026-12-08T08:25:00Z"},
        {"id": "MC-2", "workOrderId": "WO-TRACE-1", "materialLotId": "L-7712", "workCenterId": "M2",
         "quantity": 1900, "consumedAt": "2026-12-08T08:30:00Z"},
        {"id": "MC-3", "workOrderId": "WO-TRACE-1", "materialLotId": "L-7781", "workCenterId": "M2",
         "quantity": 2900, "consumedAt": "2026-12-08T09:05:00Z"},
        {"id": "MC-4", "workOrderId": "WO-TRACE-1", "materialLotId": "K-2204", "workCenterId": "M3",
         "quantity": 400, "consumedAt": "2026-12-08T08:40:00Z"},
    ],
    "QualityCheck": [
        {"id": "QC-1", "workOrderId": "WO-TRACE-1", "workCenterId": "M2", "materialLotId": "L-7712",
         "characteristic": "Cap torque", "result": "PASS", "value": 18.2, "checkedAt": "2026-12-08T08:45:00Z"},
        {"id": "QC-2", "workOrderId": "WO-TRACE-1", "workCenterId": "M2", "materialLotId": "L-7781",
         "characteristic": "Cap torque", "result": "FAIL", "value": 11.4, "checkedAt": "2026-12-08T09:20:00Z"},
    ],
    "DowntimeEvent": [
        {"id": "DT-TRACE-1", "workCenterId": "M2", "workOrderId": "WO-TRACE-1", "reasonCodeId": "CAPFEED",
         "startTime": "2026-12-08T09:12:00Z", "comment": "Caps jamming in the chute"},
    ],
    "DowntimeEventClose": [
        {"where": {"id": "DT-TRACE-1"}, "update": {"endTime": "2026-12-08T09:17:00Z"}},
    ],
    "ProductionLot": [
        {"id": "FG-1208-01", "lotNumber": "FG-1208-01", "workOrderId": "WO-TRACE-1", "quantity": 400,
         "producedAt": "2026-12-08T14:00:00Z"},
    ],
}
os.makedirs(os.path.join(ROOT, "starter"), exist_ok=True)
with open(os.path.join(ROOT, "starter", "traceability-seed.json"), "w") as fh:
    json.dump(seed, fh, indent=2)
    fh.write("\n")
print("ok traceability")
