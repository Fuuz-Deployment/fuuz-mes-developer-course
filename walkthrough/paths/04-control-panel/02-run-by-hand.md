---
title: Run an order by hand
minutes: 25
page: coreControlPanel
deepLink: /mesDevCourse/controlPanel/M2
routeConfirmed: true
screenshot: shots/04-control-panel/02-run-by-hand.png
shot:
  show: The control panel for M2 with WO-LAB3-01 loaded and running, the counts and the state.
  highlight: The status band, the order card and the action rail.
check: l04.runByHand
---
## Steps

1. Open the control panel for workunit `M2` at `/mesDevCourse/controlPanel/M2` and sign in with badge `1001`.
2. Press **Start Run**. Core loads `WO-LAB3-01`, the distribution your release flow created, and M2 goes `Running`.
3. Press **Adjust Count** and add `20` good. (Once the edge counts in Session 3, the machine does this.)
4. Press **Scrap**, set the count to `3`, then tap `UNDERFILL`. Tapping a reason records the scrap at once, so set the
   count first.
5. Press **Stop**, then **Set Reason** and pick `JAM`. A minute later, press **Resume**. (Resume from a stop without
   a reason asks **Why did it stop?** first.)
6. Press **End Run**, then **Order Finished**.
7. Click **Check my work**.

The Machine Control Panel is the course's operator screen, built on MES Core's own flows: a status band, the order
card, and an action rail whose buttons follow the machine's state. If the reference build's **Production Home**
(`/mesDevCourse/productionHome`) is installed, its **Open control panel** button on each machine tile opens the same
screen.

## You should see

**Passed**: "WO-LAB3-01 ran on M2: 20 good, 3 scrap (UNDERFILL), a JAM in its state history, and its dispatch to M2 is Complete."

## If it does not work

- **The order still says In Process**: that is right. Core completes an order by itself only when its full quantity is made;
  **Order Finished** completes the dispatch to the machine.
- **Nothing to load**: the order has no distribution to M2. Release it again with your Lab 3 screen.
- **Scrap shows no reasons**: the machine has none assigned. Open **Scrap and Defect Codes**
  (`/mesCourseReports/scrapDefectCodes`), pick the machine and press **Allow all**.
- **A state is not offered**: M2's state list for the current mode does not have it. Core only accepts states on the
  workunit's list.
