# Lab 3: Work order screens

**Session 2 · 90 min, live · Screens, Screen flows**

## The situation

A planner gets orders from ERP and needs to find them, check them and release them to the floor. This is the first screen people outside the control room will use.

**What you'll build:** A planner can find, create and release work orders to the line.

> **From your world.** The screen designer plays the part of Perspective views or FactoryTalk displays. Screen flows play the part of the scripts behind your buttons.

## Start by hand

Build the work order table and its filter form in the screen designer.

## Build it

1. Build `WorkOrderList`: filter form (status, product, ERP order), table bound to Core's `WorkOrder` with `dataPath: edges` and the status colored, Search, New and Release buttons, and an Open icon on each row (an action column whose navigation reads `$$.rowData.id`). Give it the path `/mesDevCourse/workOrders` in **Routes**.
2. Build `WorkOrderDetail`, with the path `/mesDevCourse/workOrders/:id` in **Routes**: a form bound by `$metadata.urlParameters.id`, number, product and quantity inputs, a Save button that upserts a Planned order, Core's production history for the order underneath, and planned, good, scrap and percent-complete tiles above it, totaled by a `$query` on page load into Screen context.
3. Build the Screen flow `Screen 01 - Release Work Orders` and wire it to the Release button. In MES Core an order runs through an operation (`WorkOrderProcess`) dispatched to a workunit (`WorkOrderProcessDistribution`): the flow creates one of each, on the line's constraint workunit M2, and marks the order Released.

## Check your work

**Checkpoint.** CP3: create an order, release it from the list, and find its Released dispatch on M2's control panel (`/mesDevCourse/controlPanel/M2`).

Before you move on, confirm:

- Every input and column has `dataPath` and `label`.
- Tables use `query.dataPath: "edges"`; forms use `"edges[0]"`.
- Releasing the same order twice doesn't create a second dispatch.

## Reflect

- What does the Release flow check before it changes an order's status? What else should it check at your plant?

## Stuck?

Compare your work with the reference build:

- `solution/screens/WorkOrderList.json`
- `solution/screens/WorkOrderDetail.json`
- `solution/flows/screen/mesDevCourseScreenReleaseOrders.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/screens/WorkOrderList.json`
- `solution/import/screens/WorkOrderDetail.json`
- `solution/import/flows/mesDevCourseScreenReleaseOrders.json` for `Screen 01 - Release Work Orders`

The AI prompt for this lab is in [`prompts/lab-03.md`](../../prompts/lab-03.md).
