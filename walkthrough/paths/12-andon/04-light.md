---
title: Drive the light and notify
minutes: 15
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
   open. The priority is in the `AndonReason`'s `customData`.
4. Write it as in Lab 5: a **Mutate** node calling `executeDeviceFunction` with the function `opcuaWrite` and one
   write `{ nodeId, value, dataType }` to `AndonLight` in the machine's `Mes` folder as a `String`. Find the folder as
   Document 01 does, from the machine's heartbeat subscription: `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mes/AndonLight` for M2.
5. Create the channel that says who hears about a call. In the menu, open **App Management**, **Notifications** and press
   **+**. Name it `Andon Calls`, keep **Send Email** on, and give the **Input Schema** four required strings: `callId`,
   `machine`, `reason` and `link`. Paste this **Email Template**. It returns the message
   as one piece of HTML; Fuuz writes the subject from the channel's name:

   ```
   "<p><b>" & machine & "</b> needs " & $lowercase(reason) & ".</p>" &
   "<p><a href='" & link & "'>Open the call to acknowledge or resolve it</a></p>"
   ```

6. Open the channel. On **Notification Channel Recipients**, press **+** and pick yourself under **Users**. For someone
   without a Fuuz user, type an address such as `example@example.com` under **Email Addresses**. A plant would pick a role
   here, so the list follows the people on shift.
7. Back in the flow, on a new call only: a **Query** node on the **System** API gets the web address with
   `{ enterprise(first: 1) { edges { node { domain } } } }`. Then a **Send Notification** node on `Andon Calls` sends one
   item with `callId`, `machine`, `reason` and this `link`, where `$callId` is the new call's id:

   ```
   "https://" & enterprise.edges[0].node.domain & "/screen/andonBoard?parameters.callId=" & $callId &
     "&tenant=" & $state.metadata.tenantId
   ```

   You build that screen in the next step.
8. Give two calls raised at the same moment a notification each. Between the new-call check and the **Query** node, add a
   **Mutex Lock** node with the Resource ID `"notify/andonCalls"`, a **Lock TTL** of `120000`, **Lock Retries** 1000 and
   **Throw Error When Lock Not Acquired** on. The key is the channel's, so every call waits its turn; a key made from the
   call's id would never make one wait. After **Send Notification**, add:
   - a **Merge Context** node with `{ "sentAt": $millis() }`, the time the notification went out;
   - a **Delay** node of `1100` milliseconds, because Fuuz numbers a channel's notifications by the second;
   - a **Query** node that looks for a `notificationCommunication` whose `message` contains the call's id;
   - an **If/Else** node on `$exists(notificationCommunication.edges[0].node.id) or $millis() - $state.context.sentAt > 60000`: true goes to a **Mutex Unlock** node,
     false goes back to the **Delay**. Fuuz sends notifications in the background, so the next call goes only after this
     one is recorded. The minute keeps a notification that is
     never recorded from holding up the calls after it.

   Put a **Try/Catch** node right after the lock, with a **Log** node on its catch branch that also goes to **Mutex
   Unlock**, so a failed send doesn't hold up the next call.
9. Add comment nodes, save and deploy. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device function | Function | `opcuaWrite` on `simsFoodPlantOpcua` |
| Notification channel | Name | `Andon Calls` |
| Data flow | Name | `Core Ext 02 - Andon Light And Notify` |

## You should see

**Passed**: "Core Ext 02 - Andon Light And Notify is deployed and active."

## If it does not work

- **No email**: check that you're on the channel's **Notification Channel Recipients** tab, that **Send Email** is on, and
  that the node sends all four values with the names in the input schema.
