---
title: Drive the light and notify
minutes: 12
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l12.light
---
## Steps

1. On `line1Opcua`, add the device function `setAndonLight`: write its `light` input to M1's or M2's
   `Mes.AndonLight`.
2. Create `Core Ext 02 - Andon Light And Notify` (Document), on `AndonCall` created or updated.
3. Find the workunit's primary device through Core's `WorkunitDevice`. Only `line1Opcua` has `setAndonLight`: for M3
   and M4, skip the light and carry on.
4. Set the light from the highest-priority open call: red for open, flashing for acknowledged, off when none is open.
   The priority and responders' emails are in the `AndonReason`'s `customData`.
5. On a new call, email the reason's responders. Add comment nodes, save and deploy. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device function | Id | `setAndonLight` |
| Data flow | Name | `Core Ext 02 - Andon Light And Notify` |

## You should see

**Passed**: "Core Ext 02 is deployed and setAndonLight is defined."

## If it does not work

- **No email**: your address is not in the reason's responders. Edit the `AndonReason`'s `customData`.
