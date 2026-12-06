# Lab 2: GraphQL for MES

**Day 1 · 60 min · GraphQL API**

## The situation

Screens and flows come later. First, prove you can get answers out of the data and put records in, using the API every screen, flow and integration will share.

**What you'll build:** Read and write MES data through the generated API before any screen exists.

> **From your world.** The GraphQL explorer is your query browser, but for an API that already knows every relation. Where you'd write a join, you nest a relation field.

## Start by hand

Write the open-orders query by hand in the GraphQL explorer.

## Build it

1. Query released and running orders for Line 1 with product and line names, newest first.
2. Page through production records with `first` and `after`.
3. Create a work order, update its status, then upsert an `OeeShiftResult` by `id`.
4. Aggregate good and scrap counts per work center for today.

## Check your work

**Checkpoint.** CP2: saved queries for open orders and today's totals return data.

Before you move on, confirm:

- It runs in the explorer without schema errors.
- Filters use `_eq`, `_in`, `_gte` rather than client-side filtering.

## Reflect

- Which query would have needed a join in SQL? How did you express it here?
- When would you aggregate on the server instead of summing in a screen?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/flows/system/mesDevCourseSysOeeShiftRollup.json (query examples)`

The AI prompt for this lab is in [`prompts/lab-02.md`](../../prompts/lab-02.md).
