---
title: Run an order by hand
minutes: 25
page: coreControlPanel
deepLink: /productionManagement/manufacturing/productionHomepage
routeConfirmed: true
screenshot: shots/04-control-panel/02-run-by-hand.png
shot:
  show: Core's control panel for M2 with WO-LAB3-01 loaded and running, the counts and the state.
  highlight: Load, the running state and the scrap action.
check: l04.runByHand
---
## Steps

1. Click **Open Production Homepage** and open the control panel for workunit `M2`.
2. **Load** `WO-LAB3-01`. Core loads the distribution your release flow created.
3. Set the state to `Running`. Record production of `20` good.
4. Record `3` scrap with reason `UNDERFILL`.
5. Set the state to `JAM` for a minute, then back to `Running`.
6. **Complete** the order.
7. Click **Check my work**.

If your instructor installed the reference build, its **Production Home** (`/mesDevCourse/productionHome`) shows
every machine as a tile with its state, order and operators, and **Open control panel** opens a restyled copy of the
same Core control panel. Either one works for this step.

## You should see

**Passed**: "WO-LAB3-01 ran on M2: 20 good, 3 scrap (UNDERFILL), a JAM in its state history, and it is Complete."

## If it does not work

- **Nothing to load**: the order has no distribution to M2. Release it again with your Lab 3 screen.
- **A state is not offered**: M2's state list for the current mode does not have it. Core only accepts states on the
  workunit's list.
