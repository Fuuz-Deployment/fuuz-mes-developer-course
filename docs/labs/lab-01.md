# Lab 1: The plant on MES Core, and the course's own models

**Session 1 · 90 min, live · Data Models, MES Core**

## The situation

Before the MES can track anything, it has to know the plant: which area and line each machine belongs to, what it makes, and when shifts run. MES Core already models all of that. Your job is to find your way around it, then add only what Core doesn't have.

**What you'll build:** Find Line 1 in MES Core's ISA-95 model, then add the two models the course needs that Core doesn't have.

> **From your world.** If you've used Sepasoft's equipment model or built ISA-95 tables behind Ignition, Core's Area, Workcenter and Workunit will look familiar. Here they're Fuuz models with relations, and your own models relate to them the same way.

## Start by hand

Before you open the designer, sketch Line 1 on paper: Area `PACK`, Workcenter `LINE1`, Workunits `M1` to `M4`, and which of Core's records (states, state lists, schedules) hang off each workunit. Then check your sketch against the GraphQL explorer.

## Build it

1. Tour MES Core's plant model in the GraphQL explorer: `area`, `workcenter` and `workunit` for Line 1, each workunit's `productionStateList` and its `stateListStates` (note the `plcCode` column), the `Mode` records, and Plant 1's shift `schedule` records with their `scheduleEvent` rules.
2. Find the `MES Developer Course` module group and the `mesDevCourse` module that will hold your work, in **Development**, **Module Groups** and **Modules**. The course package already added both.
3. In **Data Models**, press **Design** to open the Schema Designer, then **File**, **New Model**. (The **+** button on Data Models makes a model without a version, which you can't design.) Create `EdgeMachine`, kind Reference and type Setup: one record per workunit the edge reports for, with `workunitId` + `workunit` related to Core's `Workunit`, `edgePath`, `integrationProfile` (STANDARD or MAPPED), the JSON fields `edgeState` and `mapperState`, and `unloadedGoodCount` / `unloadedRejectCount`. Add unique indexes on `workunitId` and `edgePath`.
4. Create `OeeShiftResult` the same way, kind Reference and type Transactional, related to Core's `Workunit` and to the platform `Schedule` (a shift), with a unique index on workunit, schedule and shift date.
5. Add Line 1's four pieces of equipment as `EdgeMachine` rows (M1 and M2 STANDARD, M3 and M4 MAPPED). Create one yourself with `createEdgeMachine` in the GraphQL explorer to see the shape, then open **Course Data** (`/mesCourseData/courseData`) and press **Add Lab 1 equipment**: it turns on once `EdgeMachine` is deployed and adds the rows that are still missing.

## Check your work

**Checkpoint.** CP1: both models are deployed, and `edgeMachine { edges { node { edgePath workunit { name } } } }` returns M1 to M4 with their Core workunit names.

Before you move on, confirm:

- The model saves and shows up in the GraphQL explorer.
- Every relation has both an `...Id` field and a relation field, and the related model is Core's (`Workunit`, `Schedule`), not a copy.
- No MES Core model was edited.

## Reflect

- Why does the course keep edge data in its own `EdgeMachine` model instead of adding fields to Core's `Workunit`?
- Which of Core's records would you expect to change most often at your own plant?

## Stuck?

Compare your work with the reference build:

- `solution/data-models/EdgeMachine.json`
- `solution/data-models/OeeShiftResult.json`
- `starter/seed-data.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/models/EdgeMachine.graphql`
- `solution/import/models/OeeShiftResult.graphql`

The AI prompt for this lab is in [`prompts/lab-01.md`](../../prompts/lab-01.md).
