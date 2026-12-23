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

1. Create and release a new order of `SPARK-12` with your Lab 3 screen. The product list shows its name, **Sparkling
   water 12-pack**.
2. Press **Start Run** on M2's control panel to load it. Do not touch Adjust Count.
3. Watch for two minutes: good counts climb by themselves, the state follows the machine, and your edge panel shows
   the last signal.
4. On the Food plant simulator's Tags page, filter on `CAPPER01/Mes` and confirm M2 holds the order number and
   `OrderAck` is true.
5. Click **Check my work**.

## You should see

**Passed**: "M2's loaded order gained production from the machine in the last 10 minutes."

## If it does not work

- **The count on the panel stands still, or the order card is empty**: reload the page. The panel can miss updates while
  the counts are still being recorded. The order's own page shows the recorded total too.
- **Another order is next up**: **Start Run** loads only the first order in the list. Start that one, then **End Run** and
  **Order Finished** takes it off the list.
- **The count stays at 0 and the machines show "Plant not in production (CIP)"**: the Food plant is cleaning. Open
  its **Live View** and press **Production**. It finishes the cleaning cycle first, which can take up to an hour, so
  use the time for the next lab and come back.
