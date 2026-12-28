"""Generate lab guides and LLM prompts for the course."""
import glob, json, os, sys

OUT = sys.argv[1]

LAB_12C = dict(n="12c", session="Any time after Lab 2", title="Optional: Lot traceability", time="45 min (optional), on your own",
         goal="Trace a finished lot back to its order, material lots, suppliers, operators, quality checks and machine stops, and a material lot forward to everything it went into, each with one query.",
         blocks="Data Models, GraphQL, MES Core",
         by_hand="Add the `consumptions` one-to-many relation to `MaterialLot` yourself and publish the new version. Then open the GraphQL explorer and watch autocomplete offer it inside `materialLot {`.",
         steps=["Find what MES Core already records for a lot: the `WorkOrder`, its `QualityReport` with `qualityChecks` against each `QualitySpecification`, and the workunit's `workunitStateHistories`. Purchased materials are Core `Product` records in category MATERIAL.",
                "Create `MaterialLot`, `ProductionLot` and `MaterialConsumption` in module `mesDevCourseTrace`. Relate them to Core's `Product`, `WorkOrder`, `QualityReport` and `Workunit`, and give `MaterialLot` and `ProductionLot` the one-to-many `consumptions` relation. Core's models stay as they are: every link lives in your models.",
                "Open **Course Data** (`/mesCourseData/courseData`) and press **Load the Lab 12c traced order**. It turns on once your three models are deployed, and loads order `WO-TRACE-1`, lot `FG-1208-01`, its material lots, consumptions, quality checks and state history (the records in `starter/traceability-seed.json`), adding only what's missing.",
                "Build the backward trace for lot `FG-1208-01` in the explorer with autocomplete, then compare it with `docs/course-1/examples/trace-finished-lot.graphql`. Filter the workunit's state history to the lot's start and end.",
                "Build the forward trace: start from material lot `L-7781` and follow `consumptions` to every finished lot and order it went into."],
         checkpoint="CP12c: the backward trace for FG-1208-01 shows its order, four material lots from three suppliers with who loaded them, the failed cap torque check, and the 5-minute cap feeder stop on M2. The forward trace from L-7781 finds lot FG-1208-01 and its order.",
         files=["solution/traceability/data-models/*.json", "starter/traceability-seed.json",
                "docs/course-1/examples/trace-finished-lot.graphql", "docs/course-1/examples/trace-material-lot.graphql"],
         prompt_task="Write the traceability query described below against the attached models and MES Core's model names, which I paste below.",
         checks=["Every one-to-many relation points at an existing `...Id` field on the related model.",
                 "No MES Core model was edited.",
                 "The query has no client-side joins or second query: every hop is a nested relation field.",
                 "The forward trace from L-7781 returns FG-1208-01."])

LABS = [
    dict(n=1, session=1, title="The plant on MES Core, and the course's own models", time="90 min, live",
         goal="Find Line 1 in MES Core's ISA-95 model, then add the two models the course needs that Core doesn't have.",
         blocks="Data Models, MES Core",
         by_hand="Before you open the designer, sketch Line 1 on paper: Area `PACK`, Workcenter `LINE1`, Workunits `M1` to `M4`, and which of Core's records (states, state lists, schedules) hang off each workunit. Then check your sketch against the GraphQL explorer.",
         steps=["Tour MES Core's plant model in the GraphQL explorer: `area`, `workcenter` and `workunit` for Line 1, each workunit's `productionStateList` and its `stateListStates` (note the `plcCode` column), the `Mode` records, and Plant 1's shift `schedule` records with their `scheduleEvent` rules.",
                "Find the `MES Developer Course` module group and the `mesDevCourse` module that will hold your work, in **Development**, **Module Groups** and **Modules**. The course package already added both.",
                "In **Data Models**, press **Design** to open the Schema Designer, then **File**, **New Model**. (The **+** button on Data Models makes a model without a version, which you can't design.) Create `EdgeMachine`, kind Reference and type Setup: one record per workunit the edge reports for, with `workunitId` + `workunit` related to Core's `Workunit`, `edgePath`, `integrationProfile` (STANDARD or MAPPED), the JSON fields `edgeState` and `mapperState`, and `unloadedGoodCount` / `unloadedRejectCount`. Add unique indexes on `workunitId` and `edgePath`.",
                "Create `OeeShiftResult` the same way, kind Reference and type Transactional, related to Core's `Workunit` and to the platform `Schedule` (a shift), with a unique index on workunit, schedule and shift date.",
                "Add Line 1's four pieces of equipment as `EdgeMachine` rows (M1 and M2 STANDARD, M3 and M4 MAPPED). Create one yourself with `createEdgeMachine` in the GraphQL explorer to see the shape, then open **Course Data** (`/mesCourseData/courseData`) and press **Add Lab 1 equipment**: it turns on once `EdgeMachine` is deployed and adds the rows that are still missing."],
         checkpoint="CP1: both models are deployed, and `edgeMachine { edges { node { edgePath workunit { name } } } }` returns M1 to M4 with their Core workunit names.",
         files=["solution/data-models/EdgeMachine.json", "solution/data-models/OeeShiftResult.json", "starter/seed-data.json"],
         prompt_task="Write the ModelDefinition for one model at a time, matching the conventions in the attached examples. It relates to MES Core models, which already exist: don't redefine them.",
         checks=["The model saves and shows up in the GraphQL explorer.",
                 "Every relation has both an `...Id` field and a relation field, and the related model is Core's (`Workunit`, `Schedule`), not a copy.",
                 "No MES Core model was edited."]),
    dict(n=2, session=1, title="GraphQL for MES", time="60 min, on your own after the session",
         goal="Read and write MES Core data through the generated API before any screen exists.",
         blocks="GraphQL API",
         by_hand="Write the open-orders query by hand in the GraphQL explorer.",
         steps=["Query Planned and Released work orders with their product and `workOrderStatus`, newest first.",
                "Page through `productionHistory` with `first` and `after`, and walk from a record to its order through `workOrderProcessDistribution.workOrderProcess.workOrder`.",
                "Create a Planned work order, change its `workOrderStatusId`, then upsert an `OeeShiftResult` by `id`. Fuuz allows one result per machine, shift and date, so delete your practice row when you're done.",
                "Total good and scrap `productionHistory` per workunit for today."],
         checkpoint="CP2: saved queries for open orders and today's totals run without errors, and the open orders query returns the orders you created. Today's totals come from the sample week until your own line produces, in Lab 4.",
         files=["`solution/flows/system/mesDevCourseSysOeeShiftRollup.json` (its query nodes are worked examples)"],
         prompt_task="Write the GraphQL query or mutation and its variables for the request below.",
         checks=["It runs in the explorer without schema errors.", "Filters use `_eq`, `_in`, `_gte` and relation filters rather than client-side filtering."],
              before="Your application has no work orders yet: the ERP sends them in Lab 9. Create two Planned orders first (step 3). The production history you see is the course package's sample week, until your own line produces in Lab 4.",
              prompt_files=["solution/flows/system/mesDevCourseSysOeeShiftRollup.json (query examples)"]),
    dict(n=3, session=2, title="Work order screens", time="90 min, live",
         goal="A planner can find, create and release work orders to the line.",
         blocks="Screens, Screen flows",
         by_hand="Build the work order table and its filter form in the screen designer.",
         steps=["Build `WorkOrderList`: filter form (status, product, ERP order), table bound to Core's `WorkOrder` with `dataPath: edges` and the status colored, Search, New and Release buttons, and an Open icon on each row (an action column whose navigation reads `$$.rowData.id`). Give it the path `/mesDevCourse/workOrders` in **Routes**.",
                "Build `WorkOrderDetail`, with the path `/mesDevCourse/workOrders/:id` in **Routes**: a form bound by `$metadata.urlParameters.id`, number, product and quantity inputs, a Save button that upserts a Planned order, Core's production history for the order underneath, and planned, good, scrap and percent-complete tiles above it, totaled by a `$query` on page load into Screen context.",
                "Build the Screen flow `Screen 01 - Release Work Orders` and wire it to the Release button. In MES Core an order runs through an operation (`WorkOrderProcess`) dispatched to a workunit (`WorkOrderProcessDistribution`): the flow creates one of each, on the line's constraint workunit M2, and marks the order Released."],
         checkpoint="CP3: create an order, release it from the list, and find its Released dispatch on M2's control panel (`/mesDevCourse/controlPanel/M2`).",
         files=["solution/screens/WorkOrderList.json", "solution/screens/WorkOrderDetail.json",
                "solution/flows/screen/mesDevCourseScreenReleaseOrders.json"],
         prompt_task="Generate the screen JSON (Craft.js flat node map) for the screen described below.",
         checks=["Every input and column has `dataPath` and `label`.", "Tables use `query.dataPath: \"edges\"`; forms use `\"edges[0]\"`.",
                 "Releasing the same order twice doesn't create a second dispatch."]),
    dict(n=4, session=2, title="Running the line on MES Core", time="90 min: run an order live, build the line board on your own",
         goal="Run an order by hand on the control panel, then build a line board that shows what Core recorded.",
         blocks="MES Core screens, Screens",
         by_hand="On M2's control panel (`/mesDevCourse/controlPanel/M2`), sign in with badge `1001`, press **Start Run** to load the order you released in Lab 3, then **Stop**, **Set Reason** to a downtime reason and **Resume**, and **Scrap** 3 parts with a reason. Write down which Core records changed after each action.",
         steps=["Check your notes in the GraphQL explorer: `productionSetupOutput` (the loaded order), `workunitStateHistory` and `productionHistory`.",
                "Build `LineBoard` for a line passed as `/mesDevCourse/line/LINE1`: one tile per machine colored by its current state (a Cards element whose container style reads `$card.data.currentStateHistory.state.color`), with the mode and how long it has been in that state, the orders loaded on machines with good and scrap, the `EdgeMachine` links, and the line's latest state history.",
                "Put the tiles and tables on the `Native` tab of a Tabs element. Stretch: on a `Dashboard` tab, draw the same board as an HTML page in a Webpage element whose URL transform runs one `$query` and returns a `data:text/html` URL (the reference is `tools/dashboards/line-board.html`).",
                "Turn on live data on the tables, then change a state on the control panel and watch the board follow.",
                "Stretch: build `ProductionHome` at `/mesDevCourse/productionHome`, one tile per machine with its state, the order in process and the operators signed in, and an **Open control panel** button for each machine."],
         checkpoint="CP4: with an order loaded on M2, a state change and a scrap report on the control panel show up on your line board without a reload.",
         files=["solution/screens/LineBoard.json"],
         prompt_task="Generate the screen JSON for the read-only line board described below, using MES Core's models.",
         checks=["The board only reads: every change goes through the control panel or Core's flows.",
                 "Nested columns such as `currentStateHistory.state.name` show values, not blanks."]),
    dict(n=5, session=3, title="Golden standard line", time="75 min, live",
         goal="Machines 1 and 2 follow the line standard and feed MES Core with no machine-specific logic.",
         blocks="Edge Gateway, Edge flows, System flows, Document flows",
         by_hand="Fill in the `opcua_address` column of `standard/tag-template.csv` for Machine 2, the Food Plant capper, before touching the gateway. Its tags are on the simulator's Tags page; check your answers against the table at the end of `standard/line-integration-standard.md`.",
         steps=["Open the Food Plant simulator from Kojo (`http://localhost:4880`) and check that the filler and capper on `LINE-FILL1` are running. Its Fuuz package already gave your `sims-gateway` an OPC UA client device, `simsFoodPlantOpcua`, at `opc.tcp://host.docker.internal:4841/UA/FoodPlant`: `host.docker.internal` is how the gateway, in Docker, reaches your computer. M1 is `FILLER01` and M2 is `CAPPER01`.",
                "Create the `mes.standardSignal` topic, and give your gateway's user access to it and to the `mesDevCourse` module: follow [Give the gateway access](../../GETTING-STARTED.md#give-the-gateway-access). Without it no signal reaches the topic, and the gateway's log fills with access errors.",
                "On `simsFoodPlantOpcua`, add one subscription per M1 and M2 tag in your tag template, with the tag's standard path as its id, such as `demo.plant1.line1.m2.Count.Good` for the capper's `Mes/GoodCount`. Create them in the API Explorer with [`setup-m1.graphql`](../../starter/subscriptions/setup-m1.graphql) (skip it if you ran it during setup) and [`lab-05.graphql`](../../starter/subscriptions/lab-05.graphql): the device's Subscriptions form makes an id of its own, such as `demoPlant1Line1M2CountGood`, which the flow can't read. The count subscriptions have an update frequency of 5 seconds: the filler and capper count about five bottles a second, and a message per bottle swamps System 02. An event carries only that subscription id, at the end of its topic, and the value as a string. Restart the gateway so it picks up the new subscriptions. On the gateway, a Device Subscription node listens to exactly one subscription, so give an Edge flow one node per subscription, all wired to the same next node, and select a subscription in each (a node with none selected never fires). Then assign the flow to your gateway: in **Device Gateways**, open `sims-gateway` and add it on the **Device Gateway Data Flows** tab. An Edge flow that isn't assigned to a gateway never runs. `tools/install.py --gateway <gateway id>` does both for the reference flows.",
                "Build `Edge 01 - Standard Signal Normalizer`: device subscription, a JSONata transform that turns the subscription id into a standard signal (reading PackML's `Execute` as `EXECUTE` and unit mode 1 as `PRODUCTION`), and a Mutate node that publishes it to `mes.standardSignal` with the `publishMessages` mutation. On the gateway the Publish node can't find application topics, so Edge flows publish through the API.",
                "Build `System 02 - Standard Signal Handler` in the cloud: a topic source (the signal arrives in `value`), a lock per machine (few retries for good counts, many more for rejects, states and faults, because the next one can be minutes away), the `EdgeMachine` and loaded-order queries, a JSONata decision, and an Execute Flow node that calls MES Core's `productionFunctions` flow with `PRODUCE`. Start with the count branch only.",
                "Link M1 and M2 to `simsFoodPlantOpcua` (named *sims: OPC UA food plant* in lists), with **Primary** ticked: press **Add mapping** on **Work Unit Device Map** (`/resourceManagement/workunits/workunitDevices`), once for each. Then build `Document 01 - Order Download Handshake` on `ProductionSetupOutput` creates. Device functions come with the driver: write `Mes/OrderNumber`, `Mes/OrderProduct`, `Mes/OrderIdealCycleTime` and `Mes/OrderReq` in the machine's `Mes` folder with the OPC UA driver's `opcuaWrite` function, an array of `{ nodeId, value, dataType }`. The flow finds that folder from the machine's heartbeat subscription, so no node id is typed into it."],
         checkpoint="CP5: load an order on M2's control panel and watch its good count climb, while M1's units collect on its EdgeMachine record and the order context lands in M2.",
         files=["standard/line-integration-standard.md",
                "solution/flows/edge/mesDevCourseEdgeStandardNormalizer.json",
                "solution/flows/system/mesDevCourseSysStandardSignalHandler.json",
                "solution/flows/document/mesDevCourseDocOrderDownload.json"],
         prompt_task="Write the flow described below, using the standard signal envelope from the attached normalizer and MES Core's productionFunctions payload from the attached handler.",
         checks=["Counts go to the order loaded on the workunit, through Core's flow, never by writing `ProductionHistory` directly.",
                 "A counter rollover produces a small positive delta, not a negative one.",
                 "Units counted with no order loaded aren't lost."],
              stuck="If the count on M2's control panel stands still, reload the page first: the panel can miss updates while the counts are still being recorded.\n\nIf counts stop and the Food plant's machines show \"Plant not in production (CIP)\", the plant is cleaning: press **Production** on its Live View. It finishes the cleaning cycle first, which can take up to an hour."),
    dict(n=6, session=4, title="Brownfield mapping", time="75 min: score the gaps on your own after Session 3, then map them live",
         goal="Machine 3 has none of the standard. Map it at the edge so the MES can't tell the difference.",
         blocks="Edge flows, JSONata",
         by_hand="Run `standard/brownfield-gap-checklist.md` against Machine 3 and score each row before writing code.",
         steps=["Open the ControlLogix simulator from Kojo (its package and the `simsLogixL83e` device came with the course setup), then add three subscriptions to `simsLogixL83e` by running [`lab-06.graphql`](../../starter/subscriptions/lab-06.graphql) in the API Explorer (the device's Subscriptions form makes ids of its own, which the mapper can't read): id `sims.simsLogixL83e.Line_RejectCount` on tag `Line.RejectCount` (DINT), id `sims.simsLogixL83e.Line_FaultCode` on tag `Line.FaultCode` (DINT) and id `sims.simsLogixL83e.HMI_Mode` on tag `HMI_Mode` (SINT). The PLC's tag names have a dot where the ids have an underscore, and one wrong tag name stops the whole device from reading. Restart the gateway so it picks them up. Edge 02 gets one Device Subscription node per tag, all wired to the same Set Context node, and is assigned to your gateway. The node's list searches by subscription name, which has the PLC's dot: look for `Line.State`.",
                "Build `Edge 02 - Brownfield Mapper`: keep the raw event, lock, read M3's `EdgeMachine.mapperState`, then in one JSONata transform translate the integer state and the OEM alarm numbers to the standard, and publish standard signals.",
                "From the simulator's page, run the infeed jam and major fault scenarios, press the e-stop alarm, and write 0 to `Line.GoodCount`; confirm the states and counts in MES Core stay right."],
         checkpoint="CP6: M3's state history in Core shows Running, fault states picked by plant fault code, and ESTOP, with correct counts and no change to System 02.",
         files=["solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json",
                "standard/brownfield-gap-checklist.md"],
         prompt_task="Write the JSONata mapping expression that turns the legacy signals below into golden standard signals.",
         checks=["Right after a deploy, M3 shows no state until `Line_State` reports, rather than a made-up STOPPED.", "An e-stop shows as ABORTED, and a jam or major fault as HELD, whatever Line.State says, and warnings like label low don't stop the clock.", "No change was needed in System 02 or any MES flow."]),
    dict(n="6b", session=4, title="Stretch: a vendor checkweigher", time="45 min (optional), on your own",
         goal="Map the vendor checkweigher onto the standard, inferring its state from what it does report.",
         blocks="Edge flows, JSONata, OPC UA",
         by_hand="Open the Food Plant simulator's Tags page and find the checkweigher `CW01` on `LINE-FILL1`. Score rows 2, 4 and 9 of `standard/brownfield-gap-checklist.md` for it, then write down how you'd tell running from stopped, and whether a full reject bin is a stop.",
         steps=["Workunit M4 and its MAPPED `EdgeMachine` record are already in the seed. On `simsFoodPlantOpcua`, add one subscription each, by running [`lab-06b.graphql`](../../starter/subscriptions/lab-06b.graphql) in the API Explorer (the device's Subscriptions form makes ids of its own, which the mapper can't read), for `CW01/AcceptCount`, `CW01/RejectCount` and `CW01/BeltSpeed` (node ids start `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/`), with the ids `cw01.AcceptCount`, `cw01.RejectCount` and `cw01.BeltSpeed`, the two counters with an update frequency of 5 seconds. Restart the gateway so it picks them up.",
                "Build `Edge 03 - Checkweigher Mapper (Machine 4)` with one Device Subscription node per tag (a node with none selected never fires), and assign the flow to your gateway.",
                "Map `AcceptCount` and `RejectCount` to the standard counters with `rolloverAt` set to 2^32, since they are 32-bit unsigned counters. Turn `BeltSpeed` into the state: above zero is `EXECUTE`, zero is `STOPPED`. Stamp every signal with the gateway's time and publish to `mes.standardSignal`.",
                "On the simulator's Tags page, write 0 to `CW01/AcceptCount`, as an operator resetting the counter would. Confirm M4's good count in MES Core doesn't drop or jump."],
         checkpoint="Optional: M4 reports counts and stops, with no change to System 02.",
         files=["solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json",
                "standard/brownfield-gap-checklist.md"],
         prompt_task="Write the JSONata mapping expression for the device described below, publishing golden standard signals.",
         checks=["When the line stops for clean in place, M4 shows Stopped within seconds of its belt.",
                 "Every M4 signal carries the gateway's time.",
                 "A counter reset doesn't produce a negative or huge count."],
                 prompt_checks=["When the belt stops, M4 shows Stopped within seconds.",
                                "Every M4 signal carries the gateway's time.",
                                "A counter reset doesn't produce a negative or huge count."]),
    dict(n=7, session=4, title="Downtime from the machine", time="75 min: live, then the open-downtime report on your own",
         goal="Machine states and fault codes drive MES Core's state history, and operators only add what the machine can't tell them.",
         blocks="System flows, MES Core state lists",
         by_hand="Write a table on paper: each golden standard state and fault code on Line 1 (the Food Plant simulator's Alarms page lists the filler and capper alarm codes; `FIL-101` reports fault code 101), the Core `State` it should become, and whether an operator should add a note.",
         steps=["Compare your table with the `plcCode` values on the `LINE1-PRODUCTION` state list. Change one, or add a state for a fault the plant cares about.",
                "Add the state branch to System 02: a STATE signal, with the machine's last fault code, picks a Core state on the workunit's list for its mode, and an Execute Flow node calls Core's `workunitFunctions` flow with `STATE_CHANGE`.",
                "On the Food Plant simulator's Scenarios page, run **Filler jam**: M1 goes Held with fault code 101 for about 45 seconds, then recovers. Watch the state change on your line board, then add a note to the stop on M1's control panel. Run **Packaging E-stop** next: every machine on the line aborts with code 1."],
         checkpoint="CP7: a simulated jam puts M1 in the state its fault code maps to, recovery puts it back to Running, and both show in Core's state history with the shift they fell in.",
         files=["solution/flows/system/mesDevCourseSysStandardSignalHandler.json", "starter/seed-data.json"],
         prompt_task="Write the JSONata that turns a golden standard STATE signal and fault code into a MES Core STATE_CHANGE request, using the state list described below.",
         checks=["A state that isn't on the workunit's list for its mode falls back to STOPPED instead of being refused.",
                 "A repeated STATE signal with no change doesn't create another history record."]),
    dict(n=8, session=5, title="OEE rollup and dashboard", time="90 min: live, then the dashboard on your own",
         goal="OEE per machine per shift, computed the same way every time from MES Core's histories.",
         blocks="System flows, Aggregations, Screens",
         by_hand="Compute availability, performance and quality for one shift with a calculator from Core's state and production history, then compare with the flow.",
         steps=["Build `System 01 - OEE Shift Rollup` on an hourly schedule: get availability from each workunit's schedule group, then how that time was used from its state history. In a JSONata step, `$scheduleGroup(id).getCurrentSchedules(from, to, { \"inclusive\": true })` returns the shifts and `$scheduleGroup(id).getAvailabilityBetween(from, to)` returns the time the machine was meant to run, with breaks and holidays taken out. A schedule group with no shifts means planned 24/7: use MES Core's `default` group for it, whose one shift runs around the clock. Fuuz joins the back-to-back days of that shift into one long range, so cut it into days, one result each. Keep the shifts that just ended, read `workunitStateHistory` and `productionHistory` for them, and compute OEE by state category. A machine can stay in one state for days, so also read each workunit's `currentStateHistory`, and history rows that ended after the shift began, however long ago they started. Look back a day, not an hour, so the first run has shifts to work out: the reference flow looks back 65 minutes until you set `$lookbackMinutes` to `1440`.",
                "Upsert results with a deterministic id so reruns overwrite. Only one result per machine, shift and date is allowed, and one refused row stops the whole save: if a row already exists under another id, such as your practice row from Lab 2, update that one.",
                "Build `OeeDashboard`: OEE, availability, performance and quality as ring gauges, a 14-day trend against the 85% world-class line, and a filterable results table. Performance over 100% means the ideal cycle time or a count is wrong: save it as 100% so it can't lift OEE, and show the real figure in a **Check** column so someone fixes the cause. The gauges come from `Screen 02 - OEE Today`, a System flow: the Refresh button's transformation calls `$executeFlow(\"screen02OeeToday\", { \"variables\": {} })` (the id Fuuz gave your flow, shown on its Details tab), which returns the flow's response, reads the trend with `$query`, and keeps both in Screen context with `fn.setContextValue`. The gauges and the trend are SVG drawn by a JSONata style transform on a container, so they redraw whenever that context changes. The page load presses the button. Build these on the `Native` tab of a Tabs element; a `Dashboard` tab can draw the same figures in HTML, like the line board's (stretch)."],
         checkpoint="CP8: the dashboard shows OEE for the last completed shift.",
         files=["solution/flows/system/mesDevCourseSysOeeShiftRollup.json", "solution/screens/OeeDashboard.json"],
         prompt_task="Write the OEE calculation described below.", checks=["Available time comes from the workunit's own schedule group: breaks, holidays and days with no shift don't count.", "A schedule group with no shifts means planned 24/7, and every hour counts.", "Planned downtime reduces planned production time, not availability.", "A state that began before the shift is clipped to the shift window.", "A machine that stayed in one state for the whole shift gets that state's time, however long ago it began."]),
    dict(n=9, session=5, title="ERP integration", time="60 min: demonstrated live, built on your own",
         goal="Orders come from the ERP; completions go back.",
         blocks="Integration, Data Mapping",
         by_hand="Write the field mapping from ERP order to MES Core's `WorkOrder` yourself.",
         steps=["Start the SAP S/4HANA simulator in Kojo and install its Fuuz package, **Plant Sim SAP S-4HANA**, from the simulator's **Fuuz package** tab, then restart the gateway (`docker compose -p fuuz-sims-gateway restart gateway`). Plant 1000 has released production orders. Your gateway reaches the simulator on your computer, with no tunnel and no public address.",
                "Open the `simsSapS4` device the package created on `sims-gateway`: an HTTP Client with base URL `http://host.docker.internal:8123` and two headers, `Accept: application/json` and `Authorization: Basic` followed by the Base64 of the simulator's training logon. At your plant you'd create this device yourself, with your SAP system's address and a service account. Prove it answers before you build on it: run the package's `simsSapS4OrderList` flow with `{ \"plant\": \"1000\" }`, and note three orders and their statuses to check your pull against. Your own flows call the device with `$executeDeviceFunction` and its `HTTPRequest` function.",
                "Build `Integration 01 - ERP Work Order Pull` on a 5 minute schedule. A flow doesn't bring a schedule: add one in **Data Flow Schedules**, with a frequency of type Cron, `*/5 * * * *`. (The reference build's package installs one turned off: set both the schedule and its frequency to **Active**.) It reads `A_ProductionOrder_2` for plant 1000 with each order's status, keeps the released ones (status REL, not TECO or DLV), and maps each SAP material to a course product. New orders arrive Planned, with the SAP order number in `externalId`.",
                "Build `Integration 02 - ERP Completion Post` with two triggers, `WorkOrder` updates and `ProductionSetupOutput` deletes: when an ERP order is Complete in Core and no machine has it loaded, total its production history and post a final confirmation of the order's last operation to `ProdnOrdConf2` in `API_PROD_ORDER_CONFIRMATION_2_SRV`. SAP wants a CSRF token on every change, so fetch one first with `x-csrf-token: Fetch`. Core sets an order Complete by itself when its quantity is reached, often while the machine still runs it, so a post on that update alone leaves out every unit made after it. Ending the run deletes the machine's `ProductionSetupOutput`, and that is when the count is final. Lock the order while you post, so SAP never gets two confirmations. An order finished short stays In Process, because **Order Finished** on the control panel completes only its dispatch: set the order to Complete in Core to post it."],
         checkpoint="CP9: the released SAP orders appear as Planned; completing one in Core posts its good and scrap back to SAP as a confirmation you can see on the simulator's page.",
         files=["solution/flows/integration/*.json"],
         prompt_task="Write the Integration flow described below.", checks=["Running the pull twice doesn't create duplicates.",
                                                                            "A failed post doesn't mark the order synced, and SAP's error message lands in the log."],
              prompt_checks=["Running the pull twice doesn't create duplicates.",
                             "A failed post doesn't mark the order synced."]),
    dict(n=10, session=5, title="Roles and access control", time="45 min, live",
         goal="Operators, supervisors and engineers each see and do only their part.",
         blocks="Access Control, Roles",
         by_hand="The course package already gave your application three roles: **MES Course Developer**, **MES Course Operator** and **MES Course Supervisor**. Open each in **Roles**, follow it to its policy group and policies in **Access Control Policies**, and write down what each one allows and denies. `GETTING-STARTED.md` (Training users and roles) explains the policy grammar, and `starter/access.json` is the source.",
         steps=["Check the operator and supervisor policies against what you built: every flow and screen id they name should be one of yours. Add any id that differs from the reference, such as a screen you named your own way.",
                "Create an **MES Course Engineer** role (id `mesCourseEngineer`) for the people who maintain the line's setup: everything the supervisor can do, plus create and update on the plant model and state lists (`Area`, `Workcenter`, `Workunit`, `State`, `StateList`, `StateListState`, `ScrapReason`, `AndonReason`), with no access to the designers.",
                "Add a second user (or use a second browser profile), give it the operator role as its default, and sign in as it. Then do the same for the supervisor and engineer roles, and check the menus, the screens that open, and the mutations that are refused."],
         checkpoint="CP10: signed in as an operator, the menu has no work order list, and releasing an order or editing a state list is refused; a supervisor can release an order; an engineer can add a state to a state list but can't open the flow designer.",
         files=["`starter/access.json` holds the reference roles, policy groups and policies the course package installed."], prompt_task="Review the role design described below for gaps.", checks=["Every screen and model you built has a role that can use it.",
                                                                                           "Deny statements are used only where an allow would be too broad, since a deny always wins."],
               prompt_files=[],
               prompt_checks=["Every screen and model has an owning role."]),
    dict(n=12, session=6, title="Extend MES Core and ship: andon call", time="90 min, live",
         goal="Add a common MES feature on top of MES Core without touching Core's own objects, package it, and decide where else your plant would extend Core.",
         blocks="Data Models, Screen flows, Document flows, Edge Gateway, Screens, Packages",
         by_hand="Create the `AndonCall` model in your own module, including its update trigger that stamps response and resolution times. Then fill in the first three rows of `docs/labs/fit-gap-worksheet.md` for your own plant.",
         steps=["Create the `mesDevCourseAndon` module and the `andonCallNumber` sequence (type `Int`). Create `AndonCall` in that module, related to MES Core's `Workunit` (a machine or station) and `AndonReason` (the kind of help). It keeps who raised, acknowledged and resolved the call (`raisedByUserId`, `acknowledgedByUserId`, `resolvedByUserId`), when, and a `resolutionNote`. Each Core andon reason keeps its priority, light color and response target in `customData`; the seed has them.",
                "Build `Core Ext 01 - Andon Call Actions` (raise, acknowledge, resolve, and no duplicate pages). The screens send it `ACTION` as `raise`, `acknowledge` or `resolve`.",
                "Drive the stack light with the OPC UA driver's `opcuaWrite` function on `Mes/AndonLight` in the machine's `Mes` folder on the Food plant simulator; watch it change on the simulator's Tags page. Core's `WorkunitDevice` already links each workunit to its device, so no model gains a field. Then build `Core Ext 02 - Andon Light And Notify`: the highest-priority open call sets the light, and a new call goes to a notification channel.",
                "Say who hears about a call with a **Notification Channel**, so nobody edits a flow to add a responder. In **App Management**, **Notifications**, create `Andon Calls` with the input schema and email template in `solution/setup/NotificationChannel.json`. On its **Notification Channel Recipients** tab, press **+** and pick yourself under **Users**, or type an address such as `example@example.com` under **Email Addresses**. In `Core Ext 02`, a **Send Notification** node sends the call's id, machine, reason and a link: `https://<enterprise domain>/screen/andonBoard?parameters.callId=<call id>&tenant=<tenant id>`. Read the domain from the System API's `enterprise` and the tenant from `$state.metadata.tenantId`, so the link still works after you install the package somewhere else. Put a **Mutex Lock** node (Resource ID `\"notify/andonCalls\"`) before the domain query, with a **Lock TTL** of 120,000 ms and 1,000 retries. After the send, a **Merge Context** that keeps `sentAt` as `$millis()`, a **Delay** of 1,100 ms, a **Query** for the `notificationCommunication` whose `message` contains the call's id, and an **If/Else** that goes to a **Mutex Unlock** once it is there or a minute has passed, and back to the delay otherwise, so two calls raised at the same moment each get their own notification. The minute keeps a notification that is never recorded from holding up the calls after it. A **Try/Catch** after the lock, with its catch branch logging the error and going to the unlock, keeps a failed send from holding up the next call.",
                "Build the `AndonCallButton` widget screen: one big tile per active andon reason, most urgent first (`customData.priority`). Tapping a tile raises a call for that reason on this workunit and the tile reads CALLED; once a responder acknowledges it reads ON THE WAY in green, and a second tap clears the call at the station. The widget reads the workunit from `$metadata.urlParameters.workunitId` and passes `$metadata.user.id` to the flow as the person raising the call.",
                "Now change the Machine Control Panel without editing it, with an **Application Substitute**: a copy that Fuuz opens wherever the original is used, while the original stays as it came. Open the panel in the Screen Designer, choose **File**, **Create Substitute** and confirm. You're now in a new screen, `Machine Control Panel - Substitute`. In **File**, **Edit Properties**, change its module to `MES Developer Course Andon`, so your package includes it. The change is stored when you save the screen.",
                "In the substitute, hide the tiles your widget replaces: they raise MES Core andon requests, and yours raises your own calls. In **Structure**, search for `AndonTiles` and select the container around it, `Container61`. In **Properties**, turn on **Hide** under **Behavior**. Clear the search.",
                "Add your widget. From **Elements**, drag a **Widget** onto the canvas and pick **Andon Call**; the list has only screens with **Usable as Widget** turned on. In **Properties**, set **System Name** to `AndonCallWidget`, press the `</>` button beside **Screen Parameters** and enter `{ \"workunitId\": $metadata.urlParameters.id }`. Then, in **Structure**, drag the widget by its handle onto `Container62`, right below `Container61`. That puts it in the **Andon** sheet, which the panel's **ANDON** button opens. In your widget, name the open-call form `StationCalls` (data `{ open: [...] }`): the panel closes the sheet when it changes.",
                "Save and deploy the substitute. When Fuuz asks whether to create a route first, choose the **X**: a substitute uses the original's route. Open M2's control panel the usual way and press **ANDON**: you see your tiles. In **App Designer**, the original now has a purple dot, which means substituted.",
                "Go back, then forward again. In the substitute's **File**, **Edit Properties**, turn off **Active** and save, accepting the new version number: M2's link opens the original again. Turn **Active** back on and save. Neither needs a deploy. That switch is your way out if a change goes wrong on the floor.",
                "Build the `AndonBoard` screen for supervisors and responders: counts of calls waiting, answered and past their response target, then every open call as a card edged in its light color, oldest first, with Acknowledge and Resolve on the card. Resolve asks what was done in a form step before it calls the flow. The email's link opens the board with `$metadata.urlParameters.callId`: when it's there, show only that call, ready to resolve.",
                "Package the module in **Package Definitions**: your model, sequence, module, notification channel, two flows and three screens, the substitute included. Leave the channel's recipients out: each environment has its own. On the module and the sequence, set **Insert Before** to **DataModel**, so they're installed before the model that uses them. The linter lists `Workunit`, `AndonReason`, the module group and the original panel as not selected. Leave them out: they come with MES Core and the course package. Install your package in your QA environment, which needs those two first. If your application has only a Build environment, export the `.fuuz` file and check that it holds only your module's models, flows and screens.",
                "Finish the fit-gap worksheet: for each area of your plant, adopt Core as is, extend it the way you just did, or build your own, and why."],
         checkpoint="CP12: tapping MAINTENANCE in the Andon sheet on M2's control panel turns its light RED and emails you a link that opens the call; acknowledging it on the andon board makes it flash and shows ON THE WAY on the control panel; resolving turns it off and records response and resolution times. The package installs cleanly in QA, and your fit-gap worksheet has a decision and reason on every row.",
         files=["solution/core-extension/data-models/AndonCall.json", "solution/setup/Sequence.json",
                "solution/setup/NotificationChannel.json",
                "solution/core-extension/flows/mesDevCourseCoreAndonActions.json",
                "solution/core-extension/flows/mesDevCourseCoreAndonLight.json",
                "solution/core-extension/screens/AndonCallButton.json",
                "solution/core-extension/screens/AndonBoard.json", "docs/labs/fit-gap-worksheet.md"],
         prompt_task="Adapt the attached andon artifacts to the MES Core model and field names I paste below.",
         checks=["No Core model or flow was edited, and neither was the Machine Control Panel: its substitute differs from it in only two places, the added Screen Widget and the hidden tiles.", "A second press of the same call doesn't page twice.",
                 "A workunit with no primary `WorkunitDevice` (M3) still shows calls on the board without trying to write a light.",
                 "The package contains only your module."]),
    dict(n="12b", session=6, title="Stretch: scrap reason Pareto", time="40 min (optional), on your own after the session",
         goal="Show which scrap reasons matter most, and expose how much scrap has no reason at all.",
         blocks="GraphQL, JSONata, Screens",
         by_hand="Write the JSONata grouping expression (`$r{ key: $sum(quantity) }`) yourself.",
         steps=["Build `Core Ext 03 - Scrap Pareto`: query MES Core `ProductionHistory` where `scrap` is true for one `Workcenter` (line) and time range, then group the quantities by `scrapReason.code`.",
                "Build the `ScrapPareto` screen: time range and line filter, and a Show button whose transformation calls the flow with `$executeFlow(flowId, { \"variables\": { from, to, workcenterId } })` and keeps the response in Screen context with `fn.setContextValue`. `$executeFlow` returns the response only from System flows, so make the flow a System flow; a flow action step's post transform receives the button, not the response. Draw the Pareto as SVG from that context (bars per reason, a cumulative-percent line), with tiles for total scrap and the top reason.",
                "Discuss: edge-counted scrap arrives through Core's PRODUCE with no reason. What would you change on the line, in the handler or in the control panel to fix that?",
                "Stretch further: replace the client-side grouping with a GraphQL aggregation."],
         checkpoint="Optional: the Pareto draws a bar for each reason operators picked on the control panel, with any scrap counted at the edge shown as Unassigned.",
         files=["solution/core-extension/flows/mesDevCourseCoreScrapPareto.json", "solution/core-extension/screens/ScrapPareto.json"],
         prompt_task="Write the JSONata that builds a Pareto from the query result described below.",
         checks=["Bars are sorted largest first and the last cumulative percent is 100%.", "Records with no reason count as Unassigned."]),
    LAB_12C,
]


# Learner-facing framing for each lab guide: why it matters, how it connects to
# what experienced controls and MES engineers already know, and what to reflect on.
FRAMING = {
    1: dict(situation="Before the MES can track anything, it has to know the plant: which area and line each machine belongs to, what it makes, and when shifts run. MES Core already models all of that. Your job is to find your way around it, then add only what Core doesn't have.",
            world="If you've used Sepasoft's equipment model or built ISA-95 tables behind Ignition, Core's Area, Workcenter and Workunit will look familiar. Here they're Fuuz models with relations, and your own models relate to them the same way.",
            reflect=["Why does the course keep edge data in its own `EdgeMachine` model instead of adding fields to Core's `Workunit`?",
                     "Which of Core's records would you expect to change most often at your own plant?"]),
    2: dict(situation="Screens and flows come later. First, prove you can get answers out of the data and put records in, using the API every screen, flow and integration will share.",
            world="The GraphQL explorer is your query browser, but for an API that already knows every relation. Where you'd write a join, you nest a relation field.",
            reflect=["Which query would have needed a join in SQL? How did you express it here?",
                     "When would you aggregate on the server instead of summing in a screen?"]),
    3: dict(situation="A planner gets orders from ERP and needs to find them, check them and release them to the floor. This is the first screen people outside the control room will use.",
            world="The screen designer plays the part of Perspective views or FactoryTalk displays. Screen flows play the part of the scripts behind your buttons.",
            reflect=["What does the Release flow check before it changes an order's status? What else should it check at your plant?"]),
    4: dict(situation="MES Core already has the flows behind an operator's control panel: load an order, change state, report scrap. The course installs the Machine Control Panel on top of them: a status band, the order card and five big buttons that change with the machine's state. It runs on desktops, tablets and phones. Before machines report automatically, run an order by hand there, and learn which records each action writes. It's also your fallback whenever a machine connection is down.",
            world="It looks like an operator screen you'd build in any HMI, with one difference: every button press is a recorded transaction against a work order, not a tag write.",
            reflect=["Which of the control panel's actions would your operators use every shift, and which would you hide?",
                     "What would a supervisor want on the line board that isn't there yet?"]),
    5: dict(situation="When every machine follows the same standard, the MES needs no machine-specific logic, and adding Machine 4 becomes configuration instead of code.",
            world="If you've used UDTs in Ignition or tag templates in Kepware, the line standard is the same idea, applied across every machine on the line.",
            reflect=["What in the standard would be hardest to get your controls team or machine builders to adopt? How would you make the case?",
                     "Why does the course dispatch orders only to M2, the constraint, and keep the other machines' units on their edge records?"]),
    6: dict(situation="Every plant has a Machine 3: a ControlLogix programmed years ago for the HMI, with an integer state, the OEM's own alarm numbers and no tags for the MES. The MES shouldn't have to know.",
            world="You've probably handled machines like this with expression tags or gateway scripts. The difference here is where the mapping lives: at the edge, once, in front of a standard the MES already understands.",
            reflect=["Which brownfield gaps could only be fixed in the PLC, and which could you map around?",
                     "How would you know if the mapping drifted after a PLC program change?"]),
    "6b": dict(situation="Machine 3 isn't the only thing on the line that ignores the standard. The checkweigher at the end of the line came from a vendor with its own tag names. It has no state, no mode and no fault code: only its own counters, its weights and a belt.",
               world="Vendor skids with their own tag lists are the daily diet of anyone who's set up Kepware or Ignition tags on a mixed line. Here the skid gets mapped once, at the edge, onto the same standard signals.",
               reflect=["What can't you know about M4 because it has no fault code, and who would you ask to add one?",
                        "Inferring state from belt speed works here. Where would it give you the wrong answer?"]),
    7: dict(situation="Operators shouldn't have to tell the MES that a machine stopped. The machine already knows. People should only add what the machine can't know: why.",
            world="If you've used Sepasoft OEE or similar downtime tracking, the pattern is familiar: machine state opens and closes the stop, and people add the reason. In MES Core each state change is a history record, and a fault code picks the state.",
            reflect=["Which stop reasons at your plant could come from the machine, and which can only come from a person?"]),
    8: dict(situation="OEE is only useful if everyone trusts the number. That means it's calculated one way, in one place, with rules anyone can read.",
            world="You've probably seen OEE calculated in several places and several ways. Here the rules live in one flow, and the results are records you can query like any other.",
            reflect=["Where did your hand calculation differ from the flow, and which one was right?",
                     "Which OEE rules would your plant argue about, such as planned downtime or ideal cycle time?"]),
    9: dict(situation="Orders start in ERP and completions have to get back to it. If this link breaks, planners and finance stop trusting the MES.",
            world="It's the same job as a gateway timer script calling an ERP web service, built as a flow with a mapping, logs and checks you can see.",
            reflect=["What should happen to an order that changes in ERP after it's released to the floor?",
                     "How would you find out that the completion post had been failing for a day?"]),
    10: dict(situation="Operators, supervisors and engineers need different things, and the MES should make the right thing easy and the wrong thing impossible.",
             world="It's similar to user roles and security levels in your SCADA platform, applied to screens, data models and the changes each role can make.",
             reflect=["Which permission would your quality team want that nobody here has?"]),
    12: dict(situation="An andon call is one of the first features a plant asks for after go-live. Operators call for help with one button on the station they already use; supervisors and responders work the calls from an andon board. You add both on top of MES Core, in your own module, so Core can still be upgraded. Then you decide where else your own plant would extend Core.",
             world="Andon at your plant might be a stack light and a phone list. Here it's a record with response and resolution times, a light the MES drives, and a notification to the right people.",
             reflect=["What would you measure from andon response times after a month, and who would act on it?",
                      "What made it possible to add this feature without editing Core?",
                      "After an update of the course package, how would you find out whether your substitute misses something the new panel has?",
                      "Which row of your fit-gap worksheet would you build first?"]),
    "12b": dict(situation="Scrap is easy to count and hard to explain. A Pareto shows which reasons matter most, and how much scrap has no reason at all.",
                world="It's the first chart most continuous improvement teams ask for. Here it's built from the same production history the control panel and the edge write.",
                reflect=["How much of your plant's scrap would land in Unassigned today?"]),
    "12c": dict(situation="A customer calls about finished lot FG-1208-01. Within the hour you need the order that made it, every material lot and supplier in it, who handled them, what quality found and what went wrong on the line. Then you need every other lot that used the same caps.",
                world="If you've built genealogy in Sepasoft Track and Trace or in SQL tables behind your SCADA, you know the hard part is the joins. Here the relations do that work, and you build the trace by following them.",
                reflect=["How long does a lot trace take at your plant today, and who has to run it?",
                         "Which link in this chain is missing at your plant: lot scans at the machine, operator sign-in, or quality results?"]),
}

PREAMBLE = """You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it."""


def lab_nn(n):
    """Lab file number: 1 -> 01, 6b -> 06b, 12b -> 12b."""
    n = str(n)
    digits = n.rstrip("abcdefghijklmnopqrstuvwxyz")
    return digits.zfill(2) + n[len(digits):]


def session_label(s):
    """Session 3 -> "Session 3"; a phrase such as "Any time after Lab 2" stays as it is."""
    return f"Session {s}" if isinstance(s, int) else s


def file_lines(files):
    """One bullet per file. A plain path is set as code; an entry with its own backticks is printed as written."""
    return "\n".join(f"- {x}" if "`" in x else f"- `{x}`" for x in files)


def import_lines(files):
    """The files in solution/import/ for a lab's reference files, which Fuuz's designers can load."""
    out = []
    for pattern in files:
        for path in sorted(glob.glob(os.path.join(OUT, pattern.strip("`").split("` ")[0]))):
            path = path.replace(os.sep, "/")
            name = os.path.basename(path)[:-len(".json")]
            if "/flows/" in path:
                with open(path, encoding="utf-8") as fh:
                    out.append(f"- `solution/import/flows/{name}.json` for `{json.load(fh)['header']['name']}`")
            elif "/screens/" in path:
                out.append(f"- `solution/import/screens/{name}.json`")
            elif "/data-models/" in path:
                name = "LotTraceability" if "/traceability/" in path else name  # three models that deploy together
                out.append(f"- `solution/import/models/{name}.graphql`")
    return "\n".join(dict.fromkeys(out))


def lab_doc(l):
    f = FRAMING[l["n"]]
    files = file_lines(l["files"]) or "- This lab is configuration only, so there's no reference file."
    steps = "\n".join(f"{i}. {x}" for i, x in enumerate(l["steps"], 1))
    checks = "\n".join(f"- {c}" for c in l["checks"])
    reflect = "\n".join(f"- {q}" for q in f["reflect"])
    nn = lab_nn(l["n"])
    before = l["before"] + "\n\n" if l.get("before") else ""  # what to know before step 1
    stuck = l["stuck"] + "\n\n" if l.get("stuck") else ""    # a likely problem and its fix
    imports = import_lines(l["files"])
    if imports:
        imports = ("\n\nTo carry on from the reference build instead, load these files. The ones above don't import: "
                   "[how to load them](../../solution/import/README.md) takes a minute per file.\n\n" + imports)
    return f"""# Lab {l['n']}: {l['title']}

**{session_label(l['session'])} · {l['time']} · {l['blocks']}**

## The situation

{f['situation']}

**What you'll build:** {l['goal']}

> **From your world.** {f['world']}

## Start by hand

{l['by_hand']}

## Build it

{before}{steps}

## Check your work

**Checkpoint.** {l['checkpoint']}

Before you move on, confirm:

{checks}

## Reflect

{reflect}

## Stuck?

{stuck}Compare your work with the reference build:

{files}{imports}

The AI prompt for this lab is in [`prompts/lab-{nn}.md`](../../prompts/lab-{nn}.md).
"""


def prompt_doc(l):
    files = file_lines(l.get("prompt_files", l["files"])) or "- (none: describe your current configuration instead)"
    checks = "\n".join(f"- {c}" for c in l.get("prompt_checks", l["checks"]))
    return f"""# Prompt for Lab {l['n']}: {l['title']}

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

{files}

Then paste:

```text
{PREAMBLE}

Task: {l['prompt_task']}

Lab goal: {l['goal']}

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

{checks}
- Compare it with the reference artifact; differences should be ones you asked for.
"""


os.makedirs(os.path.join(OUT, "docs/labs"), exist_ok=True)
os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
for l in LABS:
    open(os.path.join(OUT, f"docs/labs/lab-{lab_nn(l['n'])}.md"), "w").write(lab_doc(l))
    open(os.path.join(OUT, f"prompts/lab-{lab_nn(l['n'])}.md"), "w").write(prompt_doc(l))
print("ok", len(LABS))
