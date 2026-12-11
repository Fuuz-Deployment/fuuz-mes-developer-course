---
title: Pull orders into Core
minutes: 20
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l09.pull
---
## Steps

1. Write the field mapping from an ERP order to Core's `WorkOrder` on paper first: number, product, quantity, due date.
2. Create `Integration 01 - ERP Work Order Pull`. GET `/workorders?status=RELEASED` from `MockERP`, map in JSONata, upsert `Product` by
   code and `WorkOrder` by number with status `Planned`.
3. Add comment nodes. Save, deploy, schedule every 5 minutes, and run it once by hand. Then run it again.
4. Click **Check my work**.

## You should see

**Passed**: "Three ERP orders are in Core as Planned, with no duplicates after two runs."
