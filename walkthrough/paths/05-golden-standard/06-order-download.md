---
title: Send the order to the PLC
minutes: 12
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l05.orderDownload
---
The standard allows the MES to write only order context and handshakes (G7, G8). When an order is loaded on M2, the
PLC gets its number, product and ideal cycle time, and acknowledges.

## Steps

1. On `line1Opcua`, add the device function `writeOrderContext`: write `Order.Number`, `Order.Product` and
   `Order.IdealCycleTime` for M2, then set `Mes.OrderReq`.
2. Create `Document 02 - Order Download Handshake`, triggered when a distribution is loaded on M2.
3. Read the order and product, find M2's device through Core's `WorkunitDevice`, and run `writeOrderContext`.
4. Add comment nodes. Save and deploy.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device function | Id | `writeOrderContext` on `line1Opcua` |
| Data flow | Name | `Document 02 - Order Download Handshake` |
| Data flow | Type | `Document` |

## You should see

**Passed**: "Document 02 is deployed and writeOrderContext is defined."
