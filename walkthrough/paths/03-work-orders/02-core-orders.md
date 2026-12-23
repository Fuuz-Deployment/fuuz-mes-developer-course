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
2. Click the **+** tab and choose the product strategy `SPARK-12-LINE1`. Note what Core asks for that the ERP will
   later fill in (Lab 9). Don't create the order here: Core's form numbers orders itself (`WO000001`), and these labs
   look for a number you choose.
3. Open the API Explorer (`/system/businessIntelligence/graphiQL`) and create the order the way an integration does:

   ```graphql
   mutation {
     createWorkOrder(payload: [{ create: {
       id: "WO-LAB3-01", number: "WO-LAB3-01", productId: "SPARK-12",
       quantity: 500, workOrderStatusId: "Planned", active: true
     } }]) { id number }
   }
   ```

4. Go back to Work Order Management, search, and open the new order. It has no process and no distribution yet: your
   release flow adds them in the next step.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Work order | Number | `WO-LAB3-01` |
| Work order | Product | `SPARK-12` |
| Work order | Quantity | `500` |
| Work order | Status | `Planned` |

## You should see

**Passed**: "WO-LAB3-01 is Planned for SPARK-12."
