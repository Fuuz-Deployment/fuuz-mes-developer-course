---
title: Build the flow and the screen
minutes: 30
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l12b.pareto
---
## Steps

1. Write the grouping expression yourself first: `$r{ key: $sum(quantity) }`.
2. Create `Core Ext 03 - Scrap Pareto` (System) in `mesDevCourseAndon`: query scrap for LINE1 and a time range, group by
   reason, sort largest first, add share and cumulative percent. Records with no reason are `Unassigned`.
3. Create `ScrapPareto`: a filter row with the time range, the line and **Show** right after them, and a card under
   it that grows to fill the page. Show calls the flow with `$executeFlow` and keeps the answer in Screen context. Draw
   the Pareto as SVG from that context: one bar per reason, largest first, a cumulative-percent line, and tiles for
   total scrap and the top reason. The page load presses Show.
4. Stretch: replace the grouping with a GraphQL aggregate.
5. Click **Check my work**.

## You should see

**Passed**: "Screen ScrapPareto exists." On the screen, the reasons operators picked on the control panel are the
bars, scrap counted at the edge with no reason is `Unassigned`, and the cumulative line ends at 100 percent.
