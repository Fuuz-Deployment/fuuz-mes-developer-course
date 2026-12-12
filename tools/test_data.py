"""Generate solution/test-data/records.json: the fixed records of the MES Developer Course Test Data package.

Run:  python tools/test_data.py .
Keys are model names in load order. The package adds these records once; flow Test 01 - Rolling Test History
(tools/test_history.js) then keeps a rolling history of states, counts, scrap, andon calls and OEE on Line 1.
Every id starts with TEST- (employees with course-), so test records are easy to find and remove.
"""
import json, os, sys

OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "solution", "test-data", "records.json")

EMPLOYEES = [
    # id, first, last, badge, position
    ("course-operator-1", "Course", "Operator", "1001", "Operator"),
    ("course-operator-2", "Riley", "Chen", "1002", "Operator"),
    ("course-supervisor-1", "Morgan", "Patel", "2001", "Line supervisor"),
]

# id, product, quantity, status, dispatch on the constraint (M2): (dispatch status, produced) or None,
# scheduled start, actual start, actual finish
ORDERS = [
    ("TEST-WO-100", "STILL-12", 1000, "Complete", ("Complete", 1000), "2026-12-01T11:00:00Z",
     "2026-12-01T11:12:00Z", "2026-12-01T17:40:00Z"),
    ("TEST-WO-101", "SPARK-12", 2000, "Released", ("Released", 0), "2026-12-10T11:00:00Z", None, None),
    ("TEST-WO-102", "SPARK-24", 1200, "Released", ("Released", 0), "2026-12-10T19:00:00Z", None, None),
    ("TEST-WO-103", "STILL-12", 1500, "Planned", None, "2026-12-11T11:00:00Z", None, None),
    ("TEST-WO-104", "SPARK-12", 800, "Planned", None, "2026-12-11T19:00:00Z", None, None),
    ("TEST-WO-105", "SPARK-24", 600, "Hold", None, "2026-12-12T11:00:00Z", None, None),
]

records = {
    "Employee": [{"id": i, "firstName": f, "lastName": l, "fullName": f"{f} {l}", "badgeNumber": b,
                  "position": p, "active": True, "generic": False, "department": "Packaging"}
                 for i, f, l, b, p in EMPLOYEES],
    "WorkOrder": [{"id": i, "number": i, "productId": prod, "quantity": q, "workOrderStatusId": st,
                   "priority": 100, "active": True, "buildToStock": True, "description": "Test order",
                   "scheduledStartAt": start, "actualStartAt": a, "actualFinishAt": f}
                  for i, prod, q, st, _, start, a, f in ORDERS],
    "WorkOrderProcess": [{"id": f"{i}-10", "workOrderId": i, "sequence": 10, "processId": "Default", "active": True}
                         for i, _, _, _, d, *_ in ORDERS if d],
    "WorkOrderProcessDistribution": [
        {"id": f"{i}-10-M2", "name": f"{i} M2", "workOrderProcessId": f"{i}-10", "workunitId": "M2",
         "quantity": q, "producedQuantity": d[1], "unitPerCycle": 1, "dispatchSequence": n + 1,
         "distributionStatusId": d[0], "active": True}
        for n, (i, _, q, _, d, *_) in enumerate(o for o in ORDERS if o[4])],
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as fh:
    json.dump(records, fh, indent=2)
    fh.write("\n")
print("wrote", OUT)
