---
title: Build the release flow
minutes: 35
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/03-work-orders/03-release-flow.png
shot:
  show: Flow designer for Screen 01 - Release Work Orders, from Request through Refresh Table, with a comment node over each part.
  highlight: The Confirm Release step and the query that keeps only Planned orders.
check: l03.flow
---
A Screen flow runs when a screen calls it and answers that screen. This one takes the orders the supervisor
selected, asks them to confirm, releases only the ones that are Planned, and then refreshes the list.

## Steps

1. Click **Open Data Flows**, then the **+** button (Create), with **Name it exactly**.
2. Build it left to right:
   1. **Request**: the screen sends `{ ids: [...] }`, the selected order ids, and the signed-in user as
      `$metadata.user.id`.
   2. **Set Context**: keep the ids.
   3. **If Else** "Anything Selected?": when the list is empty, end in a **Snackbar** that tells the supervisor to
      select an order.
   4. **Confirm Release**: ask the supervisor to confirm before anything changes.
   5. **Query** the selected orders that are `Planned`, with product and quantity. An order in any other status is
      left out, so a second release changes nothing.
   6. **JSONata** (Scripts) "Build Operation And Dispatch": for each order, a `WorkOrderProcess` with id
      `<order number>-10` and process `Default`, and a distribution of the full quantity to workunit `M2` with id
      `<order number>-10-M2`, a name, and status `Released`. Fixed ids make a second release update the same
      records instead of adding new ones.
   7. **Mutate** "Release": write the processes and distributions, and set each order's status to `Released`.
   8. **Snackbar** "Released" with the order numbers, and **Refresh Table** so the list shows the new status.
3. Add a **comment** node over each part that says what it does and why.
4. Save, then **Deploy**.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `Screen 01 - Release Work Orders` |
| Data flow | Type | `Screen` |
| Data flow | Module | `mesDevCourse` |
| Work order process | Id | `WO-LAB3-01-10` |
| Distribution | Id | `WO-LAB3-01-10-M2` |

## You should see

**Passed**: "Screen 01 - Release Work Orders is deployed and active."

## If it does not work

- **Nothing happens when you press Release**: a branch ends without telling anyone. End every path in a **Snackbar** or
  a **Response**, including "nothing selected".
- **Released orders are released again**: the query is missing the `Planned` filter.
- **Type is wrong**: the type cannot be changed. Delete the flow and create it again as Screen.
