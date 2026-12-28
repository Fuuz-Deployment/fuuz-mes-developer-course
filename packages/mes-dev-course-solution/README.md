# MES Developer Course Solution 1.23.0

The course's reference build on MES Core: the MES Developer Course module group and modules, the mes.standardSignal topic, the EdgeMachine and OeeShiftResult models and the Lab 12c lot models, every course flow (Edge 01 to 03, System 01 and 02, Document 01, Integration 01 and 02, Screen 01 and 02), the work order, Line Board and OEE screens with their menu routes, the OEE rollup schedule, Line 1's EdgeMachine rows and the Lab 12c traced order. Requires MES Core and the starter package. Edge flows still need binding to your gateway's subscriptions.

Install `../dist/MES Developer Course Solution@1.23.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| Data models | 6 | EdgeMachine, EdgeTagMap, OeeShiftResult, MaterialConsumption, MaterialLot, ProductionLot |
| Data flows | 15 | Document 02 - Live Screen Updates, Document 01 - Order Download Handshake, Document 03 - Order Totals From Production History, Edge 02 - Brownfield Mapper (Machine 3), Edge 03 - Checkweigher Mapper (Machine 4), Edge 05 - Line Setup Tag Router, Edge 01 - Standard Signal Normalizer, Integration 02 - ERP Completion Post, ... |
| Screens | 8 | Line Board, Line Setup, Machine Control Panel, OEE, Production Home, Work Order, Work Orders, Work Units |
| ModuleGroup | 1 | MES Developer Course |
| Module | 2 | MES Developer Course, MES Developer Course Traceability |
| Topic | 5 | mes.standardSignal, mes.productionCount.dataChange, mes.andon.dataChange, mes.shift.dataChange, mes.lineSetupTag |
| DataFlowSchedule | 2 | System 01 - OEE Shift Rollup hourly, Integration 01 - ERP Pull every 5 minutes (turn on in Lab 9) |
| DataFlowScheduleFrequency | 2 | 5 * * * *, */5 * * * * |
| EdgeMachine | 4 | M1, M2, M3, M4 |
| ProductCategory | 1 | Purchased material |
| Product | 3 | 28 mm cap, 500 ml preform, 12-pack carton |
| QualityInterval | 1 | Once per lot |
| QualitySpecificationCategory | 1 | In-process |
| QualitySpecification | 2 | Cap torque, Fill level |
| WorkOrder | 1 | WO-TRACE-1 |
| WorkOrderProcess | 1 | WO-TRACE-1-10 |
| WorkOrderProcessDistribution | 1 | WO-TRACE-1 M2 |
| ProductionHistory | 2 | PH-TRACE-1, PH-TRACE-2 |
| WorkunitStateHistory | 3 | WSH-TRACE-1, WSH-TRACE-2, WSH-TRACE-3 |
| QualityReport | 1 | QR-FG-1208-01 |
| QualityCheck | 3 | QC-1, QC-2, QC-3 |
| MaterialLot | 4 | L-7712, L-7781, P-5510, K-2204 |
| ProductionLot | 1 | FG-1208-01 |
| MaterialConsumption | 4 | MC-1, MC-2, MC-3, MC-4 |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
