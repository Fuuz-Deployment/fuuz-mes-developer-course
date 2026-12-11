---
title: Run an order from the machine
minutes: 8
page: coreControlPanel
deepLink: /mesDevCourse/controlPanel/M2
routeConfirmed: true
screenshot: shots/05-golden-standard/07-run-it.png
shot:
  show: M2's control panel with an order loaded, counts rising, and the edge panel showing the last signal.
  highlight: The good count and the edge panel's last signal time.
check: l05.run
---
## Steps

1. Create and release a new order of `SPARK-12` with your Lab 3 screen.
2. Press **Start Run** on M2's control panel to load it. Do not touch Adjust Count.
3. Watch for two minutes: good counts climb by themselves, the state follows the machine, and your edge panel shows
   the last signal.
4. In the `line-sim` log (Docker Desktop, **Containers**, `line-sim`, **Logs**), confirm M2 acknowledged the order number.
5. Click **Check my work**.

## You should see

**Passed**: "M2's loaded order gained production from the machine in the last 10 minutes."
