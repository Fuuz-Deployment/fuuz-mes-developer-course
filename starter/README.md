# Starter data

`seed-data.json` holds Line 1's plant model and master data as **MES Core records**, plus the course's own `EdgeMachine` rows. MES Core (Accelerator Package 1.0.12) must be installed first: every record here goes into a Core model, except `EdgeMachine`.

The keys are in load order:

| Key | Model | What it is |
| --- | --- | --- |
| `ScheduleGroup`, `Schedule`, `ScheduleEvent` | Platform schedules | Plant 1 and its Day, Afternoon and Night shifts (8 h each). Rules are daily, with DTSTART in UTC: the schedule engine reads DTSTART as UTC whatever time zone you name, so Detroit 06:00 is `110000Z`. |
| `State`, `StateList`, `StateListState` | MES Core | Line 1's machine states, grouped by Core's state categories, and the lists each mode allows. On `LINE1-PRODUCTION`, `plcCode` holds the plant fault code that selects a state. |
| `Area`, `Workcenter`, `Workunit` | MES Core | Area `PACK`, line `LINE1`, machines `M1` to `M4`. M2 is the constraint. M4, the vendor checkweigher, is only used in the optional Lab 6b. |
| `EdgeMachine` | Course (Lab 1) | Each workunit's edge path and integration profile. M3 and M4 are MAPPED. |
| `Product` | MES Core | Three products. |
| `Process` | MES Core | `Default`, a manufactured process: Core ships only `PURCHASE`, and the release flow needs one to create operations. |
| `ScrapReason`, `AndonReason` | MES Core | Scrap reasons for Lab 12b, and andon reasons with their priority, light color, responders and response target in `customData` for Lab 12. |

Load it with the installer, which upserts by id so a rerun changes nothing:

```bash
python tools/install.py --plant-only   # MES Core records only: the learner setup before Lab 1
python tools/install.py --seed         # everything, including EdgeMachine (needs the course models)
```

Add your own address to `notifyEmails` in each andon reason's `customData` so you receive the Lab 12 notifications.

The seed has no `WorkunitDevice` rows: in Lab 5 you link each standard machine to the Edge Gateway device you created for it with a primary `WorkunitDevice` record.

## Traceability seed (optional Lab 12c)

Lab 12c still uses its own course models, including a `WorkOrder` version 2, and doesn't install next to MES Core. See the README.

`traceability-seed.json` adds one completed order on Line 1 with its material lots, consumptions, quality checks, downtime and finished lot. Load it after the Lab 12c models and `WorkOrder` version 2 exist, in this order:

```graphql
mutation ($payload: [MaterialCreatePayloadInput!]!) { createMaterial(payload: $payload) { id } }
mutation ($payload: [MaterialLotCreatePayloadInput!]!) { createMaterialLot(payload: $payload) { id } }
mutation ($payload: [WorkOrderCreatePayloadInput!]!) { createWorkOrder(payload: $payload) { id number } }
mutation ($payload: [MaterialConsumptionCreatePayloadInput!]!) { createMaterialConsumption(payload: $payload) { id } }
mutation ($payload: [QualityCheckCreatePayloadInput!]!) { createQualityCheck(payload: $payload) { id } }
mutation ($payload: [DowntimeEventCreatePayloadInput!]!) { createDowntimeEvent(payload: $payload) { id } }
mutation ($payload: [ProductionLotCreatePayloadInput!]!) { createProductionLot(payload: $payload) { id } }
```

Then close the downtime event with the `DowntimeEventClose` array, which is already in update form, so the model's trigger calculates its duration:

```graphql
mutation ($payload: [DowntimeEventUpdatePayloadInput!]!) { updateDowntimeEvent(payload: $payload) { id durationSeconds } }
```

Use `{ "payload": DowntimeEventClose }` as the variables for that one.
