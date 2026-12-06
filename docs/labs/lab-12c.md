# Lab 12c: Optional: Lot traceability

**Day 2 or 3 · 45 min (optional, any time after Lab 2) · Data Models, GraphQL**

## The situation

A customer calls about finished lot FG-1208-01. Within the hour you need the order that made it, every material lot and supplier in it, who handled them, what quality found and what went wrong on the line. Then you need every other lot that used the same caps.

**What you'll build:** Trace a finished lot back to its order, material lots, suppliers, operators, quality checks and downtime, and a material lot forward to everything it went into, each with one query.

> **From your world.** If you've built genealogy in Sepasoft Track and Trace or in SQL tables behind your SCADA, you know the hard part is the joins. Here the relations do that work, and you build the trace by following them.

## Start by hand

Add the `materialConsumptions` relation to `WorkOrder` yourself and publish the new version. Then open the GraphQL explorer and watch autocomplete offer it inside `workOrder {`.

## Build it

1. Create `Material`, `MaterialLot`, `MaterialConsumption`, `ProductionLot` and `QualityCheck` in module `mesDevCourseTrace`, each related to the course models.
2. Publish `WorkOrder` version 2 with the one-to-many relations `productionLots`, `materialConsumptions`, `qualityChecks` and `downtimeEvents`. They only add fields, so the migration is `$`.
3. Load `starter/traceability-seed.json` in the order given in `starter/README.md`.
4. Build the backward trace for lot `FG-1208-01` in the explorer with autocomplete, then compare it with `docs/course-1/examples/trace-finished-lot.graphql`.
5. Build the forward trace: start from material lot `L-7781` and follow `consumptions` to every order and finished lot it went into.

## Check your work

**Checkpoint.** CP12c: the backward trace for FG-1208-01 shows its order with four material lots from three suppliers, the failed cap torque check and the 5-minute cap feeder stop. The forward trace from L-7781 finds that order and lot FG-1208-01.

Before you move on, confirm:

- Every one-to-many relation points at an existing `...Id` field on the related model.
- The query has no client-side joins or second query: every hop is a nested relation field.
- The forward trace from L-7781 returns FG-1208-01.

## Reflect

- How long does a lot trace take at your plant today, and who has to run it?
- Which link in this chain is missing at your plant: lot scans at the machine, operator sign-in, or quality results?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/traceability/data-models/*.json`
- `starter/traceability-seed.json`
- `docs/course-1/examples/trace-finished-lot.graphql`
- `docs/course-1/examples/trace-material-lot.graphql`

The AI prompt for this lab is in [`prompts/lab-12c.md`](../../prompts/lab-12c.md).
