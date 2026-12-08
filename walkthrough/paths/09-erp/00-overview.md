---
lab: "9"
number: 9
labTitle: ERP integration
session: 5
day: 5
labMinutes: 60
summary: ERP owns the order and the MES owns what happened to it. Pull orders from the mock ERP into Core's WorkOrder, post completions back, and make both safe to run twice.
sims: [mock-erp]
packages: [MES Core]
prereqs: [l03.all]
checkpoint: Three ERP orders appear in Core as Planned, a second pull adds no duplicates, and completing one posts it back to the ERP and stamps erpSyncedAt.
title: What you will build
minutes: 3
check: self.read
homework: true
---
| Flow | Type | Job |
|---|---|---|
| `Integration 01 - ERP Work Order Pull` | Integration, every 5 minutes | Reads released orders from the ERP and upserts Core `Product` and `WorkOrder` (status Planned) by the ERP number |
| `Integration 02 - ERP Completion Post` | Integration, on a work order reaching Complete | Posts good and scrap quantities to the ERP; stamps `integrationData.erpSyncedAt` only when the ERP accepts it |

> **From your world.** Middleware jobs and connectors with mapping in a separate tool become one connection and two
> flows, with the mapping in JSONata next to the logic that uses it.
