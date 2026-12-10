# MES Developer Course Test Data 1.0.0

Test and demo data for an application with MES Core and the starter, solution and andon packages: badge-in employees (operators 1001 and 1002, supervisor 2001), test work orders in every status (two released to M2, two planned for the release screen, one on hold, one complete), and flow Test 01 - Rolling Test History, which runs every 10 minutes and keeps Line 1's last 7 days of machine states, good counts, scrap with reasons and andon calls, and 14 days of shift OEE, current. Its first run loads the whole history. Every test record's id starts with TEST-. Never install it in a learner's application: the labs build these things.

Install `../dist/MES Developer Course Test Data@1.0.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| Data flows | 1 | Test 01 - Rolling Test History |
| ModuleGroup | 1 | MES Developer Course |
| Module | 1 | MES Developer Course Test Data |
| DataFlowSchedule | 1 | Test 01 - Rolling Test History every 10 minutes |
| DataFlowScheduleFrequency | 1 | */10 * * * * |
| Employee | 3 | course-operator-1, course-operator-2, course-supervisor-1 |
| WorkOrder | 6 | TEST-WO-100, TEST-WO-101, TEST-WO-102, TEST-WO-103, TEST-WO-104, TEST-WO-105 |
| WorkOrderProcess | 3 | TEST-WO-100-10, TEST-WO-101-10, TEST-WO-102-10 |
| WorkOrderProcessDistribution | 3 | TEST-WO-100 M2, TEST-WO-101 M2, TEST-WO-102 M2 |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
