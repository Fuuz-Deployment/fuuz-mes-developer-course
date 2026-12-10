---
title: "Tour: the API Explorer and saved queries"
minutes: 5
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
screenshot: shots/00-get-ready/09-tour-api.png
shot:
  show: The API Explorer with the docs on the left, a query in the middle and its answer on the right.
  highlight: The run button and the answer.
check: setup.tourApi
---
Every screen, flow and package talks to the same GraphQL API. The API Explorer is where you try a query before you
put it in a flow or a screen, and a saved query is one you can call by name.

## Steps

1. Click **Open API Explorer** (Schema & GraphQL).
2. Run this query. It answers with the time zone you set:

   ```graphql
   query mesDevCourseTimeZone { setting(where: { id: { _eq: "TimeZone" } }) { edges { node { id defaultValue } } } }
   ```

3. Save it (Ctrl+S) with the name in **Name it exactly**. It appears under **Saved Queries**
   (`/system/orchestration/savedQueries`).
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Saved query | Name | `mesDevCourseTimeZone` |

## You should see

**Passed**: "Saved query mesDevCourseTimeZone is there. Any screen or flow can run it by name."
