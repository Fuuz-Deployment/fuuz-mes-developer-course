---
title: Post completions back
minutes: 20
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l09.post
---
## Steps

1. Create `Integration 02 - ERP Completion Post`, triggered when a `WorkOrder` changes to status `Complete`.
2. Sum its good and scrap from `ProductionHistory` and POST them to `/workorders/{number}/completion`.
3. On success, set `integrationData.erpSyncedAt`. On an error, leave it unset and log the reason.
4. Add comment nodes. Save and deploy.
5. Release, load, run and complete one of the ERP orders. Click **Check my work**.

## You should see

**Passed**: "The ERP received the completion and the order has erpSyncedAt."
