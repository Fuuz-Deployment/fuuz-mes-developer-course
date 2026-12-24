# MES Developer Course Starter 1.4.0

Line 1's plant data on MES Core, everything a learner needs before Lab 1: the Plant 1 shifts, Line 1's machine states and state lists, area PACK, line LINE1, machines M1 to M4, three products, the Default process, scrap reasons and andon reasons, badge-in employees (operators 1001 and 1002, supervisor 2001), and the training roles (MES Course Developer, Operator and Supervisor) with their policy groups and policies. It also loads 7 days of sample history for Line 1 (machine states, good counts and scrap, ids TEST-) a few minutes after it installs, and adds the Course Data screen (/mesCourseData/courseData) to load, reset or remove that sample history, and to add the rows Labs 1 and 12c ask for once their models are deployed. It holds no course models, and no flows or screens the labs build. Requires MES Core.

Install `../dist/MES Developer Course Starter@1.4.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| Data flows | 3 | Course Data 02 - First Load, Course Data 03 - Lab Records, Course Data 01 - Sample History |
| Screens | 1 | Course Data |
| ScheduleGroup | 1 | Plant 1 shifts |
| Schedule | 3 | Day, Afternoon, Night |
| ScheduleEvent | 3 | Day, 06:00 America/Detroit (8 h), Afternoon, 14:00 America/Detroit (8 h), Night, 22:00 America/Detroit (8 h) |
| State | 13 | Stopped, no reason, Product jam, Filler bowl low, Low air pressure, Cap feeder empty, Emergency stop, Sensor fault, Motor overload, ... |
| StateList | 3 | Line 1 production, Line 1 changeover, Line 1 idle, maintenance and other |
| StateListState | 23 | LINE1-PRODUCTION-Running, LINE1-PRODUCTION-Idle, LINE1-PRODUCTION-Starved, LINE1-PRODUCTION-Blocked, LINE1-PRODUCTION-STOPPED, LINE1-PRODUCTION-JAM, LINE1-PRODUCTION-LOWBOWL, LINE1-PRODUCTION-LOWAIR, ... |
| Area | 1 | Packaging |
| Workcenter | 1 | Line 1 |
| Workunit | 4 | M1 Filler, M2 Capper, M3 Case Packer (ControlLogix, mapped), M4 Checkweigher (no standard, mapped) |
| ProductCategory | 1 | Purchased material |
| Product | 7 | Sparkling water 12-pack, Sparkling water 24-pack, Still water 12-pack, 28 mm cap, 500 ml preform, 12-pack carton, 24-pack carton |
| Process | 1 | Default |
| ProductStrategy | 3 | Sparkling water 12-pack on Line 1, Sparkling water 24-pack on Line 1, Still water 12-pack on Line 1 |
| ProductStrategyProcess | 3 | SPARK-12-LINE1-10, SPARK-24-LINE1-10, STILL-12-LINE1-10 |
| ApprovedWorkunit | 12 | SPARK-12-LINE1-10-M1, SPARK-12-LINE1-10-M2, SPARK-12-LINE1-10-M3, SPARK-12-LINE1-10-M4, SPARK-24-LINE1-10-M1, SPARK-24-LINE1-10-M2, SPARK-24-LINE1-10-M3, SPARK-24-LINE1-10-M4, ... |
| ProcessStep | 12 | FILL, CAP, PACK, WEIGH, FILL, CAP, PACK, WEIGH, ... |
| ProductStrategyProcessBom | 9 | SPARK-12-LINE1-10-PREFORM-500, SPARK-12-LINE1-10-CAP-28, SPARK-12-LINE1-10-CARTON-12, SPARK-24-LINE1-10-PREFORM-500, SPARK-24-LINE1-10-CAP-28, SPARK-24-LINE1-10-CARTON-24, STILL-12-LINE1-10-PREFORM-500, STILL-12-LINE1-10-CAP-28, ... |
| ScrapReason | 3 | UNDERFILL, BADCAP, DAMAGED |
| WorkunitScrapReason | 12 | M1-UNDERFILL, M1-BADCAP, M1-DAMAGED, M2-UNDERFILL, M2-BADCAP, M2-DAMAGED, M3-UNDERFILL, M3-BADCAP, ... |
| AndonReason | 4 | Maintenance, Quality, Material, Supervisor |
| AccessControlPolicy | 5 | MES Course: load the web app, MES Course: build the application, MES Course: run Line 1, MES Course: operator limits, MES Course: supervise Line 1 |
| AccessControlPolicyGroup | 3 | MES Course developers, MES Course operators, MES Course supervisors |
| AccessControlPolicyGroupAccessControlPolicy | 7 | mesCourseDevelopers.mesCourseDevelop, mesCourseOperators.mesCourseWebFrontend, mesCourseOperators.mesCourseShopFloor, mesCourseOperators.mesCourseShopFloorLimits, mesCourseSupervisors.mesCourseWebFrontend, mesCourseSupervisors.mesCourseShopFloor, mesCourseSupervisors.mesCourseSupervise |
| Role | 3 | MES Course Developer, MES Course Operator, MES Course Supervisor |
| RoleAccessControlPolicyGroup | 3 | mesCourseDeveloper.mesCourseDevelopers, mesCourseOperator.mesCourseOperators, mesCourseSupervisor.mesCourseSupervisors |
| Employee | 3 | course-operator-1, course-operator-2, course-supervisor-1 |
| ModuleGroup | 1 | MES Course Data |
| Module | 1 | MES Course Data |
| DataFlowSchedule | 2 | Course Data 02 - First Load every 5 minutes until done, Course Data 04 - End Machine States every minute |
| DataFlowScheduleFrequency | 2 | */5 * * * *, * * * * * |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
