"""Generate starter/seed-data.json: the reference line's plant model and master data on MES Core.

Run:  python tools/seed.py .
Keys are model names in load order; install.py --seed upserts each row by id.
"""
import json, os, sys

OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "starter", "seed-data.json")
TZ = "America/Detroit"


# The schedule engine reads DTSTART as UTC and ignores TZID, so shift starts are written in UTC:
# the plant is in America/Detroit (UTC-5 in winter), so 06:00 local is 11:00Z. Move them an hour
# earlier for summer time, or keep the plant on standard time all year.
def shift(sid, name, order, local, utc):
    return ({"id": sid, "code": sid, "name": name, "sortOrder": order, "scheduleGroupId": "PLANT1"},
            {"id": f"{sid}-1", "label": f"{name}, {local} {TZ} (8 h)", "scheduleId": sid,
             "rrule": f"DTSTART:20260101T{utc}Z\nRRULE:FREQ=DAILY", "duration": "PT8H"})


SHIFTS = [shift("DAY", "Day", 1, "06:00", "110000"), shift("AFTERNOON", "Afternoon", 2, "14:00", "190000"),
          shift("NIGHT", "Night", 3, "22:00", "030000")]

# Core state categories: Running, Idle, Starved, Blocked, Planned Downtime, Unplanned Downtime, Disabled.
# MES Core already ships the states Running, Idle, Starved, Blocked and ChangeOver: Line 1's lists reuse them, and
# the course adds only its stop reasons. (State ids are unique without regard to case, so a course "RUNNING" would
# clash with Core's "Running".)
CORE_STATES = {"Running", "Idle", "Starved", "Blocked", "ChangeOver"}
# plc: the plant fault code (golden standard Fault/Code) that selects this state on the production list.
STATES = [
    ("STOPPED", "Stopped, no reason", "Unplanned Downtime", None, "#c62828"),
    ("JAM", "Product jam", "Unplanned Downtime", 1, "#c62828"),
    ("LOWAIR", "Low air pressure", "Unplanned Downtime", 2, "#c62828"),
    ("CAPFEED", "Cap feeder empty", "Unplanned Downtime", 3, "#c62828"),
    ("ESTOP", "Emergency stop", "Unplanned Downtime", 4, "#b71c1c"),
    ("SENSOR", "Sensor fault", "Unplanned Downtime", 5, "#c62828"),
    ("MOTOR", "Motor overload", "Unplanned Downtime", 7, "#c62828"),
    ("GUARD", "Guard door open", "Unplanned Downtime", 8, "#c62828"),
    ("PLCFAULT", "Controller major fault", "Unplanned Downtime", 9, "#b71c1c"),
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
    ("M1", "M1 Filler", False, 1.2, "STANDARD"),
    ("M2", "M2 Capper", True, 1.5, "STANDARD"),
    ("M3", "M3 Case Packer (ControlLogix, mapped)", False, 1.4, "MAPPED"),
    ("M4", "M4 Checkweigher (vendor MQTT, mapped)", False, 1.4, "MAPPED"),
]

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
    "Product": [
        {"id": "SPARK-12", "code": "SPARK-12", "number": "SPARK-12", "version": "1", "name": "Sparkling water 12-pack", "active": True},
        {"id": "SPARK-24", "code": "SPARK-24", "number": "SPARK-24", "version": "1", "name": "Sparkling water 24-pack", "active": True},
        {"id": "STILL-12", "code": "STILL-12", "number": "STILL-12", "version": "1", "name": "Still water 12-pack", "active": True},
    ],
    # MES Core ships only the PURCHASE process; work order operations on Line 1 need a manufactured one.
    "Process": [{"id": "Default", "code": "Default", "manufactured": True, "usable": True,
                 "description": "Course default manufacturing process"}],
    "ScrapReason": [
        {"id": c, "code": c, "message": m, "usable": True, "controlPanel": True, "engineered": False, "internal": True}
        for c, m in [("UNDERFILL", "Underfill"), ("BADCAP", "Cap not seated"), ("DAMAGED", "Damaged case")]],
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
