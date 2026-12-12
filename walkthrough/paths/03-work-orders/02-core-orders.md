---
title: Create an order in Core
minutes: 15
page: coreWorkOrders
deepLink: /system/configuration/screens/workOrderManagementV2
routeConfirmed: true
screenshot: shots/03-work-orders/02-core-orders.png
shot:
  show: Core's Work Order Management with the new order WO-LAB3-01 in status Planned.
  highlight: The new order and its status.
check: l03.order
---
Start where a supervisor does: the order list.

## Steps

1. Click **Open Work Order Management**, then **Design**. In the designer, choose **Designer**, **Run Screen** to use it
   (or **View**, **Toggle Preview**, Alt+2). Change nothing in the design itself.
2. Create an order with **Name it exactly**.
3. Open it. Note what Core asks for that the ERP will later fill in (Lab 9), and that it has no process and no
   distribution yet.
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Work order | Number | `WO-LAB3-01` |
| Work order | Product | `SPARK-12` |
| Work order | Quantity | `500` |
| Work order | Status | `Planned` |

## You should see

**Passed**: "WO-LAB3-01 is Planned for SPARK-12."
