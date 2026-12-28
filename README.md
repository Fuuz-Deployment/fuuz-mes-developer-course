# Fuuz MES Developer Course

Course materials and the reference solution for the Fuuz MES Developer certification. You build an MES for one packaging line as a Fuuz app on top of **Fuuz MES Core**: Core supplies the plant model, work orders, production and state history, and you add Edge Gateway integration, the course's own models, flows and screens, and an andon call add-on.

**New here? Start with [GETTING-STARTED.md](GETTING-STARTED.md):** get a Fuuz application, install MES Core, the plant simulators and the course starter package, and sign up for the course in Fuuz Academy.

## Before you start

**New learner?** Follow [QUICKSTART.md](QUICKSTART.md), or its illustrated PDF [QUICKSTART.pdf](QUICKSTART.pdf): seven checkable steps from a new application to ready for Lab 1.

The course runs in a Fuuz application that has, in this order:

1. **MES Core** (Accelerator Package 1.0.12) installed. The course reuses Core's models and calls Core's flows; it never redefines them.
2. **The plant simulators**: four simulators in [Fuuz Kojo](https://github.com/Fuuz-Deployment/factory-simulation-suite) (Food plant, ControlLogix, Siemens S7 and SAP S/4HANA), which run on the learner's computer; the shared Edge Gateway, `sims-gateway`, which runs in Docker; and each simulator's Fuuz package, which creates its device on that gateway (`simsFoodPlantOpcua`, `simsLogixL83e`, `simsS7Opcua`, and in Lab 9 `simsSapS4`). See GETTING-STARTED.md, steps 3 and 4.
3. **Line 1's plant data** on Core: import the `MES Developer Course Starter` package from `packages/dist/` (or run `python tools/install.py --plant-only`).

If you get lost in a lab, the "right answer" for every data model, flow and screen is in `solution/`.

## What's here

| Folder | Contents |
| --- | --- |
| `docs/course-1/` | Course 1, MES Developer Foundations (free, self-paced): module outline P0 to P8 |
| `docs/labs/` | Lab guides 1 to 10 and 12 for the workshop, the optional Labs 6b, 12b and 12c, and the fit-gap worksheet used in Lab 12 |
| `delivery/` | Workshop companions: the six-session schedule, and a concept map from Ignition, Sepasoft, Rockwell and Siemens to Fuuz |
| `standard/` | The course's recommended line integration standard (G1 to G10), tag template, brownfield gap checklist |
| `solution/setup/` | Module group, modules and sequences to load before the models |
| `solution/data-models/` | The course's own models, `EdgeMachine` and `OeeShiftResult`, related to MES Core's `Workunit` and the platform `Schedule` |
| `solution/flows/` | One data flow (header + version with flow, comment nodes and diagram) per flow, by type: `edge`, `document`, `system`, `integration`, `screen` |
| `solution/screens/` | One screen (Craft.js design) per screen |
| `solution/import/` | The same flows, screens and models in the formats Fuuz's designers and API Explorer load, with [how to load them](solution/import/README.md) |
| `solution/core-extension/` | Lab 12: the andon call add-on built on top of MES Core (a call button for the operator station and an andon board for supervisors), plus the optional scrap reason Pareto (Lab 12b) |
| `solution/ignition/` | Optional: flows that connect Line 1 through Ignition and the Fuuz module for Ignition, and screens that show the line live in Fuuz, with [how to set them up](solution/ignition/README.md) |
| `solution/traceability/` | Optional Lab 12c: material lot, finished lot and consumption models, related to MES Core's products, work orders, quality reports and workunits |
| `starter/` | Line 1's plant data as MES Core records (shifts, states, line, machines, products, reasons) plus the course's `EdgeMachine` rows |
| `prompts/` | One AI prompt per lab, to use with Claude or another LLM alongside the artifacts |
| `packages/` | The course as installable Fuuz packages (`.fuuz` files in `packages/dist/`): the learner starter, the reference solution, the andon add-on, the optional Ignition add-on and the test data for test and demo applications. Built from `solution/` and `starter/` by `tools/package.py` |
| `tools/` | Python generators that produce `solution/`, the packages, and the lab and prompt docs |

## The reference line

```
Line 1 Packaging (demo/plant1/line1)
  M1 Filler        golden standard (PackML), OPC UA: Food plant simulator FILLER01
  M2 Capper        golden standard (PackML), OPC UA, line constraint: Food plant simulator CAPPER01
  M3 Case Packer   ControlLogix simulator, no MES-ready tags, mapped at the edge
  M4 Checkweigher  vendor skid with its own tags (Food plant simulator CW01), mapped at the edge (optional Lab 6b)
  ERP              SAP S/4HANA simulator, OData through the HTTP Client device its package creates (Lab 9)
```

## How the solution fits together

```
OPC UA (PackML) ─> Edge 01 Normalizer ─┐
M3 EtherNet/IP ──> Edge 02 Mapper ─────┼─> topic mes.standardSignal ─> System 02 Signal Handler ─┬─> Core productionFunctions PRODUCE ─> ProductionHistory
M4 vendor tags ──> Edge 03 Mapper ─────┘                                                        ├─> Core workunitFunctions STATE_CHANGE ─> WorkunitStateHistory
                                                                                                 └─> EdgeMachine (edge state, units counted with no order loaded)
Work order list ─> Screen 01 Release ─> WorkOrderProcess + dispatch to M2 ─> Machine Control Panel Start Run (Core LOAD) ─> ProductionSetupOutput
ProductionSetupOutput created ─> Document 01 Order Download ─> opcuaWrite of the order tags on M2
Hourly ─> System 01 OEE Rollup (Core histories, each workunit's schedule group) ─> OeeShiftResult ─> OEE dashboard (Screen 02)
Machine Control Panel Call Help sheet ─> Core Ext 01 ─> AndonCall ─> Core Ext 02 ─> opcuaWrite of Mes/AndonLight + Andon Calls notification channel (email)
Count, andon or wired-tag record changes ─> Document 02 Live Screen Updates ─> topics ─> open screens reload (no screen queries on a timer)
ProductionHistory changed, or an order finished at a station ─> Document 03 Order Totals ─> produced quantity of the order ─> WorkOrder Complete
Every 5 min ─> Integration 01 SAP order pull ─> Core WorkOrder (Planned);  WorkOrder Complete ─> Integration 02 SAP confirmation
```

Every flow node carries a note, and each step has a comment node on the designer canvas that says what it does.

## Regenerating the solution

The JSON in `solution/` and the docs in `docs/labs/` and `prompts/` are generated:

```bash
python tools/models.py solution
python tools/flows.py .
python tools/screens.py .
python tools/docs.py .
python tools/traceability.py .
python tools/course1_diagrams.py .
python tools/import_files.py
```

## Loading the solution into an application

Install MES Core and the plant simulators first (see "Before you start"). Then `tools/install.py` loads the course through the application's GraphQL API, in dependency order: setup records (module group, modules, the `andonCallNumber` sequence), the `mes.standardSignal` topic, models, flows, screens, then seed data. Give it the API URL and the API key of a user with a developer or administrator role in environment variables, never in a file:

```bash
export FUUZ_API_URL=https://api.<environment>.fuuz.app
export FUUZ_API_TOKEN=...            # paste in your shell; don't save it in the repo
python tools/install.py --plant-only            # learners: only Line 1's MES Core records, nothing else
python tools/install.py --core-extension --seed # the full reference build, including the andon add-on
python tools/install.py --traceability --seed   # optional Lab 12c: lot models and one traced order
```

On Windows, set the variables in PowerShell with `$env:FUUZ_API_URL = "https://api.<environment>.fuuz.app"` and `$env:FUUZ_API_TOKEN = "..."`, and run `python` (or `py`). On macOS and Linux, use `python3` where `python` isn't found. `tools/install.py` needs only Python's standard library.

It upserts headers and records by id, deploys what isn't deployed yet, and publishes a new version of any flow or screen whose file changed, so it's safe to run again.

Screens call flows by id (`mesDevCourseCoreAndonActions` and so on). If your import tool derives a flow's id from its name, create the flow header with the file's id first, then save the version into it.

## Verification status

The artifacts follow a real Fuuz package export (the MES Core accelerator) and were installed with `tools/install.py` into a clean test application (platform 2026.12) with MES Core 1.0.12, a paired Edge Gateway and the plant simulators.

**Confirmed in the test application on MES Core**

- `install.py --core-extension --seed` installs and deploys every model, flow and screen, and loads the seed onto Core's models. A rerun changes nothing; a changed flow or screen gets a new version.
- Every query and mutation in every flow validates against the application's schema, including relation filters such as `workunit: { workcenterId: ... }`.
- System 02: standard signals published to `mes.standardSignal` reach the handler (a topic event is `{ headers, topic, value }`, with the signal in `value`). Counts on M2 with an order loaded go into Core through `productionFunctions` PRODUCE; counts on a machine with no order loaded collect on its `EdgeMachine` record. Counter deltas, `EXECUTE` to Running, `SUSPENDED` to Starved, `ABORTED` to ESTOP, and fault codes to states through `plcCode` all write the expected `WorkunitStateHistory` through `workunitFunctions` STATE_CHANGE.
- MES Core's flows, called with Execute Flow: STATE_CHANGE needs a state on the workunit's list for its mode; dispatch LOAD of a Released distribution creates a `ProductionSetupOutput`; PRODUCE writes `ProductionHistory` but doesn't record a scrap reason. Distribution status ids are `WorkOrderStatus` names such as `Released`. Core ships only the `PURCHASE` process, so the seed adds `Default`.
- The schedule engine reads a rule's DTSTART as clock time in the application's **TimeZone** setting, so shift rules are written in plant time.
- The OEE scripts, run on the application's own state and production history, give the expected shift results.
- Lab 12c: `install.py --traceability --seed` installs the lot models and the traced order (Core records first), and both trace queries in `docs/course-1/examples/` return the expected lot genealogy, including Core's quality checks and the M2 cap feeder stop.
- Flows pass the Fuuz MCP's flow and node schemas with no errors. Comment nodes are editor-only: they live in `flow.editor.editorNodes` with positions in `flow.editor.layout`, and show on the designer canvas.
- Switch branch conditions see the previous node's output, so the flows read their decision from `$state.context`.

**Confirmed on the Edge Gateway (2026.12)**

- A Device Subscription event is `{ "headers": {...}, "topic": "...deviceSubscription.<driver type>.<driver>.<device>.<gateway>.tagValues.<subscription id>", "value": "<string>" }`: the tag is identified only by the subscription id, and the value is always a string.
- Edge flow logic runs as JSONata in transform nodes; Set Context and Merge Context work on the gateway. The Edge 01 and Edge 02 transforms ran against ControlLogix simulator events with the expected outputs.
- A running gateway picks up new subscriptions when it restarts, so restart it after you add one. A Device Subscription node with no subscription selected never fires.
- In an Edge flow, a Device Subscription node listens on one subscription's exact topic (`deviceSubscription.fullyQualifiedTopicName`); wildcards such as `#` match nothing on the gateway. So an Edge flow has one node per subscription. An Edge flow runs only once it is assigned to the gateway (a `DeviceGatewayDataFlow` record). `tools/install.py --gateway <gateway id>` binds and assigns the reference Edge flows.
- An MQTT subscription event's value is `{ topic, message, parsedValue }` (`message` in Base64, `parsedValue` with payload encoding json). When two subscriptions on one device match the same topic, only the first receives the message.
- The EtherNet/IP driver can't read BOOL arrays such as the simulator's `Alarm`, and one unreadable tag stops every subscription on that device.
- Edge queries and mutations need the gateway's user to hold an access policy itself: a policy group with no policies in it grants nothing. With a policy linked to the gateway user, Edge 02 read Machine 3's live ControlLogix tags and kept its `EdgeMachine.mapperState` up to date.
- On the gateway, the Publish node can't find application topics ("No topic matching the given topic was found", whatever the user's access), so the Edge flows publish with the `publishMessages` mutation in a Mutate node. That way M3 (live ControlLogix simulator) and M4 (live checkweigher on MQTT) reached System 02 and MES Core through sandbox-gw.

- With Kojo 1.0.0-rc.1 on macOS and the gateway policy in [GETTING-STARTED.md](GETTING-STARTED.md#give-the-gateway-access): M1 to M3 reach MES Core through Edge 01 and 02. Five infeed jams, a major fault and an e-stop on M3 each show as `JAM`, `PLCFAULT` and `ESTOP`, and M3's states follow the PLC's in between. Integration 01 pulls SAP orders with their products.
- With Kojo 1.0.0 on Windows, a new gateway and the same policy: M1 to M4 reach MES Core from the Food plant (OPC UA) and ControlLogix simulators through Edge 01, 02 and 03 and System 02. A filler jam, a packaging e-stop, an infeed jam, a major fault and an e-stop on M3 each show as `JAM`, `ESTOP` and `PLCFAULT` within seconds, and writing 0 to M3's and M4's counters adds nothing negative or huge. Document 01 writes the order tags with `opcuaWrite` and M2 answers with `Mes/OrderAck`. Core Ext 02 turns the filler's `AndonLight` on and off. Integration 01 and 02 pull three released SAP orders and post each one's final count back as a final confirmation.

**Still to confirm**

- Device functions belong to the driver type, not the device: the OPC UA driver offers `opcuaBrowse`, `opcuaRead`, `opcuaWrite` and `opcuaStatus`. Document 01 writes the order tags and `Mes.OrderReq` with `opcuaWrite` (request: an array of `{ nodeId, value, dataType }`), and the line simulator answered with `Mes.OrderAck`. The flows call it through the `executeDeviceFunction` mutation, whose request takes the array as is.
- M1 and M2 (line simulator on OPC UA) reached System 02 and MES Core through sandbox-gw. After a dropped connection, the gateway's OPC UA client kept reusing a session that the simulator had closed (`BadSessionNotActivated`), and M1/M2 data stopped until the gateway restarted. A plain OPC UA client reconnected to the simulator cleanly, so this is still open.
- Screens beyond the ones the labs use, such as Line Setup, against a live gateway, and the Lab 10 roles with their own test users.

**Checked against Kojo's simulators (run from source, without a gateway or a Fuuz application)**

- Food plant: every M1, M2 and M4 node the course names reads Good over OPC UA on port 4841, M2 answers the order handshake with `OrderAck`, and `AndonLight` takes a write.
- Siemens S7: the six tags in the Line Setup pool read Good over OPC UA on port 4941.
- ControlLogix: it starts on `198.18.0.31`, and has every tag Edge 02 reads and the scenarios and alarms Lab 6 runs.
- SAP S/4HANA: Integration 01's transform pulls three released orders and Integration 02's posts a final confirmation, using the address and logon in the simulator's own Fuuz package.

Line 1 used to run on a course-only Python simulator, and the sandbox-gw results above for M1, M2 and M4 came from it. The course now runs only on Kojo's simulators.
