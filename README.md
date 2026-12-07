# Fuuz MES Developer Course

Course materials and the reference solution for the Fuuz MES Developer certification. You build a small MES for one packaging line as a Fuuz app (data models, flows, screens and Edge Gateway integration), then compare it with Fuuz MES Core and extend Core with an andon call add-on.

If you get lost in a lab, the "right answer" for every data model, flow and screen is in `solution/`.

## What's here

| Folder | Contents |
| --- | --- |
| `docs/course-1/` | Course 1, MES Developer Foundations (free, self-paced): module outline P0 to P8 |
| `docs/labs/` | Lab guides 1 to 12 for the 3-day workshop, the optional Labs 6b, 12b and 12c, and the Lab 11 fit-gap worksheet |
| `delivery/` | Workshop companions, starting with a concept map from Ignition, Sepasoft, Rockwell and Siemens to Fuuz |
| `standard/` | The course's recommended line integration standard (G1 to G10), tag template, brownfield gap checklist |
| `solution/setup/` | Module group, modules and sequences to load before the models |
| `solution/data-models/` | One Fuuz ModelDefinition (package-data container) per model |
| `solution/flows/` | One data flow (header + version with flow and diagram) per flow, by type: `edge`, `document`, `system`, `integration`, `screen` |
| `solution/screens/` | One screen (Craft.js design) per screen |
| `solution/core-extension/` | Lab 12: the andon call add-on built on top of MES Core (a call button for the operator station and an andon board for supervisors), plus the optional scrap reason Pareto (Lab 12b) |
| `solution/traceability/` | Optional Lab 12c: material and lot models, and `WorkOrder` version 2 with the one-to-many relations a lot trace follows |
| `simulators/` | Python OPC UA + MQTT simulator for M1 and M2, a vendor checkweigher (M4) on MQTT, and how to install the Fuuz ControlLogix simulator for M3 |
| `mock-erp/` | Mock ERP REST service for Lab 9 |
| `starter/` | Seed data for the plant model, products, shifts and reason codes |
| `prompts/` | One AI prompt per lab, to use with Claude or another LLM alongside the artifacts |
| `tools/` | Python generators that produce `solution/` and the lab and prompt docs |

## The reference line

```
Line 1 Packaging (demo/plant1/line1)
  M1 Filler        golden standard, OPC UA
  M2 Capper        golden standard, OPC UA + MQTT vision station, line constraint
  M3 Case Packer   ControlLogix (Fuuz ControlLogix simulator), no MES-ready tags, mapped at the edge
  M4 Checkweigher  vendor skid publishing its own MQTT JSON, mapped at the edge (optional Lab 6b)
```

## How the solution fits together

```
OPC UA / MQTT ──> Edge 01 Normalizer ─┐
                                      ├─> topic mes.standardSignal ─> Edge 03 Signal Handler ─> ProductionRecord, WorkOrder counts, MachineStateEvent
M3 EtherNet/IP ──> Edge 02 Mapper ─────┤
M4 vendor MQTT ──> Edge 04 Mapper ─────┘
MachineStateEvent created ─> Document 01 Downtime Tracker ─> DowntimeEvent
WorkOrder RUNNING ─> Document 02 Order Download ─> writeOrderContext on M2
Hourly ─> System 01 OEE Rollup ─> OeeShiftResult ─> OEE dashboard
Core control panel Call for help ─> Core Ext 01 ─> AndonCall ─> Core Ext 02 ─> setAndonLight on the machine + email to responders
Every 5 min ─> Integration 01 ERP Pull ─> WorkOrder;  WorkOrder COMPLETE ─> Integration 02 ERP Post
Operator station / work order list ─> Screen 01 and 02 flows
```

## Regenerating the solution

The JSON in `solution/` and the docs in `docs/labs/` and `prompts/` are generated:

```bash
python tools/models.py solution
python tools/flows.py .
python tools/screens.py .
python tools/docs.py .
python tools/traceability.py .
python tools/course1_diagrams.py .
```

## Loading the solution into an application

Load in this order, so every reference already exists when it's needed:

1. `solution/setup/`: the module group, the modules (`mesDevCourse`, `mesDevCourseAndon`, `mesDevCourseTrace`) and the `workOrderNumber` and `andonCallNumber` sequences.
2. The topic `mes.standardSignal`, which the Edge flows publish to and subscribe from.
3. The data models, then the flows, then the screens.

Screens call flows by id (`mesDevCourseCoreAndonActions` and so on). If your import tool derives a flow's id from its name, create the flow header with the file's id first, then save the version into it.

The andon and scrap Pareto add-on (`solution/core-extension/`) needs only MES Core. The Edge, Document, System and Integration flows need the course's own models from Labs 1 to 3.

`tools/install.py` does all of this through the application's GraphQL API. Give it the API URL and the API key of a user with a developer or administrator role in environment variables, never in a file:

```bash
export FUUZ_API_URL=https://api.<environment>.fuuz.app
export FUUZ_API_TOKEN=...            # paste in your shell; don't save it in the repo
python tools/install.py --seed       # setup records, topic, models, flows, screens, then starter/seed-data.json
python tools/install.py --only core-extension   # after MES Core is installed
```

It upserts headers and setup records by id, creates each version with the id in its file, deploys only what isn't deployed yet, and is safe to run again.

## Verification status

The artifacts were built from a real Fuuz package export, the MES Core accelerator, and the Core add-on and Edge flows were then imported into a live application (platform 2026.12, MES 1.2.0).

**Confirmed on a live import**

- `AndonType`, `AndonCall` and `AndonLight` deploy as package-data containers in their own module. Creates and reads work, the relations to `Workunit` and `AndonType` resolve, and the `andonCallNumber` sequence numbers calls from 1.
- The `AndonCall` update trigger stamps `acknowledgedAt` and `responseSeconds` on ACKNOWLEDGED, and `resolvedAt` and `resolutionSeconds` on RESOLVED.
- Core Ext 01: all three GraphQL statements validate, and the acknowledge and resolve mutations give the expected records.
- Core Ext 03: the `ProductionHistory` query and the JSONata grouping run against real MES Core scrap and return reasons largest first with share and running total, including scrap with no reason.
- On the Edge Gateway (2026.12), a Device Subscription event is `{ "headers": {...}, "topic": "...deviceSubscription.<driver type>.<driver>.<device>.<gateway>.tagValues.<subscription id>", "value": "<string>" }`. The tag is identified only by the subscription id, and the value is always a string. Edge 01 and Edge 02 read both that way.
- Edge flow logic runs as JSONata in transform nodes. The Edge 01 normalizer and Edge 02 mapper transforms ran on a live gateway against ControlLogix simulator events, and the Edge 03 decide transform against a fixed sample, with the expected outputs. Set Context and Merge Context work on the gateway.
- A gateway that's already running picks up new device subscriptions only after a restart, or after the device is removed and added back.
- A Device Subscription node in an Edge flow fires only for the subscriptions selected in it; with none selected it never fires.
- An MQTT subscription event's value is `{ topic, message, parsedValue }`: `topic` is the broker topic, `message` the payload in Base64, and `parsedValue` the parsed payload when the subscription's payload encoding is json. When two subscriptions on one device match the same topic, only the first receives the message.
- The EtherNet/IP driver reads BOOL, SINT, INT, DINT, LINT, UINT, REAL and STRING tags; a BOOL array such as the ControlLogix simulator's `Alarm` (BIT_STRING) can't be read, and one unreadable tag stops every subscription on that device.
- Edge Query, Mutate and topic publish need the gateway's user to have access to the course module and the `mes.standardSignal` topic.
- All flows and the three add-on screens pass the platform's validation and deploy, with these shapes: the device function node type is `executeDeviceFunction V2`; device subscription nodes leave unused selectors out rather than setting them to `""`; scripts end with a newline; table column widths are strings such as `"90px"`; a transformation step with several statements is wrapped in parentheses; a Form holds a Container, not display elements directly.

**Confirmed against the MES Core export**

- Data models: the package-data container, field metadata (`mutations`, `queries` and `where` includes, `unique`), header ids, string version numbers, migrations newest first, and change capture settings.
- Setup records (`solution/setup/`) use the export's `{ api, modelName, payload }` data shape for `ModuleGroup`, `Module` and `Sequence`.
- One-to-many relations: a list field such as `workOrders: [WorkOrder!]!` with `relation.fields` from `id` to the child's `...Id` field.
- MES Core names the add-ons build on: `Workunit` (a machine or station), `Workcenter` (a line), `ProductionHistory` (`quantity`, `scrap`, `scrapReason`, `occurAt`) and `ScrapReason` (`code`). The add-on keeps its own data, such as which device drives a workunit's stack light, in its own models, so no Core model gains a field.
- Flow files: node shapes (no node notes, which now live in each folder's `NOTES.md`), diagram fields, `ifElse` in place of conditional gates, the `snackbar`, `searchTable`, `schedule` and `response` node data, and `String` variables for ids in GraphQL.
- Screen flows: the screen passes the signed-in user as `$metadata.user.id` in the request.
- Data change sources: the message carries `value.before` and `value.after`, with no operation name.
- Screens: element props for forms, tables, columns, inputs, selects, display text, progress bars and action buttons; flow calls as action steps; `$executeFlow` and `setContextValue` in screen transforms; a widget reads its Screen Widget `screenParams` as `$metadata.urlParameters.<name>`.

**Still to confirm on a live import**

- Edge 01 to 03 end to end, from the simulators through `mes.standardSignal` to the course's MES models.
- Edge Query, Mutate and topic publish and subscribe once the gateway user has access.
- OPC UA and MQTT subscription events have the same shape as the EtherNet/IP events above.
- Edge 02 and Edge 03 running against the course's own models (`WorkCenter`, `ProductionRecord`, `MachineStateEvent`, `WorkOrder`).
- Document 02 and Core Ext 02: the `writeOrderContext` and `setAndonLight` device functions are defined on the devices, and the `executeDeviceFunction V2` node runs them.
- Integration flows: the `http` node settings against the MockERP connection.
- The Screen flows run end to end from their screens, and the screens render as intended in the current screen designer, including `AndonCallButton` embedded in MES Core's control panel.

The Python simulator and mock ERP were run locally: OPC UA values update, the M2 order handshake acknowledges, and the mock ERP serves and accepts orders. The Edge 01 to 03 JSONata was unit-tested against events in the live gateway's shape, including counter rollover and reset, e-stop precedence and unknown tags.
