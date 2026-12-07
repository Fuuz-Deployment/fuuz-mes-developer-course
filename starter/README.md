# Starter data

`seed-data.json` holds the plant model and master data for the reference line: one site, one line, four machines (M4 only for Lab 6b), three shifts, three products and the reason codes, including the PLC fault codes the simulator raises.

Load the records in `solution/setup/` first (module group, modules and sequences), then load this file after Lab 1 (once the models exist) by running these mutations in the GraphQL explorer, in this order, with each array from the file as `$payload` wrapped as `{ "create": <row> }`:

```graphql
mutation ($payload: [SiteCreatePayloadInput!]!) { createSite(payload: $payload) { id } }
mutation ($payload: [AreaCreatePayloadInput!]!) { createArea(payload: $payload) { id } }
mutation ($payload: [ShiftCreatePayloadInput!]!) { createShift(payload: $payload) { id } }
mutation ($payload: [ProductCreatePayloadInput!]!) { createProduct(payload: $payload) { id } }
mutation ($payload: [ReasonCodeCreatePayloadInput!]!) { createReasonCode(payload: $payload) { id } }
mutation ($payload: [WorkCenterCreatePayloadInput!]!) { createWorkCenter(payload: $payload) { id } }
# Lab 12, after the andon models exist:
mutation ($payload: [AndonTypeCreatePayloadInput!]!) { createAndonType(payload: $payload) { id } }
```

Add your own address to `notifyEmails` on each andon type so you receive the Lab 12 notifications.

The JSONata to turn a file array into the payload: `{ "payload": WorkCenter.{ "create": $ } }`.

Work center M4, the vendor checkweigher, is only used in the optional Lab 6b.

Shift `startTime` and `endTime` are wall-clock strings (`06:00:00`) in the site's time zone. `python tools/install.py --seed` loads this file for you.

After Lab 5 step 2, set each standard machine's `deviceId` to the Edge Gateway device you created for it.

## Traceability seed (optional Lab 12c)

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
