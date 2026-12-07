# Lab 7: Downtime from the machine

**Session 4 · 75 min: live, then the open-downtime report on your own · System flows, MES Core state lists**

## The situation

Operators shouldn't have to tell the MES that a machine stopped. The machine already knows. People should only add what the machine can't know: why.

**What you'll build:** Machine states and fault codes drive MES Core's state history, and operators only add what the machine can't tell them.

> **From your world.** If you've used Sepasoft OEE or similar downtime tracking, the pattern is familiar: machine state opens and closes the stop, and people add the reason. In MES Core each state change is a history record, and a fault code picks the state.

## Start by hand

Write a table on paper: each golden standard state and fault code on Line 1, the Core `State` it should become, and whether an operator should add a note.

## Build it

1. Compare your table with the `plcCode` values on the `LINE1-PRODUCTION` state list. Change one, or add a state for a fault the plant cares about.
2. Add the state branch to System 02: a STATE signal, with the machine's last fault code, picks a Core state on the workunit's list for its mode, and an Execute Flow node calls Core's `workunitFunctions` flow with `STATE_CHANGE`.
3. Raise a jam on M2 from the simulator. Watch the state change on your line board, then add a note to the stop in Core's control panel.

## Check your work

**Checkpoint.** CP7: a simulated fault puts M2 in the state its fault code maps to, recovery puts it back to Running, and both show in Core's state history with the shift they fell in.

Before you move on, confirm:

- A state that isn't on the workunit's list for its mode falls back to STOPPED instead of being refused.
- A repeated STATE signal with no change doesn't create another history record.

## Reflect

- Which stop reasons at your plant could come from the machine, and which can only come from a person?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/flows/system/mesDevCourseSysStandardSignalHandler.json`
- `starter/seed-data.json`

The AI prompt for this lab is in [`prompts/lab-07.md`](../../prompts/lab-07.md).
