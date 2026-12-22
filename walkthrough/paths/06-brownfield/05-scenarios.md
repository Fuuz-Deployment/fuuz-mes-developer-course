---
title: Break M3 on purpose
minutes: 15
page: coreControlPanel
deepLink: /mesDevCourse/controlPanel/M3
routeConfirmed: true
check: l06.scenarios
---
## Steps

1. Open the ControlLogix simulator's page from Kojo (`http://localhost:7031`). Run the **infeed jam** scenario, then the **major fault**.
2. Press the **e-stop** alarm, then clear it.
3. Write `0` to `Line.GoodCount`, as a PLC download would.
4. On M3's control panel and in its state history, check each stop has the right state and the counts kept adding up.
   After a jam clears, the simulated line can stay Blocked for a while. M3 then shows Starved until it runs again.
5. Click **Check my work**.

## You should see

**Passed**: "M3 recorded a jam, a fault and an e-stop, and no negative count." System 02 did not change.
