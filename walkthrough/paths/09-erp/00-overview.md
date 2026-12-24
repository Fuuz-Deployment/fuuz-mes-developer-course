---
lab: "9"
number: 9
labTitle: ERP integration
session: 5
day: 5
labMinutes: 60
summary: ERP owns the order and the MES owns what happened to it. Pull orders from the SAP S/4HANA simulator into Core's WorkOrder, post completions back, and make both safe to run twice.
sims: [sap-s4hana]
packages: [MES Core, Plant Sim SAP S-4HANA]
prereqs: [l03.all]
checkpoint: The released SAP orders appear in Core as Planned, a second pull adds no duplicates, and completing one posts it back to the ERP and stamps erpSyncedAt.
title: What you will build
minutes: 3
check: self.read
homework: true
---
| Flow | Type | Job |
|---|---|---|
| `Integration 01 - ERP Work Order Pull` | Integration, every 5 minutes | Reads released orders from the ERP and upserts Core `Product` and `WorkOrder` (status Planned) by the ERP number |
| `Integration 02 - ERP Completion Post` | Integration, when a work order is Complete and its run has ended | Confirms good and scrap quantities on the SAP order; stamps `customData.erpSyncedAt` only when the ERP accepts it |

> **From your world.** Middleware jobs and connectors with mapping in a separate tool become one device and two
> flows, with the mapping in JSONata next to the logic that uses it.
