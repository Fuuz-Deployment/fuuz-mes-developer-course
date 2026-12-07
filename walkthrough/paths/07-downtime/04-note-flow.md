---
title: Ask for a note only on unplanned stops
minutes: 25
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l07.noteFlow
---
## Steps

1. Create `Document 01 - Unplanned Stop Note`, triggered when a `WorkunitStateHistory` row is created.
2. **If/Else**: continue only when the new state's category is Unplanned Downtime and no stop is already open on that
   workunit (the second-fault case from your table).
3. Mark the row as needing a note, and show it on the control panel for the operator to fill in.
4. Add comment nodes. Save and deploy.
5. Raise a jam on M3 from the simulator page and add a note on M3's control panel.
6. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `Document 01 - Unplanned Stop Note` |
| Data flow | Type | `Document` |

## You should see

**Passed**: "M3's jam asked for a note, and a changeover did not."
