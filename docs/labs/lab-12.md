# Lab 12: Extend MES Core and ship: andon call

**Day 3 · 60 min · Data Models, Screen flows, Document flows, Edge Gateway, Screens, Packages**

## The situation

An andon call is one of the first features a plant asks for after go-live. Operators call for help with one button on the station they already use; supervisors and responders work the calls from an andon board. You add both on top of MES Core, in your own module, so Core can still be upgraded.

**What you'll build:** Add a common MES feature on top of MES Core without touching Core's own objects, then package it.

> **From your world.** Andon at your plant might be a stack light and a phone list. Here it's a record with response and resolution times, a light the MES drives, and a notification to the right people.

## Start by hand

Create the `AndonType` and `AndonCall` models in your own module, including the `AndonCall` update trigger that stamps response and resolution times.

## Build it

1. Create `AndonType` and `AndonCall` in module `mesDevCourseAndon`, related to Core's work center model. Load the `AndonType` rows from `starter/seed-data.json` with your own email.
2. Build `Core Ext 01 - Andon Call Actions` (raise, acknowledge, resolve, and no duplicate pages).
3. Define `setAndonLight` on the M1 and M2 devices, then build `Core Ext 02 - Andon Light And Notify`: the highest-priority open call sets the light, and new calls email responders.
4. Build the `AndonCallButton` screen: machine, help needed and one large Call for help button, with this line's open calls underneath so the operator sees when help is on the way.
5. Add it to the operator station with a Screen Widget whose `screenParams` is `{ "line": $metadata.urlParameters.line }`. That one element is the only place the add-on touches an existing screen.
6. Build the `AndonBoard` screen for supervisors and responders: every open call, oldest first, with Acknowledge and Resolve.
7. Package the module and install it in QA.

## Check your work

**Checkpoint.** CP12: pressing Call for help on the operator station for a maintenance call on M2 turns its light RED and emails you; acknowledging it on the andon board makes it flash and shows Acknowledged on the station; resolving turns it off and records response and resolution times. The package installs cleanly in QA.

Before you move on, confirm:

- No Core model or flow was edited, and the operator station gained only the one Screen Widget.
- A second press of the same call doesn't page twice.
- M3 (MAPPED) still shows calls on the board without trying to write a light.
- The package contains only your module.

## Reflect

- What would you measure from andon response times after a month, and who would act on it?
- What made it possible to add this feature without editing Core?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/core-extension/data-models/AndonType.json`
- `solution/core-extension/data-models/AndonCall.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonActions.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonLight.json`
- `solution/core-extension/screens/AndonCallButton.json`
- `solution/core-extension/screens/AndonBoard.json`

The AI prompt for this lab is in [`prompts/lab-12.md`](../../prompts/lab-12.md).
