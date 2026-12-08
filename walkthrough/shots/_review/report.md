# MES Developer Sandbox: link check and screenshots (2026-12-07)

Captured on CraigHomePC in a separate Chrome window (profile `D:\dev\mes-walkthrough-shots\profile`), signed in as Scott, tenant MESDeveloperSandbox, platform 2026.12.0.1034, access type Administrator, **no role active**. All PNGs are 1440x900. Nothing was created, edited, saved, deployed or deleted. Clicking "Check my work" on Lab 3 step 3 ran the lab's own check, and the workunit search ran a read. The only other queries were read-only GraphQL queries.

## 1. Page links

| key | path | final URL (path) | heading | result | corrected path |
|---|---|---|---|---|---|
| home | / | / | Home (MESDeveloperSandbox) | OK | |
| landing | /mesDevWalkthrough/mesWalkLanding | same | MES Developer Course | OK | |
| viewer | /mesDevWalkthrough/mesWalkCourseViewer | same | MES Developer Course Lab | OK | |
| slides | /mesDevWalkthrough/mesWalkSlides | same | MES Developer Course Slides | OK | |
| installedPackages | /system/configuration/installedPackages | ...?InstalledPackageTable.view=Default | Fuuz Packages | OK | |
| packages | /system/configuration/packageBuilder | same | "We can't find what you're looking for..." | NOT FOUND | /system/configuration/packageDefinitions (Package Definitions; no "Package Builder" item exists in the menu) |
| roles | /system/configuration/roles | ...?RoleTable.view=Default | Roles | OK | |
| deviceGateways | /system/internetOfThings/deviceGateways | ...?DeviceGatewayTable.view=Default | Device Gateways | OK | (menu: Edge Gateway > Gateways) |
| devices | /system/internetOfThings/devices | ...?DeviceTable.view=Default | Devices | OK | (menu: Edge Gateway > Connections) |
| dataModels | /system/dataModeling/dataModels | ...?DataModelTable.view=Default | Data Models | OK | |
| dataFlows | /system/orchestration/dataFlows | ...?DataFlowTable.view=Default | Data Flows | OK | |
| connections | /system/integration/connections | ...?ConnectionTable.view=Default | Connections | OK | |
| screens | /system/development/screens | same | not found | NOT FOUND | /system/configuration/screens (menu: Screens & Documents > Screens) |
| apiExplorer | /system/development/apiExplorer | same | not found | NOT FOUND | /system/businessIntelligence/graphiQL (menu: Schema & GraphQL > GraphQL API Explorer; page title "API Explorer") |
| coreControlPanel | /mesCore/controlPanel | same | not found | NOT FOUND | /shopFloorExecution/controlPanels/controlPanelOnReleasedStart/M2 (needs a workunit id; list of all panels: /productionManagement/manufacturing/productionHomepage) |
| coreWorkOrders | /mesCore/workOrderManagementV2 | same | not found | NOT FOUND | **no route exists.** Screen `workOrderManagementV2` is in module workOrderManagement, but no route points to it, so it can only be opened in the screen designer: /system/configuration/screens/workOrderManagementV2 |
| coreWorkunitManagement | /mesCore/workunitManagement | same | not found | NOT FOUND | /resourceManagement/workunits/workunitManagement |

Notes:
- Core routes are `/<moduleGroup>/<module>/<screen>`. There is no `/mesCore/...` prefix anywhere.
- The left menu shows only App Admin and Development items, because no role is active. Core and course screens don't appear in it. The tenant has two roles: fullAccess and mesWalkLearner.
- The course's own screens (`workOrderList`, `workOrderDetail`, `lineBoard`, `oeeDashboard`, `andonBoard`, `andonCallButton`, `scrapPareto`) have **no routes**, so learners can't open them outside the designer. `/mesDevCourse/workOrderList` and `/mesDevCourseAndon/andonBoard` both return not found.
- No console errors on any of the 17 pages. One screenshot per path is in `links\<key>.png`.

## 2. Walkthrough screens

- **Landing** (`walkthrough\landing.png`): the lab list loaded, with Setup, then Day 1 Labs 1 to 3, each showing Start and a "Ready" prerequisites badge. The page shows its content in an iframe. Lab cards appeared after about 60 s (my 60 s wait ran out just as they finished loading), so the first load is slow. No console errors.
- **Lab 3 viewer** (`walkthrough\viewer.png`): Start opens the viewer in place (the URL stays mesWalkLanding). It shows "LAB 3 Work orders on Core, 0 / 7", steps 0 to 6, and step 0 "What you will build". No errors.
- **Check my work, step 3 "Build the release flow"** (`walkthrough\check.png`): result **Passed**, "Flow Screen 01 - Release Work Orders: Screen 01 - Release Work Orders is deployed and active."
  - The text doesn't match the step's "You should see", which expects "...is deployed and refuses an order that is not Planned." Either the check or the expected text needs updating.
  - The step also says the screen sends `{ workOrderId }` and the flow uses Query, If/Else, Mutate and Response for a single order. The deployed flow (1.0.2) is different: Request `{ ids: [...] }` → Set Context → Anything Selected? → Confirm Release → Get Planned Orders And The Constraint → Build Operation And Dispatch → Release → Released → Refresh Table. The step text describes a different design than the reference flow.
  - The step still shows the placeholder "Screenshot coming: shots/03-work-orders/03-release-flow.png".
- **Slides** (`walkthrough\slides.png`): the first slide image ("Your MES on MES Core", Session 1) loaded in about 6 s. Present, Hide notes and Full screen are shown, plus a list of Sessions 1 to 6. No console errors, and no HTTP status of 400 or higher.

## 3. Lab screenshots (20)

| shot | shows described state? | notes |
|---|---|---|
| 00-get-ready\02-install-core.png | Yes | Installed Packages: "Accelerator Package" 1.0.12, standalone, current installation 1.0.12 |
| 00-get-ready\03-gateway.png | Mostly | Device Gateways: sandbox-gw, app version 2026.12.0.1032 (green), 3 devices. The Status Ok / online column is off-screen to the right at 1440 px. |
| 00-get-ready\04-simulators.png | Yes | Devices: labMqttBroker (MQTT Client), line1Opcua (OPCUA Client), simsLogixL83e (Ethernet/IP PLC), all active |
| 01-core-plant-model\02-tour-core.png | Partly | Core Workunit Management is a flat table, not a tree, so there's no "LINE1 expanded". After Search it shows LINE1 with M1 Filler, M2 Capper, M3 Case Packer, M4 Checkweigher, with M2 selected. |
| 01-core-plant-model\03-graph.png | Yes | API Explorer: the LINE1 query, formatted and run. The result shows LINE1 "Line 1" with workunits M1 to M4. |
| 01-core-plant-model\04-edge-machine.png | Yes | Schema Designer: EdgeMachine v1 with fields id, workunitId, workunit, edgePath, integrationProfile, edgeState, mapperState, unloadedGoodCount, unloadedRejectCount |
| 02-graphql\02-open-orders.png | Yes, but the result is empty | Query and variables run, and the result is `edges: []`. The sandbox has only 2 work orders (WO-TEST-1 and WO-TRACE-1, both Complete). **Also:** the status id is `InProcess`, not `In Process`, so the lab's variables would miss in-process orders even with data. |
| 03-work-orders\02-core-orders.png | Closest only | Work Order Management has no route, so this is its screen designer (version 0.0.40) instead of the live list |
| 03-work-orders\03-release-flow.png | Yes | Whole flow after View > Zoom to Fit. Captured at a 2160x1350 viewport and scaled down, because Zoom to Fit does nothing at 1440 px (the designer's minimum zoom). |
| 03-work-orders\04-release-screen.png | Yes | Screen designer: Work Orders (workOrderList v2) with filters, Search / Open / New Order / Release Selected buttons and the order table |
| 04-control-panel\02-run-by-hand.png | No | The Core control panel for M2 (controlPanelOnReleasedStart/M2) shows "WAITING FOR LOGIN" with a badge field. Getting past it needs an operator badge login, which would write data, so I didn't do it. |
| 04-control-panel\03-line-board.png | Yes | Screen designer: Line Board (Machines now, Orders loaded on machines, Edge links) |
| 05-golden-standard\03-devices.png | Yes | line1Opcua, Subscriptions tab: 12 subscriptions demo.plant1.line1.m1.* / m2.* |
| 05-golden-standard\04-normalizer.png | Yes | Whole flow, fitted (scaled from a 3600x2250 viewport, so text is small) |
| 05-golden-standard\05-handler.png | Yes, small | Whole flow fitted. The flow is very wide (about 15 nodes in a row), so labels can't be read at 1440x900. Consider a cropped detail shot. |
| 05-golden-standard\07-run-it.png | No | Same page as 02-run-by-hand: the M2 control panel waiting for a badge login, with no counts |
| 06-brownfield\04-mapper.png | Yes | Whole flow fitted (small text) |
| 07-downtime\03-plc-codes.png | Closest only | No routed screen for state lists (Core `stateManagement` has no route). Instead this is API Explorer showing LINE1-PRODUCTION's stateListStates with plcCode. Codes: 1 Product jam, 2 Low air pressure, 3 Cap feeder empty, 4 Emergency stop, 5 Sensor fault, 7 Motor overload, 8 Guard door open, 9 Controller major fault; no code 6. |
| 08-oee\03-rollup.png | Yes | Whole flow fitted |
| 12-andon\05-screens.png | Closest | Screen designer for andonBoard ("Andon", Open calls, Acknowledge / Resolve). It isn't the M2 control panel with the andon widget, because the control panel needs a badge login. |

## What blocks the remaining shots
1. **Routes**: the course screens and Core Work Order Management / State Management have no routes, so they can only be shown in the designer. Adding routes, or giving the role a menu, would make them openable.
2. **Control panel**: 02-run-by-hand, 07-run-it and the andon widget need an operator badge login on M2. That writes data, so it's left for you to decide.
3. **No open orders**: 02-open-orders returns nothing until Planned or Released orders exist (for example after Lab 3 step 2).

## Files
- `links\*.png` (17), `walkthrough\*.png` (4), `shots\**\*.png` (20), `links.json` (raw link results)
- Scripts: `links.js`, `shot.js`, `flowshot.js` + `zoomfit.js` + `resize.ps1` (via `flowfull.sh`), `gqlui.js`, `openbtn.js`. The browser listens on CDP port 9333 and is started by `open-chrome.cmd` through the scheduled task MesShotsChrome.

## Round 2 (2026-12-07, 1600x1000)

### New routes
| path | result |
|---|---|
| /mesDevCourse/workOrders | OK (Work Orders list) |
| /mesDevCourse/line/LINE1 | OK, but all four tables (Machines now, Orders loaded, Edge links, State history) render with zero height. Rows exist (4 / 1 / 4 / 50) but none are visible. Screen layout bug. |
| /mesDevCourse/oee | Opens, but shows "A transform error occurred". The flow `mesDevCourseScreenOeeToday` returns HTTP 500 (`$executeFlow("mesDevCourseScreenOeeToday", {})`). |
| /mesDevCourseAndon/andonBoard | Opens, but shows "Error retrieving data". The table query selects subfields on `customData`, which is JSON ("Field customData must not have a selection since type JSON has no subfields"). |
| /productionManagement/workOrderManagement/workOrders | OK. Core Work Order Management. Needs Search clicked before the list loads. |
| /productionManagement/manufacturing/workOrders/x | OK. Opens the same Work Order Management list with any id. |

### State changes
- WO-LAB3-01 was released from /mesDevCourse/workOrders (select, then Release Selected, then confirm). Now it's Released, with distribution `WO-LAB3-01-10-M2` (workunit M2, Released, qty 500, produced 0).
- Badge 1001 on M2's control panel **failed**: "Variable $payload got invalid value null at payload.create.userId". Employee `course-operator-1` (badge 1001) has `userId: null`. Core's operator login needs the employee to be linked to a user, so nothing was written. The control-panel shots (04-control-panel/02-run-by-hand, 05-golden-standard/07-run-it) are unchanged.

### Retaken shots
- 00-get-ready/03-gateway: Status Ok column now visible (✓).
- 02-graphql/02-open-orders: query run, 3 orders (WO-DEMO-03 Released, WO-DEMO-02 Planned, WO-LAB3-01 Released).
- 03-work-orders/02-core-orders: Core Work Order Management on its route, after Search. Shows WO-DEMO-02 Planned, and WO-DEMO-03 and WO-LAB3-01 Released.
- 03-work-orders/04-release-screen: course Work Orders with WO-LAB3-01 Released.
- 04-control-panel/03-line-board: live Line Board, but the tables are collapsed (see above).
- 12-andon/05-screens: live Andon board, with the "Error retrieving data" toast (see above).
- Flow shots 03-release-flow, 04-normalizer, 05-handler, 04-mapper, 03-rollup: rendered at 2x pixel density, cropped to the nodes, and fitted to 1600x1000. Wide flows are split into 2 or 3 stacked rows (gray band between rows) so labels can be read.
- Privacy: the user name and avatar in the app bar are covered with a gray box in all 36 app-bar images. A visual check of all 41 images found no other names or emails.
