# Lab 1: Plant and execution data models

**Day 1 · 90 min · Data Models**

## The situation

Before the MES can track anything, it has to know the plant: which site, area and line each machine belongs to, what it makes, and when shifts run. Every record you create later hangs off this model.

**What you'll build:** Model Line 1 the way ISA-95 sees it, then add the execution records the MES writes.

> **From your world.** If you've built MES tables in a SQL database behind Ignition, or used Sepasoft's equipment model, this is the same ISA-95 plant model. Here you declare it as Fuuz models with relations instead of tables and foreign keys.

## Start by hand

Create `Site`, `Area` and `WorkCenter` yourself in the data model designer, including the `siteId`/`site` relation pair and the unique `code` index.

## Build it

1. Create the `MES Developer Course` module group and the `mesDevCourse` module that will hold your work (`solution/setup/` has the records if you'd rather load them).
2. Create the setup models `Site`, `Area`, `WorkCenter`, `Shift`, `ReasonCode` and the master model `Product`.
3. Add the relation pairs (`areaId` + `area`, and so on) and choose a deletion behavior for each.
4. Create the transactional models `WorkOrder`, `ProductionRecord`, `MachineStateEvent`, `DowntimeEvent` and `OeeShiftResult`.
5. Create the `workOrderNumber` sequence (type `Int`), use it on `WorkOrder.number` keyed by `siteId`, and add the `WorkOrder` update trigger that stamps `actualStart` and `actualEnd`.
6. Load `starter/seed-data.json`.

## Check your work

**Checkpoint.** CP1: all 11 models exist and the seed data loads with no errors.

Before you move on, confirm:

- The model saves and shows up in the GraphQL explorer.
- Every relation has both an `...Id` field and a relation field.
- Sequence fields are excluded from create and update mutations.

## Reflect

- Which deletion behavior did you choose for `ProductionRecord.workOrder`, and what would go wrong with the opposite choice?
- Which of these models would you expect to change most often at your own plant?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/data-models/*.json`
- `starter/seed-data.json`

The AI prompt for this lab is in [`prompts/lab-01.md`](../../prompts/lab-01.md).
