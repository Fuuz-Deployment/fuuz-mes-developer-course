---
title: Create the module and the AndonCall model
minutes: 12
page: dataModels
deepLink: /system/dataModeling/dataModels
routeConfirmed: true
check: l12.model
---
## Steps

1. Create the module and the sequence in **Name it exactly**.
2. In the Schema Designer (**Data Models**, **Design**, then **File**, **New Model**), create `AndonCall` in that module: `number` from the sequence, `workunitId` to Core's `Workunit`, `andonReasonId`
   to Core's `AndonReason`, `comment`, `status` (`OPEN`, `ACKNOWLEDGED`, `RESOLVED`; new calls start as `OPEN`), `raisedAt`, `raisedByUserId`,
   `acknowledgedAt`, `acknowledgedByUserId`, `responseSeconds`, `resolvedAt`, `resolvedByUserId`,
   `resolutionSeconds`, `resolutionNote`. The flows and screens use these names.
3. Add an update trigger that stamps `acknowledgedAt` and `responseSeconds` when the status becomes
   `ACKNOWLEDGED`, and `resolvedAt` and `resolutionSeconds` when it becomes `RESOLVED`.
4. Save and deploy. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Module | Id | `mesDevCourseAndon` |
| Sequence | Name | `andonCallNumber` |
| Data model | Name | `AndonCall` |

## You should see

**Passed**: "AndonCall is deployed in mesDevCourseAndon, related to Workunit and AndonReason."
