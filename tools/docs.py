"""Generate lab guides and LLM prompts for the course."""
import os, sys

OUT = sys.argv[1]

LABS = [
    dict(n=1, day=1, title="Plant and execution data models", time="90 min",
         goal="Model Line 1 the way ISA-95 sees it, then add the execution records the MES writes.",
         blocks="Data Models",
         by_hand="Create `Site`, `Area` and `WorkCenter` yourself in the data model designer, including the `siteId`/`site` relation pair and the unique `code` index.",
         steps=["Create the `MES Developer Course` module group and the `mesDevCourse` module that will hold your work (`solution/setup/` has the records if you'd rather load them).",
                "Create the setup models `Site`, `Area`, `WorkCenter`, `Shift`, `ReasonCode` and the master model `Product`.",
                "Add the relation pairs (`areaId` + `area`, and so on) and choose a deletion behavior for each.",
                "Create the transactional models `WorkOrder`, `ProductionRecord`, `MachineStateEvent`, `DowntimeEvent` and `OeeShiftResult`.",
                "Create the `workOrderNumber` sequence (type `Int`), use it on `WorkOrder.number` keyed by `siteId`, and add the `WorkOrder` update trigger that stamps `actualStart` and `actualEnd`.",
                "Load `starter/seed-data.json`."],
         checkpoint="CP1: all 11 models exist and the seed data loads with no errors.",
         files=["solution/data-models/*.json", "starter/seed-data.json"],
         prompt_task="Write the ModelDefinition for one model at a time, matching the conventions in the attached examples.",
         checks=["The model saves and shows up in the GraphQL explorer.",
                 "Every relation has both an `...Id` field and a relation field.",
                 "Sequence fields are excluded from create and update mutations."]),
    dict(n=2, day=1, title="GraphQL for MES", time="60 min",
         goal="Read and write MES data through the generated API before any screen exists.",
         blocks="GraphQL API",
         by_hand="Write the open-orders query by hand in the GraphQL explorer.",
         steps=["Query released and running orders for Line 1 with product and line names, newest first.",
                "Page through production records with `first` and `after`.",
                "Create a work order, update its status, then upsert an `OeeShiftResult` by `id`.",
                "Aggregate good and scrap counts per work center for today."],
         checkpoint="CP2: saved queries for open orders and today's totals return data.",
         files=["solution/flows/system/mesDevCourseSysOeeShiftRollup.json (query examples)"],
         prompt_task="Write the GraphQL query or mutation and its variables for the request below.",
         checks=["It runs in the explorer without schema errors.", "Filters use `_eq`, `_in`, `_gte` rather than client-side filtering."]),
    dict(n=3, day=1, title="Work order screens", time="90 min",
         goal="A planner can find, create and release work orders.",
         blocks="Screens, Screen flows",
         by_hand="Build the work order table and its filter form in the screen designer.",
         steps=["Build `WorkOrderList`: filter form, table bound to `WorkOrder` with `dataPath: edges`, Search, Open, New and Release buttons.",
                "Build `WorkOrderDetail`: a form bound by `$metadata.urlParameters.id`, product and line selects, a Save button, and the production records table.",
                "Build the Screen flow `Screen 02 - Release Work Orders` and wire it to the Release button."],
         checkpoint="CP3: create an order, release it from the list, and see the status change.",
         files=["solution/screens/WorkOrderList.json", "solution/screens/WorkOrderDetail.json",
                "solution/flows/screen/mesDevCourseScreenReleaseOrders.json"],
         prompt_task="Generate the screen JSON (Craft.js flat node map) for the screen described below.",
         checks=["Every input and column has `dataPath` and `label`.", "Tables use `query.dataPath: \"edges\"`; forms use `\"edges[0]\"`.",
                 "Child elements set `query: { fields: [] }` when the parent already loads the field."]),
    dict(n=4, day=1, title="Operator station", time="90 min",
         goal="An operator can run an order by hand: start, pause, complete and report scrap.",
         blocks="Screens, Screen flows, JSONata",
         by_hand="Write the `Route Action` switch and the Start branch of the Screen flow yourself.",
         steps=["Build `OperatorStation` for a line passed as `?line=LINE1`: current order header, big counters, progress bar.",
                "Build `Screen 01 - Operator Station Actions` with request, setContext, switch and one mutate per action.",
                "Add the manual scrap form and its flow button."],
         checkpoint="CP4: start an order, report 3 scrap, complete it.",
         files=["solution/screens/OperatorStation.json", "solution/flows/screen/mesDevCourseScreenOperatorActions.json"],
         prompt_task="Write the Screen flow (nodes and connections) for the operator actions described below.",
         checks=["Every switch branch ends in a terminal node.", "The Complete branch asks for confirmation."]),
    dict(n=5, day=2, title="Golden standard line", time="75 min",
         goal="Machines 1 and 2 follow the line standard and feed the MES with no machine-specific logic.",
         blocks="Edge Gateway, Edge flows, Document flows",
         by_hand="Fill in `standard/tag-template.csv` for Machine 2 before touching the gateway.",
         steps=["Start `simulators/line_sim.py` for M1 and M2. In the Edge Gateway, add OPC UA devices for M1 and M2 and an MQTT device for the vision station.",
                "Create the `mes.standardSignal` topic, and give your gateway's user access to the `mesDevCourse` module and that topic so Edge flows can query, write and publish.",
                "Name each M1 and M2 subscription with the tag's standard path, such as `demo.plant1.line1.m2.Count.Good`. An event carries only that subscription id, at the end of its topic, and the value as a string. A running gateway picks up new subscriptions after a restart, or after you remove the device from it and add it back.",
                "Build `Edge 01 - Standard Signal Normalizer`: device subscription, a JSONata transform that turns the subscription id into a standard signal, publish to `mes.standardSignal`.",
                "Build `Edge 03 - Standard Signal Handler`: topic, lock, query, decide in JSONata, write. Start with the COUNT branch only.",
                "Add the `writeOrderContext` device function to M2 and build `Document 02 - Order Download Handshake`."],
         checkpoint="CP5: start an order on the operator station and watch good counts climb and the order context land in M2.",
         files=["standard/line-integration-standard.md", "solution/flows/edge/mesDevCourseEdgeStandardNormalizer.json",
                "solution/flows/edge/mesDevCourseEdgeStandardSignalHandler.json",
                "solution/flows/document/mesDevCourseDocOrderDownload.json", "simulators/README.md"],
         prompt_task="Write the Edge flow described below, using the standard signal envelope from the attached normalizer.",
         checks=["Only the constraint machine's counts update the work order.", "A counter rollover produces a small positive delta, not a negative one."]),
    dict(n=6, day=2, title="Brownfield mapping", time="75 min",
         goal="Machine 3 has none of the standard. Map it at the edge so the MES can't tell the difference.",
         blocks="Edge flows, JSONata",
         by_hand="Run `standard/brownfield-gap-checklist.md` against Machine 3 and score each row before writing code.",
         steps=["Install the Fuuz ControlLogix simulator and its package (see `simulators/README.md`), then add the `Line_RejectCount`, `Line_FaultCode` and `HMI_Mode` subscriptions to `simsLogixL83e` and restart the gateway so it picks them up.",
                "Build `Edge 02 - Brownfield Mapper`: keep the raw event, lock, read `mapperState`, then in one JSONata transform translate the integer state and the OEM alarm numbers to the standard, publish standard signals. Add the `ESTOP` and `PLCFAULT` reason codes from `starter/seed-data.json` if you loaded it before this lab.",
                "From the simulator's page, run the infeed jam and major fault scenarios, press the e-stop alarm, and write 0 to `Line.GoodCount`; confirm the states, reasons and deltas in the MES stay right."],
         checkpoint="CP6: M3 shows EXECUTE/HELD states, fault-mapped reasons and correct counts with no change to Edge 03.",
         files=["solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json", "standard/brownfield-gap-checklist.md", "simulators/README.md"],
         prompt_task="Write the JSONata mapping expression that turns the legacy signals below into golden standard signals.",
         checks=["Right after a deploy, M3 shows no state until `Line_State` reports, rather than a made-up STOPPED.", "An e-stop shows as ABORTED whatever Line.State says, and warnings like label low don't stop the clock.", "No change was needed in Edge 03 or any MES flow."]),
    dict(n="6b", day=2, title="Stretch: more brownfield mapping", time="45 min (optional)",
         goal="Map two more gaps every plant has: alarms packed as bits in a word, and a vendor skid that publishes its own MQTT JSON with no timestamps.",
         blocks="Edge flows, JSONata, MQTT",
         by_hand="Score rows 4 and 9 of `standard/brownfield-gap-checklist.md` for the Alarm word and the checkweigher before you map anything.",
         steps=["Part A, packed alarm word: replace M3's `AlarmCode` subscription with two on the `Alarm` word read as DINTs, with ids ending `Alarm_0` and `Alarm_1`, and restart the gateway. Extend the Edge 02 mapper to decode the bits in priority order (e-stop, major fault, guard door, motor overload, infeed jam, I/O fault, low air). JSONata has no bitwise operators: bit b of a word is `$floor(word / $power(2, b)) % 2`, and a word with bit 31 set arrives negative.",
                "From the simulator's page, raise the guard door alarm, then the e-stop with the guard door still open. The MES should show the guard door fault first, then ABORTED with the e-stop fault.",
                "Part B, vendor checkweigher: add work center M4 from `starter/seed-data.json`, start `simulators/checkweigher_sim.py` against the lab broker, and add an MQTT client device on that broker with one subscription to `vendor/cw01/#`.",
                "Build `Edge 04 - Vendor Checkweigher Mapper`: parse the vendor payload, stamp it with the gateway's time, map `cnt_ok` and `cnt_rej` to the standard counters, `st` to the state and the vendor alarm to the plant's fault table, and publish to `mes.standardSignal`.",
                "Stop and restart the checkweigher simulator. Its counters start again from zero; confirm M4's counts in the MES keep adding up."],
         checkpoint="Optional: the guard door and e-stop show in the right order from the bit word alone, and M4 reports counts, stops and faults with no change to Edge 03.",
         files=["solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json", "solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json",
                "simulators/checkweigher_sim.py", "standard/brownfield-gap-checklist.md"],
         prompt_task="Write the JSONata mapping expression for the device described below, publishing golden standard signals.",
         checks=["With two alarm bits set, the higher-priority fault wins.", "Every M4 signal carries the gateway's time, since the vendor payload has none.",
                 "A checkweigher restart doesn't produce a negative or huge count."]),
    dict(n=7, day=2, title="Downtime automation", time="75 min",
         goal="Downtime opens and closes itself, and operators only fill in what the machine can't tell them.",
         blocks="Document flows, Screens",
         by_hand="Write the decision logic (open, close, add reason, nothing) as a truth table on paper first.",
         steps=["Add the `MachineStateEvent` STATE branch to Edge 03 if you skipped it in Lab 5.",
                "Build `Document 01 - Downtime Tracker` on `MachineStateEvent` creates.",
                "Add the downtime table and reason form to the operator station."],
         checkpoint="CP7: a simulated fault opens a downtime event with the right reason; recovery closes it with a duration.",
         files=["solution/flows/document/mesDevCourseDocDowntimeTracker.json", "solution/screens/OperatorStation.json"],
         prompt_task="Write the Document flow described below.", checks=["Planned changeover downtime gets the CHANGEOVER reason.", "A second fault while down doesn't open a second event."]),
    dict(n=8, day=2, title="OEE rollup and dashboard", time="90 min",
         goal="OEE per machine per shift, computed the same way every time.",
         blocks="System flows, Aggregations, Screens",
         by_hand="Compute availability, performance and quality for one shift with a calculator from the records, then compare with the flow.",
         steps=["Build `System 01 - OEE Shift Rollup` on an hourly schedule.",
                "Upsert results with a deterministic id so reruns overwrite.",
                "Build `OeeDashboard`: today's tiles from a page load query and a filterable results table."],
         checkpoint="CP8: the dashboard shows OEE for the last completed shift.",
         files=["solution/flows/system/mesDevCourseSysOeeShiftRollup.json", "solution/screens/OeeDashboard.json"],
         prompt_task="Write the OEE calculation described below.", checks=["Planned downtime reduces planned production time, not availability.", "Downtime that started before the shift is clipped to the shift window."]),
    dict(n=9, day=3, title="ERP integration", time="60 min",
         goal="Orders come from the ERP; completions go back.",
         blocks="Integration, Data Mapping",
         by_hand="Write the field mapping from ERP order to `WorkOrder` yourself.",
         steps=["Run `mock-erp/server.py` and create an HTTP connection named `MockERP`.",
                "Build `Integration 01 - ERP Work Order Pull` on a 5 minute schedule.",
                "Build `Integration 02 - ERP Completion Post` on `WorkOrder` updates."],
         checkpoint="CP9: three ERP orders appear as RELEASED; completing one posts back to the mock ERP.",
         files=["solution/flows/integration/*.json", "mock-erp/"],
         prompt_task="Write the Integration flow described below.", checks=["Running the pull twice doesn't create duplicates.", "A failed post doesn't mark the order synced."]),
    dict(n=10, day=3, title="Roles and access control", time="45 min",
         goal="Operators, supervisors and engineers each see and do only their part.",
         blocks="Access Control, Roles",
         by_hand="All of it: this lab is configuration, not code.",
         steps=["Create Operator, Supervisor and Engineer roles.",
                "Operator: the operator station only, including its andon call button. Supervisor: work orders, OEE, downtime and the andon board. Engineer: everything plus setup models.",
                "Sign in as each role and check menus and mutations."],
         checkpoint="CP10: an operator can't open the work order list or edit reason codes.",
         files=[], prompt_task="Review the role design described below for gaps.", checks=["Every screen and model has an owning role."]),
    dict(n=11, day=3, title="Accelerator comparison", time="60 min",
         goal="Decide, for your own plant, where Fuuz MES Core saves you time and where your own build fits better.",
         blocks="Industry Accelerators",
         by_hand="The fit-gap worksheet is yours to fill in; the prompt only helps you compare.",
         steps=["Install MES Core in a separate environment.",
                "For each area you built (orders, production, downtime, OEE, edge), find Core's equivalent models, flows and screens.",
                "Fill in `docs/labs/fit-gap-worksheet.md`: adopt, extend or build, and why."],
         checkpoint="CP11: completed fit-gap worksheet.",
         files=["docs/labs/fit-gap-worksheet.md"],
         prompt_task="Compare the attached course model with the MES Core model list I paste below.",
         checks=["Each row has a decision and a reason tied to your plant."]),
    dict(n=12, day=3, title="Extend MES Core and ship: andon call", time="60 min",
         goal="Add a common MES feature on top of MES Core without touching Core's own objects, then package it.",
         blocks="Data Models, Screen flows, Document flows, Edge Gateway, Screens, Packages",
         by_hand="Create the `AndonType`, `AndonCall` and `AndonLight` models in your own module, including the `AndonCall` update trigger that stamps response and resolution times.",
         steps=["Create the `mesDevCourseAndon` module and the `andonCallNumber` sequence (type `Int`). Then create `AndonType`, `AndonCall` and `AndonLight` in that module, related to MES Core's `Workunit` (a machine or station). Load the `AndonType` rows from `starter/seed-data.json` with your own email.",
                "Build `Core Ext 01 - Andon Call Actions` (raise, acknowledge, resolve, and no duplicate pages).",
                "Define `setAndonLight` on the M1 and M2 devices and add an `AndonLight` record for each of those workunits with its device id. Your own model holds the mapping, so no Core model gains a field. Then build `Core Ext 02 - Andon Light And Notify`: the highest-priority open call sets the light, and new calls email responders.",
                "Build the `AndonCallButton` widget screen: help needed, an optional comment and one large Call for help button, with this workunit's open calls underneath so the operator sees when help is on the way. The widget reads the workunit from `$metadata.urlParameters.workunitId` and passes `$metadata.user.id` to the flow as the person raising the call.",
                "Add it to MES Core's workunit control panel with a Screen Widget whose `screenParams` is `{ \"workunitId\": $metadata.urlParameters.id }`. That one element is the only place the add-on touches an existing screen.",
                "Build the `AndonBoard` screen for supervisors and responders: every open call, oldest first, with Acknowledge and Resolve.",
                "Package the module and install it in QA."],
         checkpoint="CP12: pressing Call for help on M2's workunit control panel for a maintenance call turns its light RED and emails you; acknowledging it on the andon board makes it flash and shows Acknowledged on the control panel; resolving turns it off and records response and resolution times. The package installs cleanly in QA.",
         files=["solution/core-extension/data-models/AndonType.json", "solution/core-extension/data-models/AndonCall.json",
                "solution/core-extension/data-models/AndonLight.json", "solution/setup/Sequence.json",
                "solution/core-extension/flows/mesDevCourseCoreAndonActions.json",
                "solution/core-extension/flows/mesDevCourseCoreAndonLight.json",
                "solution/core-extension/screens/AndonCallButton.json",
                "solution/core-extension/screens/AndonBoard.json"],
         prompt_task="Adapt the attached andon artifacts to MES Core's model names, which I paste below.",
         checks=["No Core model or flow was edited, and the control panel gained only the one Screen Widget.", "A second press of the same call doesn't page twice.",
                 "A workunit with no `AndonLight` record (M3) still shows calls on the board without trying to write a light.",
                 "The package contains only your module."]),
    dict(n="12b", day=3, title="Stretch: scrap reason Pareto", time="40 min (optional)",
         goal="Show which scrap reasons matter most, and expose how much scrap has no reason at all.",
         blocks="GraphQL, JSONata, Screens",
         by_hand="Write the JSONata grouping expression (`$r{ key: $sum(quantity) }`) yourself.",
         steps=["Build `Core Ext 03 - Scrap Pareto`: query MES Core `ProductionHistory` where `scrap` is true for one `Workcenter` (line) and time range, then group the quantities by `scrapReason.code`.",
                "Build the `ScrapPareto` screen: time range and line filter, and a Show button that runs the flow with `$executeFlow` and stores the Pareto in screen context. Show each reason with its share and the cumulative percent.",
                "Discuss: edge-counted scrap arrives with no reason. What would you change on the line or the operator station to fix that?",
                "Stretch further: replace the client-side grouping with a GraphQL aggregation."],
         checkpoint="Optional: the Pareto shows Unassigned scrap next to operator-reported reasons.",
         files=["solution/core-extension/flows/mesDevCourseCoreScrapPareto.json", "solution/core-extension/screens/ScrapPareto.json"],
         prompt_task="Write the JSONata that builds a Pareto from the query result described below.",
         checks=["Bars are sorted largest first and the last cumulative percent is 100%.", "Records with no reason count as Unassigned."]),
    dict(n="12c", day="2 or 3", title="Optional: Lot traceability", time="45 min (optional, any time after Lab 2)",
         goal="Trace a finished lot back to its order, material lots, suppliers, operators, quality checks and downtime, and a material lot forward to everything it went into, each with one query.",
         blocks="Data Models, GraphQL",
         by_hand="Add the `materialConsumptions` relation to `WorkOrder` yourself and publish the new version. Then open the GraphQL explorer and watch autocomplete offer it inside `workOrder {`.",
         steps=["Create `Material`, `MaterialLot`, `MaterialConsumption`, `ProductionLot` and `QualityCheck` in module `mesDevCourseTrace`, each related to the course models.",
                "Publish `WorkOrder` version 2 with the one-to-many relations `productionLots`, `materialConsumptions`, `qualityChecks` and `downtimeEvents`. They only add fields, so the migration is `$`.",
                "Load `starter/traceability-seed.json` in the order given in `starter/README.md`.",
                "Build the backward trace for lot `FG-1208-01` in the explorer with autocomplete, then compare it with `docs/course-1/examples/trace-finished-lot.graphql`.",
                "Build the forward trace: start from material lot `L-7781` and follow `consumptions` to every order and finished lot it went into."],
         checkpoint="CP12c: the backward trace for FG-1208-01 shows its order with four material lots from three suppliers, the failed cap torque check and the 5-minute cap feeder stop. The forward trace from L-7781 finds that order and lot FG-1208-01.",
         files=["solution/traceability/data-models/*.json", "starter/traceability-seed.json",
                "docs/course-1/examples/trace-finished-lot.graphql", "docs/course-1/examples/trace-material-lot.graphql"],
         prompt_task="Write the traceability query described below against the attached models.",
         checks=["Every one-to-many relation points at an existing `...Id` field on the related model.",
                 "The query has no client-side joins or second query: every hop is a nested relation field.",
                 "The forward trace from L-7781 returns FG-1208-01."]),
]


# Learner-facing framing for each lab guide: why it matters, how it connects to
# what experienced controls and MES engineers already know, and what to reflect on.
FRAMING = {
    1: dict(situation="Before the MES can track anything, it has to know the plant: which site, area and line each machine belongs to, what it makes, and when shifts run. Every record you create later hangs off this model.",
            world="If you've built MES tables in a SQL database behind Ignition, or used Sepasoft's equipment model, this is the same ISA-95 plant model. Here you declare it as Fuuz models with relations instead of tables and foreign keys.",
            reflect=["Which deletion behavior did you choose for `ProductionRecord.workOrder`, and what would go wrong with the opposite choice?",
                     "Which of these models would you expect to change most often at your own plant?"]),
    2: dict(situation="Screens and flows come later. First, prove you can get answers out of the data and put records in, using the API every screen, flow and integration will share.",
            world="The GraphQL explorer is your query browser, but for an API that already knows every relation. Where you'd write a join, you nest a relation field.",
            reflect=["Which query would have needed a join in SQL? How did you express it here?",
                     "When would you aggregate on the server instead of summing in a screen?"]),
    3: dict(situation="A planner gets orders from ERP and needs to find them, check them and release them to the floor. This is the first screen people outside the control room will use.",
            world="The screen designer plays the part of Perspective views or FactoryTalk displays. Screen flows play the part of the scripts behind your buttons.",
            reflect=["What does the Release flow check before it changes an order's status? What else should it check at your plant?"]),
    4: dict(situation="Before machines report automatically, an operator should be able to run an order by hand. It's also your fallback whenever a machine connection is down.",
            world="It looks like an operator screen you'd build in any HMI, with one difference: every button press is a recorded transaction against a work order, not a tag write.",
            reflect=["Which actions should need a confirmation or a supervisor, and which should be one tap?",
                     "What would the operator need to see if the machine connection dropped mid-order?"]),
    5: dict(situation="When every machine follows the same standard, the MES needs no machine-specific logic, and adding Machine 4 becomes configuration instead of code.",
            world="If you've used UDTs in Ignition or tag templates in Kepware, the line standard is the same idea, applied across every machine and both transports.",
            reflect=["What in the standard would be hardest to get your controls team or machine builders to adopt? How would you make the case?",
                     "Why do only the constraint machine's counts update the work order?"]),
    6: dict(situation="Every plant has a Machine 3: a ControlLogix programmed years ago for the HMI, with an integer state, the OEM's own alarm numbers and no tags for the MES. The MES shouldn't have to know.",
            world="You've probably handled machines like this with expression tags or gateway scripts. The difference here is where the mapping lives: at the edge, once, in front of a standard the MES already understands.",
            reflect=["Which brownfield gaps could only be fixed in the PLC, and which could you map around?",
                     "How would you know if the mapping drifted after a PLC program change?"]),
    "6b": dict(situation="Machine 3 isn't the only thing on the line that ignores the standard. Its alarms also live as bits in one word, and the checkweigher at the end of the line came from a vendor that publishes its own JSON over MQTT, with no timestamps.",
               world="Bit-packed alarm words and vendor MQTT payloads are the daily diet of anyone who's set up Kepware or Ignition tags on a mixed line. Here both get mapped once, at the edge, onto the same standard signals.",
               reflect=["Why does a bit word need a priority order when AlarmCode didn't?",
                        "What does stamping with gateway time cost you, and when would that matter?"]),
    7: dict(situation="Operators shouldn't have to tell the MES that a machine stopped. The machine already knows. People should only add what the machine can't know: the reason.",
            world="If you've used Sepasoft OEE or similar downtime tracking, the pattern is familiar: machine state opens and closes the event, and people add the reason.",
            reflect=["Which downtime reasons at your plant could come from the machine, and which can only come from a person?"]),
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
    11: dict(situation="You've built the core of an MES yourself. Now decide where an accelerator saves you time at your own plant, and where your own build fits better.",
             world="It's the build-versus-buy call you make with any MES product or SCADA module, made with what you now know about what's inside.",
             reflect=["Which of your decisions would change if you had ten plants instead of one?"]),
    12: dict(situation="An andon call is one of the first features a plant asks for after go-live. Operators call for help with one button on the station they already use; supervisors and responders work the calls from an andon board. You add both on top of MES Core, in your own module, so Core can still be upgraded.",
             world="Andon at your plant might be a stack light and a phone list. Here it's a record with response and resolution times, a light the MES drives, and a notification to the right people.",
             reflect=["What would you measure from andon response times after a month, and who would act on it?",
                      "What made it possible to add this feature without editing Core?"]),
    "12b": dict(situation="Scrap is easy to count and hard to explain. A Pareto shows which reasons matter most, and how much scrap has no reason at all.",
                world="It's the first chart most continuous improvement teams ask for. Here it's built from the same records the operator station writes.",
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


def lab_doc(l):
    f = FRAMING[l["n"]]
    files = "\n".join(f"- `{x}`" for x in l["files"]) or "- This lab is configuration only, so there's no reference file."
    steps = "\n".join(f"{i}. {x}" for i, x in enumerate(l["steps"], 1))
    checks = "\n".join(f"- {c}" for c in l["checks"])
    reflect = "\n".join(f"- {q}" for q in f["reflect"])
    nn = lab_nn(l["n"])
    return f"""# Lab {l['n']}: {l['title']}

**Day {l['day']} · {l['time']} · {l['blocks']}**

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
