---
title: Report the open stops
minutes: 15
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
check: l07.openDowntime
---
## Steps

1. Write a query for `workunitStateHistory` on LINE1 where `endAt` is null and the state's category is a downtime
   category, with the workunit, state, start time and note.
2. Save it as `mesDevCourseOpenDowntime`.
3. Click **Check my work** while a stop is open.

## You should see

**Passed**: "mesDevCourseOpenDowntime lists the open stop on M3."
