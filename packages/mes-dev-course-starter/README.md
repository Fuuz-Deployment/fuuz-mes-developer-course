# MES Developer Course Starter 1.0.0

Line 1's plant data on MES Core, everything a learner needs before Lab 1: the Plant 1 shifts, Line 1's machine states and state lists, area PACK, line LINE1, machines M1 to M4, three products, the Default process, scrap reasons and andon reasons, and the training roles (MES Course Developer, Operator and Supervisor) with their policy groups and policies. It holds no models, flows or screens: you build those in the labs. Requires MES Core.

Install `../dist/MES Developer Course Starter@1.0.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| ScheduleGroup | 1 | Plant 1 shifts |
| Schedule | 3 | Day, Afternoon, Night |
| ScheduleEvent | 3 | Day, 06:00 America/Detroit (8 h), Afternoon, 14:00 America/Detroit (8 h), Night, 22:00 America/Detroit (8 h) |
| State | 11 | Stopped, no reason, Product jam, Low air pressure, Cap feeder empty, Emergency stop, Sensor fault, Motor overload, Guard door open, ... |
| StateList | 3 | Line 1 production, Line 1 changeover, Line 1 idle, maintenance and other |
| StateListState | 21 | LINE1-PRODUCTION-Running, LINE1-PRODUCTION-Idle, LINE1-PRODUCTION-Starved, LINE1-PRODUCTION-Blocked, LINE1-PRODUCTION-STOPPED, LINE1-PRODUCTION-JAM, LINE1-PRODUCTION-LOWAIR, LINE1-PRODUCTION-CAPFEED, ... |
| Area | 1 | Packaging |
| Workcenter | 1 | Line 1 |
| Workunit | 4 | M1 Filler, M2 Capper, M3 Case Packer (ControlLogix, mapped), M4 Checkweigher (vendor MQTT, mapped) |
| Product | 3 | Sparkling water 12-pack, Sparkling water 24-pack, Still water 12-pack |
| Process | 1 | Default |
| ScrapReason | 3 | UNDERFILL, BADCAP, DAMAGED |
| AndonReason | 4 | Maintenance, Quality, Material, Supervisor |
| DefectType | 2 | Cosmetic, Functional |
| DefectSeverity | 2 | Minor, Major |
| Defect | 3 | Loose cap, Label misaligned, Dented container |
| WorkunitDefect | 12 | M1-LOOSECAP, M1-LABEL, M1-DENT, M2-LOOSECAP, M2-LABEL, M2-DENT, M3-LOOSECAP, M3-LABEL, ... |
| WorkunitScrapReason | 12 | M1-UNDERFILL, M1-BADCAP, M1-DAMAGED, M2-UNDERFILL, M2-BADCAP, M2-DAMAGED, M3-UNDERFILL, M3-BADCAP, ... |
| AccessControlPolicy | 5 | MES Course: load the web app, MES Course: build the application, MES Course: run Line 1, MES Course: operator limits, MES Course: supervise Line 1 |
| AccessControlPolicyGroup | 3 | MES Course developers, MES Course operators, MES Course supervisors |
| AccessControlPolicyGroupAccessControlPolicy | 7 | mesCourseDevelopers.mesCourseDevelop, mesCourseOperators.mesCourseWebFrontend, mesCourseOperators.mesCourseShopFloor, mesCourseOperators.mesCourseShopFloorLimits, mesCourseSupervisors.mesCourseWebFrontend, mesCourseSupervisors.mesCourseShopFloor, mesCourseSupervisors.mesCourseSupervise |
| Role | 3 | MES Course Developer, MES Course Operator, MES Course Supervisor |
| RoleAccessControlPolicyGroup | 3 | mesCourseDeveloper.mesCourseDevelopers, mesCourseOperator.mesCourseOperators, mesCourseSupervisor.mesCourseSupervisors |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
