---
title: Pull orders into Core
minutes: 20
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l09.pull
---
## Steps

1. Write the field mapping from an SAP production order to Core's `WorkOrder` on paper first: number, product, quantity, start date.
2. Create `Integration 01 - ERP Work Order Pull`. In a JSONata transform, call `$executeDeviceFunction` on
   `simsSapS4` with the function `HTTPRequest` to GET
   `/sap/opu/odata/sap/API_PRODUCTION_ORDER_2_SRV/A_ProductionOrder_2` for plant 1000 with its status expanded. Keep
   orders whose status includes `REL` and not `TECO` or `DLV`, map SAP materials 100001 and 100002 to `SPARK-12` and
   `SPARK-24`, and create the `WorkOrder`s that don't exist yet, by number, with status `Planned`.
3. Add comment nodes. Save, deploy, schedule every 5 minutes, and run it once by hand. Then run it again.
4. Click **Check my work**.

## You should see

**Passed**: "The released SAP orders are in Core as Planned, with no duplicates after two runs."
