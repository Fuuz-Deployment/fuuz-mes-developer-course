---
title: Build the line board
minutes: 50
page: screens
deepLink: /system/configuration/screens
routeConfirmed: true
screenshot: shots/04-control-panel/03-line-board.png
shot:
  show: The LineBoard screen at /mesDevCourse/line/LINE1 on its Native tab, with a state-colored tile for each of M1 to M4 and the orders, edge links and recent state changes filled in.
  highlight: M2's tile and the order loaded on M2.
check: l04.lineBoard
---
> **On your own after Session 2.** Your instructor demonstrates this step at the end of the session; you build it before the next one. **Check my work** tells you when it is done.

The board works for any line: the line's code comes from the URL, and every table filters on it. In a screen, a route
parameter reads as `$metadata.urlParameters.line`.

## Steps

1. Create the screen in **Name it exactly**, with the route `/mesDevCourse/line/:line`.
2. Add the machine tiles and three cards, each filtered on the line:
   - **Machine tiles**: a live Cards element on `Workunit` where `workcenterId` is the line, sorted by `code`. Each
     card is a container whose style transform sets its background from `$card.data.currentStateHistory.state.color`,
     with the machine's name, its state, its mode and how long it has been in that state.
   - **Orders loaded on machines**: `ProductionSetupOutput` where `workunit.workcenterId` is the line. Columns: the
     machine, the order number and product through `workOrderProcess.workOrder`, quantity, produced and scrapped.
   - **Edge links**: `EdgeMachine` where `workunit.workcenterId` is the line. Columns: the machine, `edgePath`,
     `integrationProfile`, `unloadedGoodCount` and `unloadedRejectCount`.
   - **Recent state changes**: `WorkunitStateHistory` where `workunit.workcenterId` is the line, newest first,
     the last 15. Columns: the machine, `occurAt`, the state in its own color, and the shift (`schedule.name`).
3. Put the tiles and cards on a tab: add a **Tabs** element with two tabs, `Dashboard` and `Native`, and build
   everything above on `Native`. Give each card a short title and one line of hint text inside the card, instead of a
   title on the canvas above it.
4. Optional: on `Dashboard`, draw the same board as an HTML page in an **Embedded Webpage**. Its URL transform runs
   one `$query` for the line and returns the page as a `data:text/html` URL, so no flow is needed. The reference
   build's page is `tools/dashboards/line-board.html` in the course repository.
5. Save and deploy, then open `/mesDevCourse/line/LINE1`.
6. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Screen | Name | `LineBoard` |
| Screen | Module | `mesDevCourse` |
| Route | Path | `/mesDevCourse/line/:line` |

## You should see

**Passed**: "LineBoard is deployed and its route /mesDevCourse/line/:line opens it." M2 shows the order you ran, and the
history shows its `JAM`. The edge links table fills in from Lab 5.

## If it does not work

- **Every table is empty**: the filter reads the line from the URL. Open the screen through its route with `LINE1`
  at the end, not from the designer's preview.
- **A column is blank**: follow the relation in the column's path, for example `currentStateHistory.state.name`, not
  a field on the workunit itself.
