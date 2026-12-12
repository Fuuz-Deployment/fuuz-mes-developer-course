---
title: Create the EdgeMachine model
minutes: 20
page: dataModels
deepLink: /system/dataModeling/dataModels
routeConfirmed: true
screenshot: shots/01-core-plant-model/04-edge-machine.png
shot:
  show: Data model designer for EdgeMachine with its fields, the workunit relation open.
  highlight: The workunitId and workunit pair.
check: l01.edgeMachine
---
Core's `Workunit` knows what a machine is. It does not know how the machine reaches Fuuz: its path at the edge,
whether it follows the line standard, and what your Edge flows last saw from it. That is `EdgeMachine`, one row per
workunit, in your own module so Core stays untouched.

## Steps

1. Click **Open Data Models**, then the **+** button (Create). Fill in **Name it exactly** and pick module `mesDevCourse`.
2. Add the fields in the table below.
3. Add the relation: `workunitId` (`ID!`) with the relation field `workunit` to Core's `Workunit`. In the field's
   **Details**, set **Deletion Reference Behavior** to **Prevent**: a machine with an edge link cannot be deleted by
   accident.
4. Make `workunitId` and `edgePath` unique: on each field's **Validation**, turn on **Unique**. The signal handler finds a machine by its path,
   so two machines must never share one.
5. Save and deploy the model.
6. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data model | Name | `EdgeMachine` |
| Data model | Module | `mesDevCourse` |
| Field | `workunitId`, `workunit` | `ID!`, relation to `Workunit` |
| Field | `edgePath` | `String!` (for example `demo/plant1/line1/m1`) |
| Field | `integrationProfile` | `String!`: `STANDARD` or `MAPPED` |
| Field | `edgeState` | `JSONObject` |
| Field | `mapperState` | `JSONObject` |
| Field | `unloadedGoodCount`, `unloadedRejectCount` | `Int!`, default `0` |

## Why these fields

- `edgeState` is owned by the signal handler (Lab 5): the last counter values and state it saw, so the next event
  can be turned into a delta.
- `mapperState` is owned by the brownfield mapper (Lab 6): the last raw PLC values for a machine that does not follow
  the standard.
- `unloadedGoodCount` holds counts that arrive while no order is loaded. Core records production only against a
  loaded order, and good parts made between orders still belong in OEE.

## You should see

**Passed**: "EdgeMachine is deployed in mesDevCourse with a unique workunitId."
