---
title: Build the dashboard
minutes: 25
page: screens
deepLink: /system/configuration/screens
routeConfirmed: true
check: l08.dashboard
---
> **On your own after Session 5.** Your instructor demonstrates this step at the end of the session; you build it before the next one. **Check my work** tells you when it is done.

## Steps

1. Create `Screen 02 - OEE Today` (System): the latest shift day's results and the line's figures. A screen reads a
   flow's answer from `$executeFlow`, which runs System flows.
2. Create the `OeeDashboard` screen: four gauges from the flow on load, a 14-day trend, and a table of
   `OeeShiftResult` filtered by date and workunit.
3. Save, deploy and open it. Click **Check my work**.

## You should see

**Passed**: "OeeDashboard is deployed and Screen 02 answers."
