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
   `EdgeMachine`. The machine's `Mes` folder is where its heartbeat subscription points: read the subscription whose
   id is the edge path with dots plus `.Health.Heartbeat`, and drop `Heartbeat` from its node id.
3. Add a **Mutate** node that calls the `executeDeviceFunction` mutation on that device with the function
   `opcuaWrite`. Its request is a list of writes, each `{ nodeId, value, dataType }`: `OrderNumber` and
   `OrderProduct` as `String`, `OrderIdealCycleTime` as `Float`, then `OrderReq` as `Boolean` `true`, each in that
   `Mes` folder: `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mes/OrderNumber`.
   The Execute Device Function node can't build that list, so the Mutate node does the call.
4. Add comment nodes. Save and deploy.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device function | Function | `opcuaWrite` on `simsFoodPlantOpcua` |
| Data flow | Name | `Document 01 - Order Download Handshake` |
| Data flow | Type | `Document` |

## You should see

**Passed**: "Document 01 - Order Download Handshake is deployed and active."
