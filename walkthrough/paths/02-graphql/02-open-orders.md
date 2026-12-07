---
title: Open orders, newest first
minutes: 15
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
screenshot: shots/02-graphql/02-open-orders.png
shot:
  show: API Explorer with the open orders query, its variables and a result.
  highlight: The _in filter on the status code.
check: l02.openOrders
---
> **On your own after Session 1.** Your instructor runs the first query with you at the end of the session; you build all three before Session 2. **Check my work** tells you when each one is done.

An order's status is a relation to Core's `WorkOrderStatus`. Filter on its id, `workOrderStatusId`, and `_in`
keeps the list of open statuses on the server.

## Steps

1. Open the API Explorer and write a `workOrder` query that returns `number`, `product { code name }` and
   `workOrderStatus { id }`, filtered to the open statuses `Planned`, `Released` and `InProcess` and ordered by
   `createdAt`, newest first.
2. Use `first: 20` and read `pageInfo { hasNextPage endCursor }`. Run it again with `after` set to the cursor.
3. Save it as `mesDevCourseOpenOrders` in module `mesDevCourse`.
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Saved query | Name | `mesDevCourseOpenOrders` |
| Saved query | Module | `mesDevCourse` |

## You should see

**Passed**: "mesDevCourseOpenOrders runs and filters with _in on the server."

## If it does not work

- **Every order comes back**: the filter is on the wrong field. Filter on `workOrderStatusId: { _in: ["Planned", "Released", "InProcess"] }`.
- **Nothing comes back**: the application has no open orders yet, or a status id is misspelled. The ids have no
  spaces: `InProcess`, not `In Process`.
