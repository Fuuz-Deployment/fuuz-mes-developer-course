---
title: Build the call actions
minutes: 12
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l12.actions
---
## Steps

1. Create `Core Ext 01 - Andon Call Actions` (Screen) in `mesDevCourseAndon`.
2. Route on the request's `ACTION`: `raise`, `acknowledge` or `resolve`, in lowercase.
   - `raise` receives `workunitId`, `andonReasonId`, `comment` and `userId`.
   - `acknowledge` receives `andonCallId` and `userId`.
   - `resolve` receives `andonCallId`, `resolutionNote` and `userId`.

   Tell the user the result, for example with a **Snackbar** node, and end in a **Response**.
3. On `raise`, look for an open call for the same workunit and reason first. If there is one, answer with it instead
   of creating a second.
4. Add comment nodes. Save and deploy. Click **Check my work**.

## You should see

**Passed**: "Core Ext 01 raises once for a repeated press."
