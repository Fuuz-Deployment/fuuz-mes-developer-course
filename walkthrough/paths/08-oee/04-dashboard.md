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
2. Create the `OeeDashboard` screen with a **Tabs** element: `Dashboard` and `Native`. On `Native`, build a
   **Refresh** button whose transformation calls the flow with `$executeFlow` and keeps the answer in Screen context,
   four gauges (OEE, availability, performance and quality) drawn as SVG from that context, a 14-day trend against
   the 85% line, and a card with a table of `OeeShiftResult` filtered by date and workunit. The page load presses
   Refresh.
3. Optional: on `Dashboard`, draw the same figures as an HTML page in an **Embedded Webpage**, like the line board's
   (`tools/dashboards/oee.html` in the course repository).
4. Save, deploy and open it. Click **Check my work**.

## You should see

**Passed**: "Screen OeeDashboard exists." The check also confirms `Screen 02 - OEE Today` is a deployed System flow.
A new application has no completed shift yet, so the gauges read zero until your rollup has written a shift.
