"""Generate the optional lot traceability extension (Lab 12c), on MES Core.

MES Core already holds the work order, its operations and dispatches, production history, machine state
history and quality reports with their checks. The extension adds only what Core doesn't track: material
lots from suppliers, which lots each finished lot consumed, and the finished lots themselves.

Writes:
  solution/traceability/data-models/*.json   MaterialLot, MaterialConsumption, ProductionLot
  starter/traceability-seed.json             one traced order: Core records first, then the lot records

    python tools/traceability.py .
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuuzmodel import f, idf, rel, many, container, write as write_json  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
MODULE = {"id": "mesDevCourseTrace", "group": {"id": "mesDevCourse"}}
OUT = os.path.join(ROOT, "solution", "traceability", "data-models")


def write(name, doc):
    write_json(os.path.join(OUT, f"{name}.json"), doc)


def model(name, collection, typ, desc, fields, label, indices=None):
    write(name, container(name, collection, typ, desc, fields, MODULE, label, indices))


def unique(field):
    return [{"name": f"unique_{field}", "unique": True, "fields": [field]}]


# ---------- The extension's own models, related to MES Core ----------
# Purchased materials are MES Core Products (category MATERIAL), so a lot points at a Product.
model("MaterialLot", "materialLots", "transactional", "A received lot of one purchased material from one supplier.",
      [idf(),
       f("lotNumber", "String!", "Supplier or receiving lot number.", "required"),
       *rel("productId", "Product", "The material in this lot: an MES Core product in category MATERIAL."),
       f("supplierName", "String!", "The supplier that shipped the lot.", "required"),
       f("receivedAt", "DateTime", "When the lot was received."),
       f("quantity", "Float", "Quantity received."),
       f("status", "String!", "AVAILABLE, HOLD or CONSUMED.", defaultValue="AVAILABLE",
         enum=["AVAILABLE", "HOLD", "CONSUMED"]),
       many("consumptions", "MaterialConsumption", "materialLotId", "Where this lot was consumed.")],
      label="lotNumber", indices=unique("lotNumber"))

model("ProductionLot", "productionLots", "transactional", "A lot of finished goods made by one MES Core work order.",
      [idf(),
       f("lotNumber", "String!", "Finished goods lot number.", "required"),
       *rel("workOrderId", "WorkOrder", "The MES Core work order that made the lot."),
       *rel("workunitId", "Workunit", "The MES Core workunit that closed the lot (the line's constraint).",
            required=False, behavior="setNull"),
       *rel("qualityReportId", "QualityReport", "The MES Core quality report for the lot.",
            required=False, behavior="setNull"),
       f("quantity", "Int!", "Units in the lot.", "required"),
       f("startedAt", "DateTime!", "When the lot started.", "required"),
       f("producedAt", "DateTime!", "When the lot was closed.", "required"),
       f("status", "String!", "RELEASED, HOLD or SHIPPED.", defaultValue="RELEASED",
         enum=["RELEASED", "HOLD", "SHIPPED"]),
       many("consumptions", "MaterialConsumption", "productionLotId", "Material lots this lot consumed.")],
      label="lotNumber", indices=unique("lotNumber"))

model("MaterialConsumption", "materialConsumptions", "transactional",
      "A quantity of one material lot consumed into one finished lot.",
      [idf(),
       *rel("productionLotId", "ProductionLot", "The finished lot the material went into."),
       *rel("materialLotId", "MaterialLot", "The lot that was consumed."),
       *rel("workunitId", "Workunit", "The MES Core workunit where it was loaded.", required=False, behavior="setNull"),
       f("quantity", "Float!", "Quantity consumed.", "required"),
       f("consumedAt", "DateTime!", "When the lot was loaded or scanned.", "required"),
       f("operatorName", "String", "Who loaded or scanned it.")],
      label="id")

# ---------- Seed data: one traced order, Core records first ----------
WO, OP, DIST = "WO-TRACE-1", "WO-TRACE-1-10", "WO-TRACE-1-10-M2"
seed = {
    "ProductCategory": [{"id": "MATERIAL", "name": "Purchased material", "usable": True}],
    "Product": [
        {"id": c, "code": c, "number": c, "version": "1", "name": n, "productCategoryId": "MATERIAL", "active": True}
        for c, n in [("CAP-28", "28 mm cap"), ("PREFORM-500", "500 ml preform"), ("CARTON-12", "12-pack carton")]],
    "QualityInterval": [{"id": "PER-LOT", "name": "Once per lot", "postProcess": True}],
    "QualitySpecificationCategory": [{"id": "IN-PROCESS", "name": "In-process", "active": True, "usable": True}],
    "QualitySpecification": [
        {"id": "CAP-TORQUE", "name": "Cap torque", "qualitySpecificationTypeId": "Quantity",
         "qualityIntervalId": "PER-LOT", "qualitySpecificationCategoryId": "IN-PROCESS",
         "lowerBound": 15, "expectedValue": 18, "upperBound": 22, "active": True, "usable": True,
         "description": "Removal torque, in-lb, five caps per sample."},
        {"id": "FILL-LEVEL", "name": "Fill level", "qualitySpecificationTypeId": "Attribute",
         "qualityIntervalId": "PER-LOT", "qualitySpecificationCategoryId": "IN-PROCESS",
         "passLabel": "In range", "failLabel": "Low", "active": True, "usable": True}],
    "WorkOrder": [{"id": WO, "number": WO, "productId": "SPARK-12", "quantity": 400, "workOrderStatusId": "Complete",
                   "actualStartAt": "2026-12-08T08:22:00Z", "actualFinishAt": "2026-12-08T14:00:00Z", "active": True}],
    "WorkOrderProcess": [{"id": OP, "workOrderId": WO, "sequence": 10, "processId": "Default", "active": True}],
    "WorkOrderProcessDistribution": [{"id": DIST, "name": f"{WO} M2", "workOrderProcessId": OP, "workunitId": "M2",
                                      "quantity": 400, "unitPerCycle": 1, "dispatchSequence": 1,
                                      "distributionStatusId": "Complete", "active": True}],
    "ProductionHistory": [
        {"id": "PH-TRACE-1", "workunitId": "M2", "productId": "SPARK-12", "workOrderProcessDistributionId": DIST,
         "quantity": 400, "scrap": False, "occurAt": "2026-12-08T14:00:00Z"},
        {"id": "PH-TRACE-2", "workunitId": "M2", "productId": "SPARK-12", "workOrderProcessDistributionId": DIST,
         "quantity": 12, "scrap": True, "scrapReasonId": "BADCAP", "occurAt": "2026-12-08T09:20:00Z"}],
    "WorkunitStateHistory": [
        {"id": "WSH-TRACE-1", "workunitId": "M2", "modeId": "Production", "scheduleId": "NIGHT", "stateId": "RUNNING",
         "occurAt": "2026-12-08T08:22:00Z"},
        {"id": "WSH-TRACE-2", "workunitId": "M2", "modeId": "Production", "scheduleId": "NIGHT", "stateId": "CAPFEED",
         "occurAt": "2026-12-08T09:12:00Z", "message": "Caps jamming in the chute"},
        {"id": "WSH-TRACE-3", "workunitId": "M2", "modeId": "Production", "scheduleId": "NIGHT", "stateId": "RUNNING",
         "occurAt": "2026-12-08T09:17:00Z"}],
    "QualityReport": [{"id": "QR-FG-1208-01", "code": "QR-FG-1208-01", "date": "2026-12-08T09:20:00Z",
                       "workOrderId": WO, "productId": "SPARK-12", "workcenterId": "LINE1",
                       "complete": True, "result": False}],
    "QualityCheck": [
        {"id": "QC-1", "reportId": "QR-FG-1208-01", "qualitySpecificationId": "CAP-TORQUE", "value": "18.2",
         "result": True, "complete": True, "note": "Caps from L-7712"},
        {"id": "QC-2", "reportId": "QR-FG-1208-01", "qualitySpecificationId": "CAP-TORQUE", "value": "11.4",
         "result": False, "complete": True, "note": "Caps from L-7781"},
        {"id": "QC-3", "reportId": "QR-FG-1208-01", "qualitySpecificationId": "FILL-LEVEL", "value": "In range",
         "result": True, "complete": True}],
    "MaterialLot": [
        {"id": "L-7712", "lotNumber": "L-7712", "productId": "CAP-28", "supplierName": "Northline Closures",
         "receivedAt": "2026-12-01T10:00:00Z", "quantity": 50000},
        {"id": "L-7781", "lotNumber": "L-7781", "productId": "CAP-28", "supplierName": "Northline Closures",
         "receivedAt": "2026-12-05T10:00:00Z", "quantity": 50000},
        {"id": "P-5510", "lotNumber": "P-5510", "productId": "PREFORM-500", "supplierName": "Lakeside Preforms",
         "receivedAt": "2026-12-03T10:00:00Z", "quantity": 80000},
        {"id": "K-2204", "lotNumber": "K-2204", "productId": "CARTON-12", "supplierName": "Ridge Packaging",
         "receivedAt": "2026-12-02T10:00:00Z", "quantity": 10000}],
    "ProductionLot": [{"id": "FG-1208-01", "lotNumber": "FG-1208-01", "workOrderId": WO, "workunitId": "M2",
                       "qualityReportId": "QR-FG-1208-01", "quantity": 400,
                       "startedAt": "2026-12-08T08:22:00Z", "producedAt": "2026-12-08T14:00:00Z"}],
    "MaterialConsumption": [
        {"id": "MC-1", "productionLotId": "FG-1208-01", "materialLotId": "P-5510", "workunitId": "M1",
         "quantity": 4800, "consumedAt": "2026-12-08T08:25:00Z", "operatorName": "J. Ortiz"},
        {"id": "MC-2", "productionLotId": "FG-1208-01", "materialLotId": "L-7712", "workunitId": "M2",
         "quantity": 1900, "consumedAt": "2026-12-08T08:30:00Z", "operatorName": "J. Ortiz"},
        {"id": "MC-3", "productionLotId": "FG-1208-01", "materialLotId": "L-7781", "workunitId": "M2",
         "quantity": 2900, "consumedAt": "2026-12-08T09:05:00Z", "operatorName": "A. Chen"},
        {"id": "MC-4", "productionLotId": "FG-1208-01", "materialLotId": "K-2204", "workunitId": "M3",
         "quantity": 400, "consumedAt": "2026-12-08T08:40:00Z", "operatorName": "A. Chen"}],
}
os.makedirs(os.path.join(ROOT, "starter"), exist_ok=True)
with open(os.path.join(ROOT, "starter", "traceability-seed.json"), "w") as fh:
    json.dump(seed, fh, indent=2)
    fh.write("\n")
print("ok traceability")
