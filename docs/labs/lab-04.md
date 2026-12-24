# Lab 4: Running the line on MES Core

**Session 2 · 90 min: run an order live, build the line board on your own · MES Core screens, Screens**

## The situation

MES Core already has the flows behind an operator's control panel: load an order, change state, report scrap. The course installs the Machine Control Panel on top of them: a status band, the order card and five big buttons that change with the machine's state. It runs on desktops, tablets and phones. Before machines report automatically, run an order by hand there, and learn which records each action writes. It's also your fallback whenever a machine connection is down.

**What you'll build:** Run an order by hand on the control panel, then build a line board that shows what Core recorded.

> **From your world.** It looks like an operator screen you'd build in any HMI, with one difference: every button press is a recorded transaction against a work order, not a tag write.

## Start by hand

On M2's control panel (`/mesDevCourse/controlPanel/M2`), sign in with badge `1001`, press **Start Run** to load the order you released in Lab 3, then **Stop**, **Set Reason** to a downtime reason and **Resume**, and **Scrap** 3 parts with a reason. Write down which Core records changed after each action.

## Build it

1. Check your notes in the GraphQL explorer: `productionSetupOutput` (the loaded order), `workunitStateHistory` and `productionHistory`.
2. Build `LineBoard` for a line passed as `/mesDevCourse/line/LINE1`: one tile per machine colored by its current state (a Cards element whose container style reads `$card.data.currentStateHistory.state.color`), with the mode and how long it has been in that state, the orders loaded on machines with good and scrap, the `EdgeMachine` links, and the line's latest state history.
3. Put the tiles and tables on the `Native` tab of a Tabs element. Stretch: on a `Dashboard` tab, draw the same board as an HTML page in a Webpage element whose URL transform runs one `$query` and returns a `data:text/html` URL (the reference is `tools/dashboards/line-board.html`).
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

Compare your work with the reference build:

- `solution/screens/LineBoard.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/screens/LineBoard.json`

The AI prompt for this lab is in [`prompts/lab-04.md`](../../prompts/lab-04.md).
