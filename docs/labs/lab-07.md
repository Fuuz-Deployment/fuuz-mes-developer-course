# Lab 7: Downtime automation

**Day 2 · 75 min · Document flows, Screens**

## The situation

Operators shouldn't have to tell the MES that a machine stopped. The machine already knows. People should only add what the machine can't know: the reason.

**What you'll build:** Downtime opens and closes itself, and operators only fill in what the machine can't tell them.

> **From your world.** If you've used Sepasoft OEE or similar downtime tracking, the pattern is familiar: machine state opens and closes the event, and people add the reason.

## Start by hand

Write the decision logic (open, close, add reason, nothing) as a truth table on paper first.

## Build it

1. Add the `MachineStateEvent` STATE branch to Edge 03 if you skipped it in Lab 5.
2. Build `Document 01 - Downtime Tracker` on `MachineStateEvent` creates.
3. Add the downtime table and reason form to the operator station.

## Check your work

**Checkpoint.** CP7: a simulated fault opens a downtime event with the right reason; recovery closes it with a duration.

Before you move on, confirm:

- Planned changeover downtime gets the CHANGEOVER reason.
- A second fault while down doesn't open a second event.

## Reflect

- Which downtime reasons at your plant could come from the machine, and which can only come from a person?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/flows/document/mesDevCourseDocDowntimeTracker.json`
- `solution/screens/OperatorStation.json`

The AI prompt for this lab is in [`prompts/lab-07.md`](../../prompts/lab-07.md).
