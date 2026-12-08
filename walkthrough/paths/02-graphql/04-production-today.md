---
title: Production today, aggregated
minutes: 15
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
check: l02.productionToday
---
Summing in a screen means fetching every row first. An aggregate sums on the server and sends back one number per
group.

## Steps

1. Write an aggregate over `productionHistory` with `occurAt` `_gte` a variable `$since`, grouped by
   `workunitId`, summing `quantity`. Run it once with `scrap: { _eq: false }` and once with `_eq: true`.
2. Save it as `mesDevCourseProductionToday`, with `$since` as a variable.
3. Click **Check my work**.

## You should see

**Passed**: "mesDevCourseProductionToday aggregates on the server."
