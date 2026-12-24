---
title: Build the release screen
minutes: 25
page: screens
deepLink: /system/configuration/screens
routeConfirmed: true
screenshot: shots/03-work-orders/04-release-screen.png
shot:
  show: WorkOrderList with the filter row, the order table with colored statuses and one order selected, and Release selected enabled.
  highlight: The Release selected button.
check: l03.screen
---
## Steps

1. Create the screen in **Name it exactly**.
2. Add one card that grows to fill the page. In it, put a filter form (status, product and ERP order) with a
   **Search** button, and under it a table bound to `WorkOrder` that takes that form as its filter. Columns: order
   number, ERP order, product, status, quantity and scheduled start. Tables read `edges`; every column needs a
   `dataPath` and a `label`. Color the status column with a style transform on `data.workOrderStatus.name`.
3. Turn on multiple selection, and add a **Release selected** button at the end of the filter row. It is disabled
   while `$count($components.WorkOrderTable.selectedRows) = 0`. Its action runs `Screen 01 - Release Work Orders`
   with `{ "ids": [$components.WorkOrderTable.selectedRows.id] }`, then refreshes the table with `fn.search()`.
4. Optional: add an action column with an **Open** icon that navigates to `/mesDevCourse/workOrders/` and
   `$$.rowData.id`, for the `WorkOrderDetail` screen in the lab guide.
5. Keep the screen's padding and gaps at 16 px, and let the table's columns add up to the card's width so no blank
   strip is left on the right.
6. Save and deploy. Close the offer to create a route, because it picks a path of its own
   (`/mesDevCourse/mesDevCourse/workOrderList`). Create the route in **Routes** (`/system/configuration/routes`) with
   the path in **Name it exactly**. Open the screen, filter to `Planned`, select `WO-LAB3-01` and click **Release selected**.
7. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Screen | Name | `WorkOrderList` |
| Screen | Module | `mesDevCourse` |
| Route | Path | `/mesDevCourse/workOrders` |
| Route for `WorkOrderDetail` | Path | `/mesDevCourse/workOrders/:id` |

## You should see

**Passed**: "WO-LAB3-01 is Released with a distribution to M2." Open it again in Core's Work Order Management: the
process and distribution are there, created by your flow.
