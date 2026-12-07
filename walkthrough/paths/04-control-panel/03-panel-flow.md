---
title: Build the edge panel's flow
minutes: 20
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l04.panelFlow
---
The widget needs one answer: for this workunit, what did the edge last report? A Screen flow reads the `EdgeMachine`
row and shapes it for display.

## Steps

1. Create the flow in **Name it exactly**.
2. **Request** `{ workunitId }`, **Query** `edgeMachine` where `workunitId` matches, **Transform** to
   `{ edgePath, profile, state, lastSignalAt, unloadedGood, unloadedReject }`, **Response**.
3. When there is no row, answer `{ "linked": false }` so the widget can say the machine is not linked to the edge.
4. Add a comment node over each part. Save and deploy.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `Screen 04 - Edge Machine Panel` |
| Data flow | Type | `Screen` |
| Data flow | Module | `mesDevCourse` |

## You should see

**Passed**: "Screen 04 - Edge Machine Panel is deployed and answers for M2."
