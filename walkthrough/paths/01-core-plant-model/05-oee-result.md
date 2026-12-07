---
title: Create the OeeShiftResult model
minutes: 15
page: dataModels
deepLink: /system/development/dataModels
routeConfirmed: false
check: l01.oeeResult
---
Core's production runs carry OEE per order. Supervisors ask for OEE per machine per shift, so you keep that yourself.
Lab 8's rollup writes one row per workunit, shift and date.

## Steps

1. Create the model in **Name it exactly**, in module `mesDevCourse`.
2. Add two relations: `workunitId` to Core's `Workunit`, and `scheduleId` to the platform's `Schedule` (a shift).
3. Add the measure fields below. Leave `id` as it is: the rollup writes its own id, built from the workunit, the
   shift and the date, so a rerun overwrites a row instead of adding one.
4. Save and deploy.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data model | Name | `OeeShiftResult` |
| Field | `workunitId`, `scheduleId` | `ID!`, relations `workunit`, `schedule` |
| Field | `shiftDate` | `Date!` |
| Field | `windowStart`, `windowEnd` | `DateTime!` |
| Field | `plannedProductionSeconds`, `downtimeSeconds`, `idealCycleTimeSeconds` | `Float!` |
| Field | `goodCount`, `scrapCount` | `Int!` |
| Field | `availability`, `performance`, `quality`, `oee` | `Float!` |

## You should see

**Passed**: "OeeShiftResult is deployed with relations to Workunit and Schedule."
