---
title: Post completions back
minutes: 20
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l09.post
---
## Steps

1. Create `Integration 02 - ERP Completion Post` with two Data Changes triggers: `WorkOrder` updates and
   `ProductionSetupOutput` deletes. Core sets an order `Complete` by itself when its quantity is reached, often while the
   machine still runs it. Go on only when the order is `Complete` and no machine has it loaded, so the count is final,
   and lock the order so SAP never gets two confirmations.
2. Sum its good and scrap from `ProductionHistory`. Read the SAP order's operations, fetch a CSRF token (a GET with
   `x-csrf-token: Fetch`), and POST a final confirmation of the last operation to `ProdnOrdConf2` in
   `API_PROD_ORDER_CONFIRMATION_2_SRV`, with the token and the yield and scrap quantities.
3. On success, set `customData.erpSyncedAt`. On an error, leave it unset and log the reason.
4. Add comment nodes. Save and deploy.
5. Release, load and run one of the ERP orders until its quantity is reached, then press **End Run** and **Order
   Finished**. (An order finished short stays In Process: set it to Complete in Core.) Click **Check my work**.

## You should see

**Passed**: "SAP has a confirmation for the order and the order has erpSyncedAt."
