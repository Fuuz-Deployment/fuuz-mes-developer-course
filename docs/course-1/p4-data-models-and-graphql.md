# P4. Data Models and GraphQL Basics

**About 90 minutes · Self-paced · Hands-on in your application**

## Start here

A supervisor asks: "Which stops on Line 1 this week lasted longer than ten minutes, and what were they?" In a SQL-backed MES you'd design two tables, add a foreign key, write a stored procedure or a named query, then expose it to a screen. In Fuuz you design the two models, and the question is already answerable.

In this module you'll prove that to yourself with a small practice model.

## What you'll be able to do

- Create a data model with typed fields, a relation and an index.
- Query it in the GraphQL explorer with filters, ordering, paging and a nested relation.
- Create and update records with mutations.

## 1. What a data model gives you

A Fuuz data model declares a kind of record: its fields and their types, its relations to other models, and its rules, such as indices, sequences and triggers. Save the model and Fuuz does three things for you:

- stores its records, in MongoDB, with the relations enforced by Fuuz's ORM layer;
- generates a GraphQL query for it, with filtering, ordering and paging;
- generates create, update and delete mutations.

P0c explained why this matters: the ORM makes the data relational and graphed, so one query can walk from a stop to its line to the line's site.

## 2. Build two practice models

You'll build a line and the stops that happen on it. Use these exact names so the checks in the quiz make sense.

**PracticeLine**

| Field | Type | Notes |
| --- | --- | --- |
| `code` | String, required | Unique index on this field |
| `name` | String, required | |

**PracticeStop**

| Field | Type | Notes |
| --- | --- | --- |
| `startTime` | DateTime, required | |
| `durationMinutes` | Float | |
| `reason` | String | |
| `practiceLineId` | ID, required | The key |
| `practiceLine` | Relation to `PracticeLine` | Uses `practiceLineId` |

Relations come in pairs: the key field that stores the related record's id, and the relation field that lets a query walk to it. You'll see it on every relation in MES Core (`workcenterId` and `workcenter`, `areaId` and `area`, and so on) and use it in Lab 1 to relate your own models to Core's `Workunit`.

> **From your world.** `practiceLineId` is your foreign key column. The `practiceLine` relation is the join you'd otherwise write in every query, declared once.

## 3. Put data in

Open the GraphQL explorer. Mutations take a `payload` array, so you can create one record or a hundred in one call.

```graphql
mutation {
  createPracticeLine(payload: [{ create: { code: "L1", name: "Line 1 Packaging" } }]) { id code }
}
```

Copy the returned `id`, then create three stops on that line, with durations of 4, 12 and 25 minutes and reasons of your choice.

```graphql
mutation ($line: ID!) {
  createPracticeStop(payload: [
    { create: { practiceLineId: $line, startTime: "2026-12-07T08:10:00Z", durationMinutes: 4, reason: "Jam" } }
  ]) { id }
}
```

## 4. Ask the supervisor's question

```graphql
query {
  practiceStop(
    where: { durationMinutes: { _gt: 10 } }
    orderBy: [{ field: startTime, direction: desc }]
    first: 20
  ) {
    edges { node { startTime durationMinutes reason practiceLine { code name } } }
  }
}
```

Notice three things:

- The filter runs on the server. Use operators such as `_eq`, `_in`, `_gt`, `_gte` and `_isNull` rather than filtering in a screen.
- Results come back as `edges` with a `node` per record, which is how the API pages.
- `practiceLine { code name }` walks the relation. No join.

## 5. Change data

Updates name the record with `where` and the new values with `update`:

```graphql
mutation ($id: ID!) {
  updatePracticeStop(payload: [{ where: { id: $id }, update: { reason: "Infeed jam" } }]) { id reason }
}
```

## Try it

1. Page through stops two at a time with `first: 2`, then fetch the next page with the `after` cursor from the last edge.
2. Try to create a second line with code `L1`. What does the unique index do?
3. Write the query a screen would use to list all stops for line `L1`, newest first.

Keep your practice models. Your instructor reviews them at the start of Day 1.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- A model declares fields, relations and rules; Fuuz generates the API.
- Relations are a key field plus a relation field.
- Filter, order and page on the server, and walk relations instead of writing joins.

**Go deeper:** the **Fuuz Data Modeling** course in this LMS.
