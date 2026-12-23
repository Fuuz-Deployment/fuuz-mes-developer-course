---
title: What each machine is doing now
minutes: 15
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
check: l02.workunitNow
---
Core writes a `WorkunitStateHistory` row each time a machine changes state. The open row (no `endAt` yet) is what the
machine is doing now. When the next state starts, Core fills in the last row's `endAt` within about a minute, so just
after a change a machine can show two open rows.

## Steps

1. Query `workunitStateHistory` where `endAt` is null, returning `workunit { code }`, `state { id name }` and
   `occurAt`.
2. Add the workcenter filter through the relation: `workunit: { workcenter: { code: { _eq: "LINE1" } } }`.
3. Save it as `mesDevCourseWorkunitNow`.
4. Click **Check my work**.

## You should see

**Passed**: "mesDevCourseWorkunitNow filters through two relations." Until Lab 5 feeds the machines, the result may
be empty: the query is what is checked.
