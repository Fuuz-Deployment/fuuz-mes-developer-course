"""Generate starter/seed-data.json: the reference line's plant model and master data on MES Core.

Run:  python tools/seed.py .
Keys are model names in load order; install.py --seed upserts each row by id.
"""
import json, os, sys

OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "starter", "seed-data.json")
TZ = "America/Detroit"


# The shift lookup ($scheduleGroup(...).getCurrentSchedules, which MES Core and Badge Out use) reads DTSTART's clock
# time in the application's TimeZone setting. A Z or a TZID in the rule changes nothing (tested 2026-12-27, winter and
# summer), so a shift that starts at 06:00 is written T060000Z and stays at 06:00 across daylight saving time.
# Schedule.timeline in GraphQL is different: it reads the same rule as UTC. Nothing in the course uses it.
def shift(sid, name, order, local):
    return ({"id": sid, "code": sid, "name": name, "sortOrder": order, "scheduleGroupId": "PLANT1"},
            {"id": f"{sid}-1", "label": f"{name}, {local} {TZ} (8 h)", "scheduleId": sid,
             "rrule": f"DTSTART:20260101T{local.replace(':', '')}00Z\nRRULE:FREQ=DAILY", "duration": "PT8H"})


SHIFTS = [shift("DAY", "Day", 1, "06:00"), shift("AFTERNOON", "Afternoon", 2, "14:00"),
          shift("NIGHT", "Night", 3, "22:00")]

# Core state categories: Running, Idle, Starved, Blocked, Planned Downtime, Unplanned Downtime, Disabled.
# MES Core already ships the states Running, Idle, Starved, Blocked and ChangeOver: Line 1's lists reuse them, and
# the course adds only its stop reasons. (State ids are unique without regard to case, so a course "RUNNING" would
# clash with Core's "Running".)
CORE_STATES = {"Running", "Idle", "Starved", "Blocked", "ChangeOver"}
# plc: the plant fault code (golden standard Fault/Code) that selects this state on the production list. Line 1's
# PackML machines report these numbers as their stop reason (StopReasonId: 101 filler jam, 201 cap feed empty,
# 1 e-stop, 10 plant in CIP); mapped machines translate their own alarm numbers to them.
STATES = [
    ("STOPPED", "Stopped, no reason", "Unplanned Downtime", None, "#c62828"),
    ("JAM", "Product jam", "Unplanned Downtime", 101, "#c62828"),
    ("LOWBOWL", "Filler bowl low", "Unplanned Downtime", 104, "#c62828"),
    ("LOWAIR", "Low air pressure", "Unplanned Downtime", 210, "#c62828"),
    ("CAPFEED", "Cap feeder empty", "Unplanned Downtime", 201, "#c62828"),
    ("ESTOP", "Emergency stop", "Unplanned Downtime", 1, "#b71c1c"),
    ("SENSOR", "Sensor fault", "Unplanned Downtime", 204, "#c62828"),
    ("MOTOR", "Motor overload", "Unplanned Downtime", 110, "#c62828"),
    ("GUARD", "Guard door open", "Unplanned Downtime", 2, "#c62828"),
    ("PLCFAULT", "Controller major fault", "Unplanned Downtime", 420, "#b71c1c"),
    ("CIP", "Clean in place", "Planned Downtime", 10, "#1565c0"),
    ("NOMATERIAL", "No material", "Starved", None, "#f9a825"),
    ("MEETING", "Team meeting", "Planned Downtime", None, "#1565c0"),
]
PRODUCTION_LIST = ["Running", "Idle", "Starved", "Blocked"] + [s[0] for s in STATES]
LISTS = {
    "LINE1-PRODUCTION": ("Line 1 production", "Running", PRODUCTION_LIST, {"STOPPED"}),
    "LINE1-CHANGEOVER": ("Line 1 changeover", "ChangeOver", ["ChangeOver", "Running", "Idle"], set()),
    "LINE1-IDLE": ("Line 1 idle, maintenance and other", "Idle", ["Idle", "MEETING", "STOPPED"], set()),
}
PLC = {s[0]: s[3] for s in STATES}

MACHINES = [
    # id, name, constraint, ideal seconds, edge path, profile
    ("M1", "M1 Filler", False, 0.2, "STANDARD"),
    ("M2", "M2 Capper", True, 0.2, "STANDARD"),
    ("M3", "M3 Case Packer (ControlLogix, mapped)", False, 1.4, "MAPPED"),
    ("M4", "M4 Checkweigher (no standard, mapped)", False, 0.2, "MAPPED"),
]

# Finished products on Line 1: id, name, bottles per pack, bill of materials per pack (component, quantity, where used).
RECIPES = [
    (p, n, k, [("PREFORM-500", k, "M1 Filler"), ("CAP-28", k, "M2 Capper"), (carton, 1, "M3 Case Packer")])
    for p, n, k, carton in [("SPARK-12", "Sparkling water 12-pack", 12, "CARTON-12"),
                            ("SPARK-24", "Sparkling water 24-pack", 24, "CARTON-24"),
                            ("STILL-12", "Still water 12-pack", 12, "CARTON-12")]]
# What each machine does to one pack.
STEPS = [("M1", "FILL", "Blow, fill and carbonate {k} bottles"), ("M2", "CAP", "Cap and torque {k} bottles"),
         ("M3", "PACK", "Case pack {k} bottles into a carton"), ("M4", "WEIGH", "Weigh the case, reject light ones")]

seed = {
    "ScheduleGroup": [{"id": "PLANT1", "code": "PLANT1", "name": "Plant 1 shifts"}],
    "Schedule": [s for s, _ in SHIFTS],
    "ScheduleEvent": [e for _, e in SHIFTS],
    "State": [{"id": i, "name": n, "stateCategoryId": c, "color": col, "usable": True}
              for i, n, c, _, col in STATES],
    "StateList": [{"id": lid, "name": name, "defaultStateId": default} for lid, (name, default, _, _) in LISTS.items()],
    "StateListState": [
        {"id": f"{lid}-{sid}", "stateListId": lid, "stateId": sid, "order": n + 1,
         "plcCode": str(PLC[sid]) if lid == "LINE1-PRODUCTION" and PLC.get(sid) else None,
         "createAlarm": False, "requireNote": sid in note, "allowNote": True,
         "selectBlockingWorkunit": False, "selectStarvingWorkunit": False}
        for lid, (_, _, states, note) in LISTS.items() for n, sid in enumerate(states)],
    "Area": [{"id": "PACK", "code": "PACK", "name": "Packaging", "active": True, "process": False,
              "productionCell": False, "productionLine": False, "storage": False}],
    "Workcenter": [{"id": "LINE1", "code": "LINE1", "name": "Line 1", "areaId": "PACK", "active": True,
                    "productionLine": True, "productionCell": False, "productionUnit": False}],
    "Workunit": [{"id": i, "code": i, "name": n, "workcenterId": "LINE1", "scheduleGroupId": "PLANT1",
                  "active": True, "constraint": c, "productionType": True, "unitPerCycle": 1,
                  "idealDuration": f"PT{ideal}S", "cycleDuration": f"PT{ideal}S",
                  "hourlyLaborCost": 0, "hourlyOverheadCost": 0, "hourlySetupCost": 0,
                  "productionStateListId": "LINE1-PRODUCTION", "changeoverStateListId": "LINE1-CHANGEOVER",
                  "idleStateListId": "LINE1-IDLE", "maintenanceStateListId": "LINE1-IDLE",
                  "disabledStateListId": "LINE1-IDLE", "otherStateListId": "LINE1-IDLE"}
                 for i, n, c, ideal, _ in MACHINES],
    "EdgeMachine": [{"id": i, "workunitId": i, "edgePath": f"demo/plant1/line1/{i.lower()}", "integrationProfile": p}
                    for i, _, _, _, p in MACHINES],
    "ProductCategory": [{"id": "MATERIAL", "name": "Purchased material", "usable": True}],
    "Product": [
        {"id": "SPARK-12", "code": "SPARK-12", "number": "SPARK-12", "version": "1", "name": "Sparkling water 12-pack", "active": True},
        {"id": "SPARK-24", "code": "SPARK-24", "number": "SPARK-24", "version": "1", "name": "Sparkling water 24-pack", "active": True},
        {"id": "STILL-12", "code": "STILL-12", "number": "STILL-12", "version": "1", "name": "Still water 12-pack", "active": True},
    ] + [
        {"id": c, "code": c, "number": c, "version": "1", "name": n, "productCategoryId": "MATERIAL", "active": True}
        for c, n in [("CAP-28", "28 mm cap"), ("PREFORM-500", "500 ml preform"), ("CARTON-12", "12-pack carton"),
                     ("CARTON-24", "24-pack carton")]],
    # MES Core ships only the PURCHASE process; work order operations on Line 1 need a manufactured one.
    "Process": [{"id": "Default", "code": "Default", "manufactured": True, "usable": True,
                 "description": "Course default manufacturing process"}],
    # Each finished product's recipe on Line 1, the MES Core way: a product strategy holds the operation
    # (product strategy process), the machines approved to run it with their ideal cycle, the steps each machine
    # does and the bill of materials one unit consumes. The Work Order page shows them for the order's product.
    "ProductStrategy": [
        {"id": f"{p}-LINE1", "code": f"{p}-LINE1", "name": f"{n} on Line 1", "productId": p, "revision": "1",
         "active": True, "leading": True, "manufactured": True, "schedule": True, "validated": True, "stdBatch": 500,
         "inventoryUnitId": "ea",  # MES Core's order form refuses a product strategy that has no unit
         "description": f"Fill, cap, case pack and checkweigh {n.lower()} on Line 1."}
        for p, n, _, _ in RECIPES],
    "ProductStrategyProcess": [
        {"id": f"{p}-LINE1-10", "sequence": 10, "processId": "Default", "productStrategyId": f"{p}-LINE1",
         "active": True, "standardPackQuantity": 1, "description": "Package on Line 1"}
        for p, _, _, _ in RECIPES],
    "ApprovedWorkunit": [
        {"id": f"{p}-LINE1-10-{m}", "productStrategyProcessId": f"{p}-LINE1-10", "workunitId": m, "priority": n + 1,
         "active": True, "unitPerCycle": 1, "idealDuration": f"PT{ideal}S", "cycleDuration": f"PT{ideal}S"}
        for p, _, _, _ in RECIPES for n, (m, _, _, ideal, _) in enumerate(MACHINES)],
    "ProcessStep": [
        {"id": f"{p}-LINE1-10-{m}", "code": code, "sequence": (n + 1) * 10, "active": True, "perProduction": False,
         "perRun": False, "productStrategyProcessId": f"{p}-LINE1-10", "reference": m,
         "description": what.format(k=k)}
        for p, _, k, _ in RECIPES for n, (m, code, what) in enumerate(STEPS)],
    "ProductStrategyProcessBom": [
        {"id": f"{p}-LINE1-10-{c}", "assemblyProductStrategyProcessId": f"{p}-LINE1-10", "componentProductId": c,
         "standardUsage": u, "minimumUsage": u, "maximumUsage": u, "priority": n + 1, "consumptionTypeId": "standard",
         "active": True, "allowOverConsumption": False, "reference": r}
        for p, _, _, bom in RECIPES for n, (c, u, r) in enumerate(bom)],
    "ScrapReason": [
        {"id": c, "code": c, "message": m, "usable": True, "controlPanel": True, "engineered": False, "internal": True}
        for c, m in [("UNDERFILL", "Underfill"), ("BADCAP", "Cap not seated"), ("DAMAGED", "Damaged case")]],
    # The control panel offers a machine only the reasons on its own list: without these rows it can't record scrap.
    "WorkunitScrapReason": [
        {"id": f"{m}-{c}", "workunitId": m, "scrapReasonId": c}
        for m, *_ in MACHINES for c in ("UNDERFILL", "BADCAP", "DAMAGED")],
    "AndonReason": [
        {"id": c, "code": c, "name": n, "active": True,
         "customData": {"priority": p, "lightColor": col, "notifyEmails": [], "responseTargetSeconds": t}}
        for c, n, p, col, t in [("MAINT", "Maintenance", 1, "RED", 300), ("QUALITY", "Quality", 2, "AMBER", 600),
                                ("MATERIAL", "Material", 3, "AMBER", 600), ("SUPERVISOR", "Supervisor", 4, "WHITE", 900)]],
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as fh:
    json.dump(seed, fh, indent=2)
    fh.write("\n")
print("wrote", OUT)
