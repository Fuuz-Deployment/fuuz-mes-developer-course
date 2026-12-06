# Lab 4: Operator station

**Day 1 · 90 min · Screens, Screen flows, JSONata**

## The situation

Before machines report automatically, an operator should be able to run an order by hand. It's also your fallback whenever a machine connection is down.

**What you'll build:** An operator can run an order by hand: start, pause, complete and report scrap.

> **From your world.** It looks like an operator screen you'd build in any HMI, with one difference: every button press is a recorded transaction against a work order, not a tag write.

## Start by hand

Write the `Route Action` switch and the Start branch of the Screen flow yourself.

## Build it

1. Build `OperatorStation` for a line passed as `?line=LINE1`: current order header, big counters, progress bar.
2. Build `Screen 01 - Operator Station Actions` with request, setContext, switch and one mutate per action.
3. Add the manual scrap form and its flow button.

## Check your work

**Checkpoint.** CP4: start an order, report 3 scrap, complete it.

Before you move on, confirm:

- Every switch branch ends in a terminal node.
- The Complete branch asks for confirmation.

## Reflect

- Which actions should need a confirmation or a supervisor, and which should be one tap?
- What would the operator need to see if the machine connection dropped mid-order?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/screens/OperatorStation.json`
- `solution/flows/screen/mesDevCourseScreenOperatorActions.json`

The AI prompt for this lab is in [`prompts/lab-04.md`](../../prompts/lab-04.md).
