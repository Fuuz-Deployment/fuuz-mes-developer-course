# Lab 12c: Optional: Lot traceability

**Any time after Lab 2 · 45 min (optional), on your own · Data Models, GraphQL, MES Core**

## The situation

A customer calls about finished lot FG-1208-01. Within the hour you need the order that made it, every material lot and supplier in it, who handled them, what quality found and what went wrong on the line. Then you need every other lot that used the same caps.

**What you'll build:** Trace a finished lot back to its order, material lots, suppliers, operators, quality checks and machine stops, and a material lot forward to everything it went into, each with one query.

> **From your world.** If you've built genealogy in Sepasoft Track and Trace or in SQL tables behind your SCADA, you know the hard part is the joins. Here the relations do that work, and you build the trace by following them.

## Start by hand

Add the `consumptions` one-to-many relation to `MaterialLot` yourself and publish the new version. Then open the GraphQL explorer and watch autocomplete offer it inside `materialLot {`.

## Build it

1. Find what MES Core already records for a lot: the `WorkOrder`, its `QualityReport` with `qualityChecks` against each `QualitySpecification`, and the workunit's `workunitStateHistories`. Purchased materials are Core `Product` records in category MATERIAL.
2. Create `MaterialLot`, `ProductionLot` and `MaterialConsumption` in module `mesDevCourseTrace`. Relate them to Core's `Product`, `WorkOrder`, `QualityReport` and `Workunit`, and give `MaterialLot` and `ProductionLot` the one-to-many `consumptions` relation. Core's models stay as they are: every link lives in your models.
3. Open **Course Data** (`/mesCourseData/courseData`) and press **Load the Lab 12c traced order**. It turns on once your three models are deployed, and loads order `WO-TRACE-1`, lot `FG-1208-01`, its material lots, consumptions, quality checks and state history (the records in `starter/traceability-seed.json`), adding only what's missing.
4. Build the backward trace for lot `FG-1208-01` in the explorer with autocomplete, then compare it with `docs/course-1/examples/trace-finished-lot.graphql`. Filter the workunit's state history to the lot's start and end.
5. Build the forward trace: start from material lot `L-7781` and follow `consumptions` to every finished lot and order it went into.

## Check your work

**Checkpoint.** CP12c: the backward trace for FG-1208-01 shows its order, four material lots from three suppliers with who loaded them, the failed cap torque check, and the 5-minute cap feeder stop on M2. The forward trace from L-7781 finds lot FG-1208-01 and its order.

Before you move on, confirm:

- Every one-to-many relation points at an existing `...Id` field on the related model.
- No MES Core model was edited.
- The query has no client-side joins or second query: every hop is a nested relation field.
- The forward trace from L-7781 returns FG-1208-01.

## Reflect

- How long does a lot trace take at your plant today, and who has to run it?
- Which link in this chain is missing at your plant: lot scans at the machine, operator sign-in, or quality results?

## Stuck?

Compare your work with the reference build:

- `solution/traceability/data-models/*.json`
- `starter/traceability-seed.json`
- `docs/course-1/examples/trace-finished-lot.graphql`
- `docs/course-1/examples/trace-material-lot.graphql`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/models/LotTraceability.graphql`

The AI prompt for this lab is in [`prompts/lab-12c.md`](../../prompts/lab-12c.md).
