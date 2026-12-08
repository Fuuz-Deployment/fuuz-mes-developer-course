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
3. Create `ScrapPareto`: time range and line filter, and a Show button that calls the flow with `$executeFlow` and
   keeps the answer in Screen context, where the Pareto chart reads it.
4. Stretch: replace the grouping with a GraphQL aggregate.
5. Click **Check my work**.

## You should see

**Passed**: "Core Ext 03 answers with Unassigned and ends at 100 percent."
