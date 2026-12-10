# Lab 12: Extend MES Core and ship: andon call

**Session 6 · 90 min, live · Data Models, Screen flows, Document flows, Edge Gateway, Screens, Packages**

## The situation

An andon call is one of the first features a plant asks for after go-live. Operators call for help with one button on the station they already use; supervisors and responders work the calls from an andon board. You add both on top of MES Core, in your own module, so Core can still be upgraded. Then you decide where else your own plant would extend Core.

**What you'll build:** Add a common MES feature on top of MES Core without touching Core's own objects, package it, and decide where else your plant would extend Core.

> **From your world.** Andon at your plant might be a stack light and a phone list. Here it's a record with response and resolution times, a light the MES drives, and a notification to the right people.

## Start by hand

Create the `AndonCall` model in your own module, including its update trigger that stamps response and resolution times. Then fill in the first three rows of `docs/labs/fit-gap-worksheet.md` for your own plant.

## Build it

1. Create the `mesDevCourseAndon` module and the `andonCallNumber` sequence (type `Int`). Create `AndonCall` in that module, related to MES Core's `Workunit` (a machine or station) and `AndonReason` (the kind of help). Give each Core andon reason its priority, light color, responders and response target in `customData`: the seed has them, so put your own email in.
2. Build `Core Ext 01 - Andon Call Actions` (raise, acknowledge, resolve, and no duplicate pages).
3. Drive the stack light with the OPC UA driver's `opcuaWrite` function on `Mes.AndonLight`. Core's `WorkunitDevice` already links each workunit to its device, so no model gains a field. Then build `Core Ext 02 - Andon Light And Notify`: the highest-priority open call sets the light, and new calls email responders.
4. Build the `AndonCallButton` widget screen: help needed, an optional comment and one large Call for help button, with this workunit's open calls underneath so the operator sees when help is on the way. The widget reads the workunit from `$metadata.urlParameters.workunitId` and passes `$metadata.user.id` to the flow as the person raising the call.
<<<<<<< HEAD
5. Add it to the Machine Control Panel's **Call Help** sheet: a Screen Widget in the sheet's empty `helpExtra` container, with `screenParams` `{ "workunitId": $metadata.urlParameters.id }`. That one element is the only place the add-on touches an existing screen. (`python tools/install.py --control-panel` does the same once your widget is deployed.)
6. Build the `AndonBoard` screen for supervisors and responders: counts of calls waiting, answered and past their response target, then every open call as a card edged in its light color, oldest first, with Acknowledge and Resolve on the card. Resolve asks what was done in a form step before it calls the flow. Put this on a `Respond` tab, and, as a stretch, the same calls as a large HTML wallboard on a `Wallboard` tab.
=======
5. Add it to the Machine Control Panel's **Call Help** sheet: a Screen Widget in the sheet's empty `helpExtra` container, with `screenParams` `{ "workunitId": $metadata.urlParameters.id }`. Your widget replaces the sheet's own Call Supervisor and Call Quality buttons, so hide that row (`helpRow`) once the widget is in. Those two changes are the only places the add-on touches an existing screen. (`python tools/install.py --control-panel` does the same once your widget is deployed.)
6. Build the `AndonBoard` screen for supervisors and responders: counts of calls waiting, answered and past their response target, then every open call as a card edged in its light color, oldest first, with Acknowledge and Resolve on the card. Resolve asks what was done in a form step before it calls the flow.
>>>>>>> origin/claude/project-thread-ld0peh
7. Package the module and install it in QA.
8. Finish the fit-gap worksheet: for each area of your plant, adopt Core as is, extend it the way you just did, or build your own, and why.

## Check your work

**Checkpoint.** CP12: pressing Call for help in the Call Help sheet on M2's control panel for a maintenance call turns its light RED and emails you; acknowledging it on the andon board makes it flash and shows Acknowledged on the control panel; resolving turns it off and records response and resolution times. The package installs cleanly in QA, and your fit-gap worksheet has a decision and reason on every row.

Before you move on, confirm:

- No Core model or flow was edited, and the control panel gained only the one Screen Widget.
- A second press of the same call doesn't page twice.
- A workunit with no primary `WorkunitDevice` (M3) still shows calls on the board without trying to write a light.
- The package contains only your module.

## Reflect

- What would you measure from andon response times after a month, and who would act on it?
- What made it possible to add this feature without editing Core?
- Which row of your fit-gap worksheet would you build first?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/core-extension/data-models/AndonCall.json`
- `solution/setup/Sequence.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonActions.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonLight.json`
- `solution/core-extension/screens/AndonCallButton.json`
- `solution/core-extension/screens/AndonBoard.json`
- `docs/labs/fit-gap-worksheet.md`

The AI prompt for this lab is in [`prompts/lab-12.md`](../../prompts/lab-12.md).
