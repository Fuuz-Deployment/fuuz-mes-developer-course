# Lab 4: Running the line on MES Core

**Session 2 · 90 min: run an order live, build the line board on your own · MES Core screens, Screens**

## The situation

MES Core already gives operators a control panel to load orders, change states and report scrap. The course installs a restyled copy of it, the Machine Control Panel, with every Core action intact. Before machines report automatically, run an order by hand there, and learn which records each action writes. It's also your fallback whenever a machine connection is down.

**What you'll build:** Run an order by hand on the control panel, then build a line board that shows what Core recorded.

> **From your world.** It looks like an operator screen you'd build in any HMI, with one difference: every button press is a recorded transaction against a work order, not a tag write.

## Start by hand

On M2's control panel (`/mesDevCourse/controlPanel/M2`), load the order you released in Lab 3, change M2's state to a downtime state and back, and report 3 scrap with a reason. Write down which Core records changed after each action.

## Build it

1. Check your notes in the GraphQL explorer: `productionSetupOutput` (the loaded order), `workunitStateHistory` and `productionHistory`.
2. Build `LineBoard` for a line passed as `/mesDevCourse/line/LINE1`: one tile per machine colored by its current state (a Cards element whose container style reads `$card.data.currentStateHistory.state.color`), with the mode and how long it has been in that state, the orders loaded on machines with good and scrap, the `EdgeMachine` links, and the line's latest state history.
3. Put the tiles and tables on the `Native` tab of a Tabs element. Stretch: on a `Dashboard` tab, draw the same board as an HTML page in an Embedded Webpage whose URL transform runs one `$query` and returns a `data:text/html` URL (the reference is `tools/dashboards/line-board.html`).
4. Turn on live data on the tables, then change a state on the control panel and watch the board follow.
5. Stretch: build `ProductionHome` at `/mesDevCourse/productionHome`, one tile per machine with its state, the order in process and the operators signed in, and an **Open control panel** button for each machine.

## Check your work

**Checkpoint.** CP4: with an order loaded on M2, a state change and a scrap report on the control panel show up on your line board without a reload.

Before you move on, confirm:

- The board only reads: every change goes through the control panel or Core's flows.
- Nested columns such as `currentStateHistory.state.name` show values, not blanks.

## Reflect

- Which of the control panel's actions would your operators use every shift, and which would you hide?
- What would a supervisor want on the line board that isn't there yet?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/screens/LineBoard.json`

The AI prompt for this lab is in [`prompts/lab-04.md`](../../prompts/lab-04.md).
