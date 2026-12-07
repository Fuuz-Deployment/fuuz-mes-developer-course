---
title: Build the release screen
minutes: 25
page: screens
deepLink: /system/configuration/screens
routeConfirmed: true
screenshot: shots/03-work-orders/04-release-screen.png
shot:
  show: Screen designer for WorkOrderList, a table of Planned orders and the Release button's action.
  highlight: The Release button's flow action.
check: l03.screen
---
## Steps

1. Create the screen in **Name it exactly**.
2. Add a table bound to `WorkOrder`, filtered to status `Planned`, with columns number, product and quantity. Tables
   read `edges`; every column needs a `dataPath` and a `label`.
3. Add a **Release** button on each row. Its action runs `Screen 01 - Release Work Orders` with the row's id, shows
   the answer in a snackbar, then refreshes the table.
4. Save and deploy, open the screen, and release `WO-LAB3-01`.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Screen | Name | `WorkOrderList` |
| Screen | Module | `mesDevCourse` |

## You should see

**Passed**: "WO-LAB3-01 is Released with a distribution to M2." Open it again in Core's Work Order Management: the
process and distribution are there, created by your flow.
