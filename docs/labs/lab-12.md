# Lab 12: Extend MES Core and ship: andon call

**Session 6 · 90 min, live · Data Models, Screen flows, Document flows, Edge Gateway, Screens, Packages**

## The situation

An andon call is one of the first features a plant asks for after go-live. Operators call for help with one button on the station they already use; supervisors and responders work the calls from an andon board. You add both on top of MES Core, in your own module, so Core can still be upgraded. Then you decide where else your own plant would extend Core.

**What you'll build:** Add a common MES feature on top of MES Core without touching Core's own objects, package it, and decide where else your plant would extend Core.

> **From your world.** Andon at your plant might be a stack light and a phone list. Here it's a record with response and resolution times, a light the MES drives, and a notification to the right people.

## Start by hand

Create the `AndonCall` model in your own module, including its update trigger that stamps response and resolution times. Then fill in the first three rows of `docs/labs/fit-gap-worksheet.md` for your own plant.

## Build it

1. Create the `mesDevCourseAndon` module and the `andonCallNumber` sequence (type `Int`). Create `AndonCall` in that module, related to MES Core's `Workunit` (a machine or station) and `AndonReason` (the kind of help). It keeps who raised, acknowledged and resolved the call (`raisedByUserId`, `acknowledgedByUserId`, `resolvedByUserId`), when, and a `resolutionNote`. Each Core andon reason keeps its priority, light color and response target in `customData`; the seed has them.
2. Build `Core Ext 01 - Andon Call Actions` (raise, acknowledge, resolve, and no duplicate pages). The screens send it `ACTION` as `raise`, `acknowledge` or `resolve`.
3. Drive the stack light with the OPC UA driver's `opcuaWrite` function on `Mes/AndonLight` in the machine's `Mes` folder on the Food plant simulator; watch it change on the simulator's Tags page. Core's `WorkunitDevice` already links each workunit to its device, so no model gains a field. Then build `Core Ext 02 - Andon Light And Notify`: the highest-priority open call sets the light, and a new call goes to a notification channel.
4. Say who hears about a call with a **Notification Channel**, so nobody edits a flow to add a responder. In **App Management**, **Notifications**, create `Andon Calls` with the input schema and email template in `solution/setup/NotificationChannel.json`. On its **Notification Channel Recipients** tab, press **+** and pick yourself under **Users**, or type an address such as `example@example.com` under **Email Addresses**. In `Core Ext 02`, a **Send Notification** node sends the call's id, machine, reason and a link: `https://<enterprise domain>/screen/andonBoard?parameters.callId=<call id>&tenant=<tenant id>`. Read the domain from the System API's `enterprise` and the tenant from `$state.metadata.tenantId`, so the link still works after you install the package somewhere else. Put a **Mutex Lock** node (Resource ID `"notify/andonCalls"`) before the domain query, with a **Lock TTL** of 120,000 ms and 1,000 retries. After the send, a **Merge Context** that keeps `sentAt` as `$millis()`, a **Delay** of 1,100 ms, a **Query** for the `notificationCommunication` whose `message` contains the call's id, and an **If/Else** that goes to a **Mutex Unlock** once it is there or a minute has passed, and back to the delay otherwise, so two calls raised at the same moment each get their own notification. The minute keeps a notification that is never recorded from holding up the calls after it. A **Try/Catch** after the lock, with its catch branch logging the error and going to the unlock, keeps a failed send from holding up the next call.
5. Build the `AndonCallButton` widget screen: one big tile per active andon reason, most urgent first (`customData.priority`). Tapping a tile raises a call for that reason on this workunit and the tile reads CALLED; once a responder acknowledges it reads ON THE WAY in green, and a second tap clears the call at the station. The widget reads the workunit from `$metadata.urlParameters.workunitId` and passes `$metadata.user.id` to the flow as the person raising the call.
6. Now change the Machine Control Panel without editing it, with an **Application Substitute**: a copy that Fuuz opens wherever the original is used, while the original stays as it came. Open the panel in the Screen Designer, choose **File**, **Create Substitute** and confirm. You're now in a new screen, `Machine Control Panel - Substitute`. In **File**, **Edit Properties**, change its module to `MES Developer Course Andon`, so your package includes it. The change is stored when you save the screen.
7. In the substitute, hide the tiles your widget replaces: they raise MES Core andon requests, and yours raises your own calls. In **Structure**, search for `AndonTiles` and select the container around it, `Container61`. In **Properties**, turn on **Hide** under **Behavior**. Clear the search.
8. Add your widget. From **Elements**, drag a **Widget** onto the canvas and pick **Andon Call**; the list has only screens with **Usable as Widget** turned on. In **Properties**, set **System Name** to `AndonCallWidget`, press the `</>` button beside **Screen Parameters** and enter `{ "workunitId": $metadata.urlParameters.id }`. Then, in **Structure**, drag the widget by its handle onto `Container62`, right below `Container61`. That puts it in the **Andon** sheet, which the panel's **ANDON** button opens. In your widget, name the open-call form `StationCalls` (data `{ open: [...] }`): the panel closes the sheet when it changes.
9. Save and deploy the substitute. When Fuuz asks whether to create a route first, choose the **X**: a substitute uses the original's route. Open M2's control panel the usual way and press **ANDON**: you see your tiles. In **App Designer**, the original now has a purple dot, which means substituted.
10. Go back, then forward again. In the substitute's **File**, **Edit Properties**, turn off **Active** and save, accepting the new version number: M2's link opens the original again. Turn **Active** back on and save. Neither needs a deploy. That switch is your way out if a change goes wrong on the floor.
11. Build the `AndonBoard` screen for supervisors and responders: counts of calls waiting, answered and past their response target, then every open call as a card edged in its light color, oldest first, with Acknowledge and Resolve on the card. Resolve asks what was done in a form step before it calls the flow. The email's link opens the board with `$metadata.urlParameters.callId`: when it's there, show only that call, ready to resolve.
12. Package the module in **Package Definitions**: your model, sequence, module, notification channel, two flows and three screens, the substitute included. Leave the channel's recipients out: each environment has its own. On the module and the sequence, set **Insert Before** to **DataModel**, so they're installed before the model that uses them. The linter lists `Workunit`, `AndonReason`, the module group and the original panel as not selected. Leave them out: they come with MES Core and the course package. Install your package in your QA environment, which needs those two first. If your application has only a Build environment, export the `.fuuz` file and check that it holds only your module's models, flows and screens.
13. Finish the fit-gap worksheet: for each area of your plant, adopt Core as is, extend it the way you just did, or build your own, and why.

## Check your work

**Checkpoint.** CP12: tapping MAINTENANCE in the Andon sheet on M2's control panel turns its light RED and emails you a link that opens the call; acknowledging it on the andon board makes it flash and shows ON THE WAY on the control panel; resolving turns it off and records response and resolution times. The package installs cleanly in QA, and your fit-gap worksheet has a decision and reason on every row.

Before you move on, confirm:

- No Core model or flow was edited, and neither was the Machine Control Panel: its substitute differs from it in only two places, the added Screen Widget and the hidden tiles.
- A second press of the same call doesn't page twice.
- A workunit with no primary `WorkunitDevice` (M3) still shows calls on the board without trying to write a light.
- The package contains only your module.

## Reflect

- What would you measure from andon response times after a month, and who would act on it?
- What made it possible to add this feature without editing Core?
- After an update of the course package, how would you find out whether your substitute misses something the new panel has?
- Which row of your fit-gap worksheet would you build first?

## Stuck?

Compare your work with the reference build:

- `solution/core-extension/data-models/AndonCall.json`
- `solution/setup/Sequence.json`
- `solution/setup/NotificationChannel.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonActions.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonLight.json`
- `solution/core-extension/screens/AndonCallButton.json`
- `solution/core-extension/screens/AndonBoard.json`
- `docs/labs/fit-gap-worksheet.md`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/models/AndonCall.graphql`
- `solution/import/flows/mesDevCourseCoreAndonActions.json` for `Core Ext 01 - Andon Call Actions`
- `solution/import/flows/mesDevCourseCoreAndonLight.json` for `Core Ext 02 - Andon Light And Notify`
- `solution/import/screens/AndonCallButton.json`
- `solution/import/screens/AndonBoard.json`

The AI prompt for this lab is in [`prompts/lab-12.md`](../../prompts/lab-12.md).
