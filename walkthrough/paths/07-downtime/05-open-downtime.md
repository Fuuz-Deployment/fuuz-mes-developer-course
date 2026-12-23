---
title: Report the open stops
minutes: 15
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
check: l07.openDowntime
---
> **On your own after Session 4.** Your instructor demonstrates this step at the end of the session; you build it before the next one. **Check my work** tells you when it is done.

## Steps

1. Write a query for `workunitStateHistory` on LINE1 where `endAt` is null and the state's category is a downtime
   category, with the workunit, state, start time and note.
2. Save it as `mesDevCourseOpenDowntime`.
3. Click **Check my work** while a stop is open.

A stop that just ended stays in the list for up to about a minute, until Core fills in its end time.

## You should see

**Passed**: "mesDevCourseOpenDowntime lists the open stop on M3."
