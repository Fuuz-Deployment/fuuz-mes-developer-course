# Fuuz MES Developer Course

Course materials and the reference solution for the Fuuz MES Developer certification. You build a small MES for one packaging line as a Fuuz app (data models, flows, screens and Edge Gateway integration), then compare it with Fuuz MES Core and extend Core with an andon call add-on.

If you get lost in a lab, the "right answer" for every data model, flow and screen is in `solution/`.

## What's here

| Folder | Contents |
| --- | --- |
| `docs/course-1/` | Course 1, MES Developer Foundations (free, self-paced): module outline P0 to P8 |
| `docs/labs/` | Lab guides 1 to 12 for the 3-day workshop, the optional Labs 12b and 12c, and the Lab 11 fit-gap worksheet |
| `delivery/` | Workshop companions, starting with a concept map from Ignition, Sepasoft, Rockwell and Siemens to Fuuz |
| `standard/` | The course's recommended line integration standard (G1 to G10), tag template, brownfield gap checklist |
| `solution/data-models/` | One Fuuz ModelDefinition (package-data container) per model |
| `solution/flows/` | One data flow (header + version with flow and diagram) per flow, by type: `edge`, `document`, `system`, `integration`, `screen` |
| `solution/screens/` | One screen (Craft.js design) per screen |
| `solution/core-extension/` | Lab 12: the andon call add-on built on top of MES Core (a call button for the operator station and an andon board for supervisors), plus the optional scrap reason Pareto (Lab 12b) |
| `solution/traceability/` | Optional Lab 12c: material and lot models, and `WorkOrder` version 2 with the one-to-many relations a lot trace follows |
| `simulators/` | Python OPC UA + MQTT simulator for M1 and M2, and how to install the Fuuz ControlLogix simulator for M3 |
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
```

## How the solution fits together

```
OPC UA / MQTT ──> Edge 01 Normalizer ─┐
                                      ├─> topic mes.standardSignal ─> Edge 03 Signal Handler ─> ProductionRecord, WorkOrder counts, MachineStateEvent
M3 EtherNet/IP ──> Edge 02 Mapper ─────┘
MachineStateEvent created ─> Document 01 Downtime Tracker ─> DowntimeEvent
WorkOrder RUNNING ─> Document 02 Order Download ─> writeOrderContext on M2
Hourly ─> System 01 OEE Rollup ─> OeeShiftResult ─> OEE dashboard
Operator station Call for help ─> Core Ext 01 ─> AndonCall ─> Core Ext 02 ─> setAndonLight on the machine + email to responders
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

## Verification status

These artifacts follow the published Fuuz conventions for data models, data flows and screens. They have not yet been imported into a Fuuz application. Before a class, an instructor should import each one and confirm:

- Data models: the package-data container imports and the API generates as expected.
- Edge flows: the Device Subscription event field names match the normalizer's READ EVENT section, and Edge flows can run Query and Mutate against the application.
- Document 02 and Core Ext 02: the `writeOrderContext` and `setAndonLight` device functions are defined on the devices.
- Screen and Core Ext flows: `$state.claims.userId` is the right claim for the signed-in user.
- Screens: `AndonCallButton` reads the line from `$metadata.urlParameters.line` when embedded through a Screen Widget's `screenParams`; element props such as `optionFilter`, `ProgressBar.value` and `SearchButton.tableElement` render as intended in the current screen designer.
- Core extension: field and model names match the installed MES Core version.
- Traceability extension: the one-to-many relation fields (`"type": "[Child!]"` with `relation.fields` from `id` to the child's `...Id` field) import as list relations and show up as connections in the GraphQL explorer.

The Python simulator and mock ERP were run locally: OPC UA values update, the M2 order handshake acknowledges, and the mock ERP serves and accepts orders. The Edge 02 mapper script was unit-tested against ControlLogix tag events; its Device Subscription event shape (`tagName` and `tagValue`, one tag or a group per event) still needs checking against the gateway's EtherNet/IP driver.
