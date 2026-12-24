# Lab 7: Downtime from the machine

**Session 4 · 75 min: live, then the open-downtime report on your own · System flows, MES Core state lists**

## The situation

Operators shouldn't have to tell the MES that a machine stopped. The machine already knows. People should only add what the machine can't know: why.

**What you'll build:** Machine states and fault codes drive MES Core's state history, and operators only add what the machine can't tell them.

> **From your world.** If you've used Sepasoft OEE or similar downtime tracking, the pattern is familiar: machine state opens and closes the stop, and people add the reason. In MES Core each state change is a history record, and a fault code picks the state.

## Start by hand

Write a table on paper: each golden standard state and fault code on Line 1 (the Food Plant simulator's Alarms page lists the filler and capper alarm codes; `FIL-101` reports fault code 101), the Core `State` it should become, and whether an operator should add a note.

## Build it

1. Compare your table with the `plcCode` values on the `LINE1-PRODUCTION` state list. Change one, or add a state for a fault the plant cares about.
2. Add the state branch to System 02: a STATE signal, with the machine's last fault code, picks a Core state on the workunit's list for its mode, and an Execute Flow node calls Core's `workunitFunctions` flow with `STATE_CHANGE`.
3. On the Food Plant simulator's Scenarios page, run **Filler jam**: M1 goes Held with fault code 101 for about 45 seconds, then recovers. Watch the state change on your line board, then add a note to the stop on M1's control panel. Run **Packaging E-stop** next: every machine on the line aborts with code 1.

## Check your work

**Checkpoint.** CP7: a simulated jam puts M1 in the state its fault code maps to, recovery puts it back to Running, and both show in Core's state history with the shift they fell in.

Before you move on, confirm:

- A state that isn't on the workunit's list for its mode falls back to STOPPED instead of being refused.
- A repeated STATE signal with no change doesn't create another history record.

## Reflect

- Which stop reasons at your plant could come from the machine, and which can only come from a person?

## Stuck?

Compare your work with the reference build:

- `solution/flows/system/mesDevCourseSysStandardSignalHandler.json`
- `starter/seed-data.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseSysStandardSignalHandler.json` for `System 02 - Standard Signal Handler`

The AI prompt for this lab is in [`prompts/lab-07.md`](../../prompts/lab-07.md).
