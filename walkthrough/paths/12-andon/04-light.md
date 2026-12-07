---
title: Drive the light and notify
minutes: 12
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l12.light
---
## Steps

1. Create `Core Ext 02 - Andon Light And Notify` (Document), on `AndonCall` created or updated.
2. Find the workunit's primary device through Core's `WorkunitDevice`. With none (M3 and M4), skip the light and
   carry on.
3. Work out the light from the highest-priority open call: red for open, flashing for acknowledged, off when none is
   open. The priority and responders' emails are in the `AndonReason`'s `customData`.
4. Write it as in Lab 5: a **Mutate** node calling `executeDeviceFunction` with the function `opcuaWrite` and one
   write `{ nodeId, value, dataType }` to the machine's `Mes.AndonLight` as a `String`. The node id comes from the
   workunit's edge path in `EdgeMachine`: `ns=2;s=demo.plant1.line1.m2.Mes.AndonLight`.
5. On a new call, email the reason's responders. Add comment nodes, save and deploy. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device function | Function | `opcuaWrite` on `line1Opcua` |
| Data flow | Name | `Core Ext 02 - Andon Light And Notify` |

## You should see

**Passed**: "Core Ext 02 - Andon Light And Notify is deployed and active."

## If it does not work

- **No email**: your address is not in the reason's responders. Edit the `AndonReason`'s `customData`.
