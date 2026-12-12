"""Generate lab guides and LLM prompts for the course."""
import os, sys

OUT = sys.argv[1]

LAB_12C = dict(n="12c", session="Any time after Lab 2", title="Optional: Lot traceability", time="45 min (optional), on your own",
         goal="Trace a finished lot back to its order, material lots, suppliers, operators, quality checks and machine stops, and a material lot forward to everything it went into, each with one query.",
         blocks="Data Models, GraphQL, MES Core",
         by_hand="Add the `consumptions` one-to-many relation to `MaterialLot` yourself and publish the new version. Then open the GraphQL explorer and watch autocomplete offer it inside `materialLot {`.",
         steps=["Find what MES Core already records for a lot: the `WorkOrder`, its `QualityReport` with `qualityChecks` against each `QualitySpecification`, and the workunit's `workunitStateHistories`. Purchased materials are Core `Product` records in category MATERIAL.",
                "Create `MaterialLot`, `ProductionLot` and `MaterialConsumption` in module `mesDevCourseTrace`. Relate them to Core's `Product`, `WorkOrder`, `QualityReport` and `Workunit`, and give `MaterialLot` and `ProductionLot` the one-to-many `consumptions` relation. Core's models stay as they are: every link lives in your models.",
                "Load `starter/traceability-seed.json` (`python tools/install.py --traceability --seed`, or key by key in the order the file gives).",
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
                "Create the `MES Developer Course` module group and the `mesDevCourse` module that will hold your work (`solution/setup/` has the records if you'd rather load them).",
                "Create `EdgeMachine`: one record per workunit the edge reports for, with `workunitId` + `workunit` related to Core's `Workunit`, `edgePath`, `integrationProfile` (STANDARD or MAPPED), the JSON fields `edgeState` and `mapperState`, and `unloadedGoodCount` / `unloadedRejectCount`. Add unique indexes on `workunitId` and `edgePath`.",
                "Create `OeeShiftResult`, related to Core's `Workunit` and to the platform `Schedule` (a shift), with a unique index on workunit, schedule and shift date.",
                "Add the four `EdgeMachine` records from `starter/seed-data.json` (M3 and M4 are MAPPED), by hand or with `python tools/install.py --seed`."],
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
                "Create a Planned work order, change its `workOrderStatusId`, then upsert an `OeeShiftResult` by `id`.",
                "Total good and scrap `productionHistory` per workunit for today."],
         checkpoint="CP2: saved queries for open orders and today's totals return data.",
         files=["solution/flows/system/mesDevCourseSysOeeShiftRollup.json (query examples)"],
         prompt_task="Write the GraphQL query or mutation and its variables for the request below.",
         checks=["It runs in the explorer without schema errors.", "Filters use `_eq`, `_in`, `_gte` and relation filters rather than client-side filtering."]),
    dict(n=3, session=2, title="Work order screens", time="90 min, live",
         goal="A planner can find, create and release work orders to the line.",
         blocks="Screens, Screen flows",
         by_hand="Build the work order table and its filter form in the screen designer.",
         steps=["Build `WorkOrderList`: filter form (status, product, ERP order), table bound to Core's `WorkOrder` with `dataPath: edges` and the status colored, Search, New and Release buttons, and an Open icon on each row (an action column whose navigation reads `$$.rowData.id`).",
                "Build `WorkOrderDetail`: a form bound by `$metadata.urlParameters.id`, number, product and quantity inputs, a Save button that upserts a Planned order, Core's production history for the order underneath, and planned, good, scrap and percent-complete tiles above it, totaled by a `$query` on page load into Screen context.",
                "Build the Screen flow `Screen 01 - Release Work Orders` and wire it to the Release button. In MES Core an order runs through an operation (`WorkOrderProcess`) dispatched to a workunit (`WorkOrderProcessDistribution`): the flow creates one of each, on the line's constraint workunit M2, and marks the order Released."],
         checkpoint="CP3: create an order, release it from the list, and find its Released dispatch on M2 in Core's control panel.",
         files=["solution/screens/WorkOrderList.json", "solution/screens/WorkOrderDetail.json",
                "solution/flows/screen/mesDevCourseScreenReleaseOrders.json"],
         prompt_task="Generate the screen JSON (Craft.js flat node map) for the screen described below.",
         checks=["Every input and column has `dataPath` and `label`.", "Tables use `query.dataPath: \"edges\"`; forms use `\"edges[0]\"`.",
                 "Releasing the same order twice doesn't create a second dispatch."]),
    dict(n=4, session=2, title="Running the line on MES Core", time="90 min: run an order live, build the line board on your own",
         goal="Run an order by hand in MES Core's control panel, then build a line board that shows what Core recorded.",
         blocks="MES Core screens, Screens",
         by_hand="In Core's workunit control panel for M2, load the order you released in Lab 3, change M2's state to a downtime state and back, and report 3 scrap with a reason. Write down which Core records changed after each action.",
         steps=["Check your notes in the GraphQL explorer: `productionSetupOutput` (the loaded order), `workunitStateHistory` and `productionHistory`.",
                "Build `LineBoard` for a line passed as `/mesDevCourse/line/LINE1`: one tile per machine colored by its current state (a Cards element whose container style reads `$card.data.currentStateHistory.state.color`), with the mode and how long it has been in that state, the orders loaded on machines with good and scrap, the `EdgeMachine` links, and the line's latest state history.",
                "Turn on live data on the tables, then change a state in Core's control panel and watch the board follow."],
         checkpoint="CP4: with an order loaded on M2, a state change and a scrap report in Core's control panel show up on your line board without a reload.",
         files=["solution/screens/LineBoard.json"],
         prompt_task="Generate the screen JSON for the read-only line board described below, using MES Core's models.",
         checks=["The board only reads: every change goes through Core's control panel or Core's flows.",
                 "Nested columns such as `currentStateHistory.state.name` show values, not blanks."]),
    dict(n=5, session=3, title="Golden standard line", time="75 min, live",
         goal="Machines 1 and 2 follow the line standard and feed MES Core with no machine-specific logic.",
         blocks="Edge Gateway, Edge flows, System flows, Document flows",
         by_hand="Fill in `standard/tag-template.csv` for Machine 2 before touching the gateway.",
         steps=["Start `simulators/line_sim.py` for M1 and M2. In the Edge Gateway, add OPC UA devices for M1 and M2 and an MQTT device for the vision station.",
                "Create the `mes.standardSignal` topic, and give your gateway's user access to the `mesDevCourse` module and that topic so Edge flows can publish.",
                "Name each M1 and M2 subscription with the tag's standard path, such as `demo.plant1.line1.m2.Count.Good`. An event carries only that subscription id, at the end of its topic, and the value as a string. A running gateway picks up new subscriptions after a restart, or after you remove the device from it and add it back. On the gateway, a Device Subscription node listens to exactly one subscription, so give an Edge flow one node per subscription, all wired to the same next node, and select a subscription in each (a node with none selected never fires). Then assign the flow to your gateway: an Edge flow that isn't assigned to a gateway never runs. `tools/install.py --gateway <gateway id>` does both for the reference flows.",
                "Build `Edge 01 - Standard Signal Normalizer`: device subscription, a JSONata transform that turns the subscription id into a standard signal, and a Mutate node that publishes it to `mes.standardSignal` with the `publishMessages` mutation. On the gateway the Publish node can't find application topics, so Edge flows publish through the API.",
                "Build `System 02 - Standard Signal Handler` in the cloud: a topic source (the signal arrives in `value`), a lock per machine, the `EdgeMachine` and loaded-order queries, a JSONata decision, and an Execute Flow node that calls MES Core's `productionFunctions` flow with `PRODUCE`. Start with the count branch only.",
                "Link M1 and M2 to the line's OPC UA device with a primary `WorkunitDevice` record each, and build `Document 01 - Order Download Handshake` on `ProductionSetupOutput` creates. Device functions come with the driver: write the order tags and `Mes.OrderReq` with the OPC UA driver's `opcuaWrite` function, an array of `{ nodeId, value, dataType }`."],
         checkpoint="CP5: load an order on M2 in Core's control panel and watch its good count climb, while M1's units collect on its EdgeMachine record and the order context lands in M2.",
         files=["standard/line-integration-standard.md", "solution/flows/edge/mesDevCourseEdgeStandardNormalizer.json",
                "solution/flows/system/mesDevCourseSysStandardSignalHandler.json",
                "solution/flows/document/mesDevCourseDocOrderDownload.json", "simulators/README.md"],
         prompt_task="Write the flow described below, using the standard signal envelope from the attached normalizer and MES Core's productionFunctions payload from the attached handler.",
         checks=["Counts go to the order loaded on the workunit, through Core's flow, never by writing `ProductionHistory` directly.",
                 "A counter rollover produces a small positive delta, not a negative one.",
                 "Units counted with no order loaded aren't lost."]),
    dict(n=6, session=4, title="Brownfield mapping", time="75 min: score the gaps on your own after Session 3, then map them live",
         goal="Machine 3 has none of the standard. Map it at the edge so the MES can't tell the difference.",
         blocks="Edge flows, JSONata",
         by_hand="Run `standard/brownfield-gap-checklist.md` against Machine 3 and score each row before writing code.",
         steps=["Install the Fuuz ControlLogix simulator and its package (see `simulators/README.md`), then add the `Line_RejectCount`, `Line_FaultCode` and `HMI_Mode` subscriptions to `simsLogixL83e` and restart the gateway so it picks them up. Edge 02 gets one Device Subscription node per tag, all wired to the same Set Context node, and is assigned to your gateway.",
                "Build `Edge 02 - Brownfield Mapper`: keep the raw event, lock, read M3's `EdgeMachine.mapperState`, then in one JSONata transform translate the integer state and the OEM alarm numbers to the standard, and publish standard signals.",
                "From the simulator's page, run the infeed jam and major fault scenarios, press the e-stop alarm, and write 0 to `Line.GoodCount`; confirm the states and counts in MES Core stay right."],
         checkpoint="CP6: M3's state history in Core shows Running, fault states picked by plant fault code, and ESTOP, with correct counts and no change to System 02.",
         files=["solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json", "standard/brownfield-gap-checklist.md", "simulators/README.md"],
         prompt_task="Write the JSONata mapping expression that turns the legacy signals below into golden standard signals.",
         checks=["Right after a deploy, M3 shows no state until `Line_State` reports, rather than a made-up STOPPED.", "An e-stop shows as ABORTED whatever Line.State says, and warnings like label low don't stop the clock.", "No change was needed in System 02 or any MES flow."]),
    dict(n="6b", session=4, title="Stretch: a vendor skid on MQTT", time="45 min (optional), on your own",
         goal="Map a vendor checkweigher that publishes its own MQTT JSON, with no timestamps and its alarms packed as bits in one word.",
         blocks="Edge flows, JSONata, MQTT",
         by_hand="Score rows 4 and 9 of `standard/brownfield-gap-checklist.md` for the checkweigher, then write down which alarm should win when two bits are set at once.",
         steps=["Start `simulators/checkweigher_sim.py` against the lab broker. Workunit M4 and its MAPPED `EdgeMachine` record are already in the seed.",
                "Add an MQTT client device on that broker with one subscription to `vendor/cw01/#`, payload encoding json, and restart the gateway so it picks it up. Use one subscription per topic: when two subscriptions match the same topic, only the first gets the message.",
                "Build `Edge 03 - Vendor Checkweigher Mapper`, select that subscription in its Device Subscription node (a node with none selected never fires), and assign the flow to your gateway. Read the payload from `value.parsedValue`, stamp it with the gateway's time, map `cnt_ok` and `cnt_rej` to the standard counters and `st` to the state, and publish to `mes.standardSignal`.",
                "Decode the alarm word `aw` in priority order: skid e-stop, load cell fault, belt jam, reject flap air. JSONata has no bitwise operators: bit b of a word is `$floor(aw / $power(2, b)) % 2`.",
                "Stop and restart the checkweigher simulator. Its counters start again from zero; confirm M4's counts keep adding up."],
         checkpoint="Optional: M4 reports counts, stops and the right fault state when two alarm bits are set, with no change to System 02.",
         files=["solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json", "simulators/checkweigher_sim.py",
                "standard/brownfield-gap-checklist.md"],
         prompt_task="Write the JSONata mapping expression for the device described below, publishing golden standard signals.",
         checks=["With two alarm bits set, the higher-priority fault wins.", "Every M4 signal carries the gateway's time, since the vendor payload has none.",
                 "A checkweigher restart doesn't produce a negative or huge count."]),
    dict(n=7, session=4, title="Downtime from the machine", time="75 min: live, then the open-downtime report on your own",
         goal="Machine states and fault codes drive MES Core's state history, and operators only add what the machine can't tell them.",
         blocks="System flows, MES Core state lists",
         by_hand="Write a table on paper: each golden standard state and fault code on Line 1, the Core `State` it should become, and whether an operator should add a note.",
         steps=["Compare your table with the `plcCode` values on the `LINE1-PRODUCTION` state list. Change one, or add a state for a fault the plant cares about.",
                "Add the state branch to System 02: a STATE signal, with the machine's last fault code, picks a Core state on the workunit's list for its mode, and an Execute Flow node calls Core's `workunitFunctions` flow with `STATE_CHANGE`.",
                "Raise a jam on M2 from the simulator. Watch the state change on your line board, then add a note to the stop in Core's control panel."],
         checkpoint="CP7: a simulated fault puts M2 in the state its fault code maps to, recovery puts it back to Running, and both show in Core's state history with the shift they fell in.",
         files=["solution/flows/system/mesDevCourseSysStandardSignalHandler.json", "starter/seed-data.json"],
         prompt_task="Write the JSONata that turns a golden standard STATE signal and fault code into a MES Core STATE_CHANGE request, using the state list described below.",
         checks=["A state that isn't on the workunit's list for its mode falls back to STOPPED instead of being refused.",
                 "A repeated STATE signal with no change doesn't create another history record."]),
    dict(n=8, session=5, title="OEE rollup and dashboard", time="90 min: live, then the dashboard on your own",
         goal="OEE per machine per shift, computed the same way every time from MES Core's histories.",
         blocks="System flows, Aggregations, Screens",
         by_hand="Compute availability, performance and quality for one shift with a calculator from Core's state and production history, then compare with the flow.",
         steps=["Build `System 01 - OEE Shift Rollup` on an hourly schedule: find Plant 1's shifts that just ended from their schedule rules, read `workunitStateHistory` and `productionHistory` for the window, and compute OEE by state category.",
                "Upsert results with a deterministic id so reruns overwrite.",
                "Build `OeeDashboard`: OEE, availability, performance and quality as ring gauges, a 14-day trend against the 85% world-class line, and a filterable results table. The gauges come from `Screen 02 - OEE Today`, a System flow: the Refresh button's transformation calls `$executeFlow(\"mesDevCourseScreenOeeToday\", { \"variables\": {} })`, which returns the flow's response, reads the trend with `$query`, and keeps both in Screen context with `fn.setContextValue`. The gauges and the trend are SVG drawn by a JSONata style transform on a container, so they redraw whenever that context changes. The page load presses the button."],
         checkpoint="CP8: the dashboard shows OEE for the last completed shift.",
         files=["solution/flows/system/mesDevCourseSysOeeShiftRollup.json", "solution/screens/OeeDashboard.json"],
         prompt_task="Write the OEE calculation described below.", checks=["Planned downtime reduces planned production time, not availability.", "A state that began before the shift is clipped to the shift window."]),
    dict(n=9, session=5, title="ERP integration", time="60 min: demonstrated live, built on your own",
         goal="Orders come from the ERP; completions go back.",
         blocks="Integration, Data Mapping",
         by_hand="Write the field mapping from ERP order to MES Core's `WorkOrder` yourself.",
         steps=["Run `mock-erp/server.py` and create an HTTP connection named `MockERP`.",
                "Build `Integration 01 - ERP Work Order Pull` on a 5 minute schedule. New orders arrive Planned, with the ERP order number in `externalId`.",
                "Build `Integration 02 - ERP Completion Post` on `WorkOrder` updates: when an ERP order is completed in Core, total its production history and post it."],
         checkpoint="CP9: three ERP orders appear as Planned; completing one in Core posts its good and scrap back to the mock ERP.",
         files=["solution/flows/integration/*.json", "mock-erp/"],
         prompt_task="Write the Integration flow described below.", checks=["Running the pull twice doesn't create duplicates.", "A failed post doesn't mark the order synced."]),
    dict(n=10, session=5, title="Roles and access control", time="45 min, live",
         goal="Operators, supervisors and engineers each see and do only their part.",
         blocks="Access Control, Roles",
         by_hand="All of it: this lab is configuration, not code.",
         steps=["Create Operator, Supervisor and Engineer roles.",
                "Operator: MES Core's control panel, including its andon call button. Supervisor: work orders, the line board, OEE and the andon board. Engineer: everything plus setup models.",
                "Sign in as each role and check menus and mutations."],
         checkpoint="CP10: an operator can't open the work order list or edit state lists.",
         files=[], prompt_task="Review the role design described below for gaps.", checks=["Every screen and model has an owning role."]),
    dict(n=12, session=6, title="Extend MES Core and ship: andon call", time="90 min, live",
         goal="Add a common MES feature on top of MES Core without touching Core's own objects, package it, and decide where else your plant would extend Core.",
         blocks="Data Models, Screen flows, Document flows, Edge Gateway, Screens, Packages",
         by_hand="Create the `AndonCall` model in your own module, including its update trigger that stamps response and resolution times. Then fill in the first three rows of `docs/labs/fit-gap-worksheet.md` for your own plant.",
         steps=["Create the `mesDevCourseAndon` module and the `andonCallNumber` sequence (type `Int`). Create `AndonCall` in that module, related to MES Core's `Workunit` (a machine or station) and `AndonReason` (the kind of help). Give each Core andon reason its priority, light color, responders and response target in `customData`: the seed has them, so put your own email in.",
                "Build `Core Ext 01 - Andon Call Actions` (raise, acknowledge, resolve, and no duplicate pages).",
                "Drive the stack light with the OPC UA driver's `opcuaWrite` function on `Mes.AndonLight`. Core's `WorkunitDevice` already links each workunit to its device, so no model gains a field. Then build `Core Ext 02 - Andon Light And Notify`: the highest-priority open call sets the light, and new calls email responders.",
                "Build the `AndonCallButton` widget screen: help needed, an optional comment and one large Call for help button, with this workunit's open calls underneath so the operator sees when help is on the way. The widget reads the workunit from `$metadata.urlParameters.workunitId` and passes `$metadata.user.id` to the flow as the person raising the call.",
                "Add it to MES Core's workunit control panel with a Screen Widget whose `screenParams` is `{ \"workunitId\": $metadata.urlParameters.id }`. That one element is the only place the add-on touches an existing screen.",
                "Build the `AndonBoard` screen for supervisors and responders: counts of calls waiting, answered and past their response target, then every open call as a card edged in its light color, oldest first, with Acknowledge and Resolve on the card. Resolve asks what was done in a form step before it calls the flow.",
                "Package the module and install it in QA.",
                "Finish the fit-gap worksheet: for each area of your plant, adopt Core as is, extend it the way you just did, or build your own, and why."],
         checkpoint="CP12: pressing Call for help on M2's workunit control panel for a maintenance call turns its light RED and emails you; acknowledging it on the andon board makes it flash and shows Acknowledged on the control panel; resolving turns it off and records response and resolution times. The package installs cleanly in QA, and your fit-gap worksheet has a decision and reason on every row.",
         files=["solution/core-extension/data-models/AndonCall.json", "solution/setup/Sequence.json",
                "solution/core-extension/flows/mesDevCourseCoreAndonActions.json",
                "solution/core-extension/flows/mesDevCourseCoreAndonLight.json",
                "solution/core-extension/screens/AndonCallButton.json",
                "solution/core-extension/screens/AndonBoard.json", "docs/labs/fit-gap-worksheet.md"],
         prompt_task="Adapt the attached andon artifacts to the MES Core model and field names I paste below.",
         checks=["No Core model or flow was edited, and the control panel gained only the one Screen Widget.", "A second press of the same call doesn't page twice.",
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
         checkpoint="Optional: the Pareto shows Unassigned scrap next to operator-reported reasons.",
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
    4: dict(situation="MES Core already gives operators a control panel to load orders, change states and report scrap. Before machines report automatically, run an order by hand there, and learn which records each action writes. It's also your fallback whenever a machine connection is down.",
            world="It looks like an operator screen you'd build in any HMI, with one difference: every button press is a recorded transaction against a work order, not a tag write.",
            reflect=["Which of Core's control panel actions would your operators use every shift, and which would you hide?",
                     "What would a supervisor want on the line board that isn't there yet?"]),
    5: dict(situation="When every machine follows the same standard, the MES needs no machine-specific logic, and adding Machine 4 becomes configuration instead of code.",
            world="If you've used UDTs in Ignition or tag templates in Kepware, the line standard is the same idea, applied across every machine and both transports.",
            reflect=["What in the standard would be hardest to get your controls team or machine builders to adopt? How would you make the case?",
                     "Why does the course dispatch orders only to M2, the constraint, and keep the other machines' units on their edge records?"]),
    6: dict(situation="Every plant has a Machine 3: a ControlLogix programmed years ago for the HMI, with an integer state, the OEM's own alarm numbers and no tags for the MES. The MES shouldn't have to know.",
            world="You've probably handled machines like this with expression tags or gateway scripts. The difference here is where the mapping lives: at the edge, once, in front of a standard the MES already understands.",
            reflect=["Which brownfield gaps could only be fixed in the PLC, and which could you map around?",
                     "How would you know if the mapping drifted after a PLC program change?"]),
    "6b": dict(situation="Machine 3 isn't the only thing on the line that ignores the standard. The checkweigher at the end of the line came from a vendor that publishes its own JSON over MQTT, with no timestamps and its alarms packed as bits in one word.",
               world="Bit-packed alarm words and vendor MQTT payloads are the daily diet of anyone who's set up Kepware or Ignition tags on a mixed line. Here both get mapped once, at the edge, onto the same standard signals.",
               reflect=["Why does a bit word need a priority order when M3's AlarmCode didn't?",
                        "What does stamping with gateway time cost you, and when would that matter?"]),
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
                      "Which row of your fit-gap worksheet would you build first?"]),
    "12b": dict(situation="Scrap is easy to count and hard to explain. A Pareto shows which reasons matter most, and how much scrap has no reason at all.",
                world="It's the first chart most continuous improvement teams ask for. Here it's built from the same production history MES Core's control panel and the edge write.",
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


def lab_doc(l):
    f = FRAMING[l["n"]]
    files = "\n".join(f"- `{x}`" for x in l["files"]) or "- This lab is configuration only, so there's no reference file."
    steps = "\n".join(f"{i}. {x}" for i, x in enumerate(l["steps"], 1))
    checks = "\n".join(f"- {c}" for c in l["checks"])
    reflect = "\n".join(f"- {q}" for q in f["reflect"])
    nn = lab_nn(l["n"])
    return f"""# Lab {l['n']}: {l['title']}

**{session_label(l['session'])} · {l['time']} · {l['blocks']}**

## The situation

{f['situation']}

**What you'll build:** {l['goal']}

> **From your world.** {f['world']}

## Start by hand

{l['by_hand']}

## Build it

{steps}

## Check your work

**Checkpoint.** {l['checkpoint']}

Before you move on, confirm:

{checks}

## Reflect

{reflect}

## Stuck?

Compare your work with the reference build, or import it and carry on:

{files}

The AI prompt for this lab is in [`prompts/lab-{nn}.md`](../../prompts/lab-{nn}.md).
"""


def prompt_doc(l):
    files = "\n".join(f"- `{f}`" for f in l["files"]) or "- (none: describe your current configuration instead)"
    checks = "\n".join(f"- {c}" for c in l["checks"])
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
