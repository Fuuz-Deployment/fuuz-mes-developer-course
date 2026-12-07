---
title: Build the release flow
minutes: 35
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/03-work-orders/03-release-flow.png
shot:
  show: Flow designer for Screen 01 - Release Work Orders, Request through Response with the check, the two mutations and a comment node over each part.
  highlight: The If/Else that refuses an order that is not Planned.
check: l03.flow
---
A Screen flow runs when a screen calls it and answers that screen. This one refuses anything but a Planned order,
then does the three things release means on Line 1.

## Steps

1. Click **Open Data Flows**, then **New**, with **Name it exactly**.
2. Build it left to right:
   1. **Request**: the screen sends `{ workOrderId }` and the signed-in user as `$metadata.user.id`.
   2. **Query** the order with its status, product and quantity.
   3. **If/Else**: continue only when the status is `Planned`. The false branch ends in a **Response** with the
      reason, so the screen can show it.
   4. **Mutate**: create the order's `WorkOrderProcess` with id `<order number>-10` and process `Default`, then a
      distribution of the full quantity to workunit `M2` with id `<order number>-10-M2`, a name, and status
      `Released`. Fixed ids make a second release update the same records instead of adding new ones.
   5. **Mutate**: set the status to `Released`.
   6. **Response** with the order number and the new status.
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

**Passed**: "Screen 01 - Release Work Orders is deployed and refuses an order that is not Planned."

## If it does not work

- **The screen spins forever**: a branch has no Response node. Every path must end in one.
- **Type is wrong**: the type cannot be changed. Delete the flow and create it again as Screen.
