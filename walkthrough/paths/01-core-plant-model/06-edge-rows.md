---
title: Link each machine to the edge
minutes: 12
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
check: l01.edgeRows
---
An `EdgeMachine` row ties a workunit to the path its signals carry. M1 and M2 follow the line standard. M3 and
M4 do not: their signals go through a mapper first, which is what `MAPPED` means.

## Steps

1. Open the API Explorer and look up the ids of M1 to M4 (the query from step 3 with `id` added).
2. Create the `M1` row yourself with `createEdgeMachine`, using **Name it exactly**, to see the shape of a create.
3. Open **Course Data** (`/mesCourseData/courseData`) and press **Add Lab 1 equipment**. It turns on once `EdgeMachine`
   is deployed and adds the rows that are still missing (M2 to M4), the same values as the table.
4. Click **Check my work**.

## Name it exactly

| Workunit | `edgePath` | `integrationProfile` |
|---|---|---|
| `M1` | `demo/plant1/line1/m1` | `STANDARD` |
| `M2` | `demo/plant1/line1/m2` | `STANDARD` |
| `M3` | `demo/plant1/line1/m3` | `MAPPED` |
| `M4` | `demo/plant1/line1/m4` | `MAPPED` |

## You should see

**Passed**: "Four EdgeMachine rows, one per workunit, with unique paths."

## If it does not work

- **Unique constraint**: a row for that workunit or path already exists. Update it instead of creating another.
