# Lab 2: GraphQL for MES

**Session 1 · 60 min, on your own after the session · GraphQL API**

## The situation

Screens and flows come later. First, prove you can get answers out of the data and put records in, using the API every screen, flow and integration will share.

**What you'll build:** Read and write MES Core data through the generated API before any screen exists.

> **From your world.** The GraphQL explorer is your query browser, but for an API that already knows every relation. Where you'd write a join, you nest a relation field.

## Start by hand

Write the open-orders query by hand in the GraphQL explorer.

## Build it

Your application has no work orders yet: the ERP sends them in Lab 9. Create two Planned orders first (step 3). The production history you see is the course package's sample week, until your own line produces in Lab 4.

1. Query Planned and Released work orders with their product and `workOrderStatus`, newest first.
2. Page through `productionHistory` with `first` and `after`, and walk from a record to its order through `workOrderProcessDistribution.workOrderProcess.workOrder`.
3. Create a Planned work order, change its `workOrderStatusId`, then upsert an `OeeShiftResult` by `id`. Fuuz allows one result per machine, shift and date, so delete your practice row when you're done.
4. Total good and scrap `productionHistory` per workunit for today.

## Check your work

**Checkpoint.** CP2: saved queries for open orders and today's totals run without errors, and the open orders query returns the orders you created. Today's totals come from the sample week until your own line produces, in Lab 4.

Before you move on, confirm:

- It runs in the explorer without schema errors.
- Filters use `_eq`, `_in`, `_gte` and relation filters rather than client-side filtering.

## Reflect

- Which query would have needed a join in SQL? How did you express it here?
- When would you aggregate on the server instead of summing in a screen?

## Stuck?

Compare your work with the reference build:

- `solution/flows/system/mesDevCourseSysOeeShiftRollup.json` (its query nodes are worked examples)

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseSysOeeShiftRollup.json` for `System 01 - OEE Shift Rollup`

The AI prompt for this lab is in [`prompts/lab-02.md`](../../prompts/lab-02.md).
