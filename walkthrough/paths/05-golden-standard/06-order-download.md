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

1. Create `Document 01 - Order Download Handshake`, triggered when a distribution is loaded on M2.
2. Read the order and its product. Find M2's primary device through Core's `WorkunitDevice`, and M2's edge path in
   `EdgeMachine`.
3. Add an **Execute Device Function** node on that device with the function `opcuaWrite`. Its request is a list of
   writes, each `{ nodeId, value, dataType }`: `Order.Number` and `Order.Product` as `String`,
   `Order.IdealCycleTime` as `Double`, then `Mes.OrderReq` as `Boolean` `true`. Each node id is the edge path in
   namespace 2, for example `ns=2;s=demo.plant1.line1.m2.Order.Number`.
4. Add comment nodes. Save and deploy.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device function | Function | `opcuaWrite` on `line1Opcua` |
| Data flow | Name | `Document 01 - Order Download Handshake` |
| Data flow | Type | `Document` |

## You should see

**Passed**: "Document 01 - Order Download Handshake is deployed and active."
