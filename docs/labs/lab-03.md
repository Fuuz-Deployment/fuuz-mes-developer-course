# Lab 3: Work order screens

**Day 1 · 90 min · Screens, Screen flows**

## The situation

A planner gets orders from ERP and needs to find them, check them and release them to the floor. This is the first screen people outside the control room will use.

**What you'll build:** A planner can find, create and release work orders.

> **From your world.** The screen designer plays the part of Perspective views or FactoryTalk displays. Screen flows play the part of the scripts behind your buttons.

## Start by hand

Build the work order table and its filter form in the screen designer.

## Build it

1. Build `WorkOrderList`: filter form, table bound to `WorkOrder` with `dataPath: edges`, Search, Open, New and Release buttons.
2. Build `WorkOrderDetail`: a form bound by `$metadata.urlParameters.id`, product and line selects, a Save button, and the production records table.
3. Build the Screen flow `Screen 02 - Release Work Orders` and wire it to the Release button.

## Check your work

**Checkpoint.** CP3: create an order, release it from the list, and see the status change.

Before you move on, confirm:

- Every input and column has `dataPath` and `label`.
- Tables use `query.dataPath: "edges"`; forms use `"edges[0]"`.
- Child elements set `query: { fields: [] }` when the parent already loads the field.

## Reflect

- What does the Release flow check before it changes an order's status? What else should it check at your plant?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/screens/WorkOrderList.json`
- `solution/screens/WorkOrderDetail.json`
- `solution/flows/screen/mesDevCourseScreenReleaseOrders.json`

The AI prompt for this lab is in [`prompts/lab-03.md`](../../prompts/lab-03.md).
