---
lab: "3"
number: 3
labTitle: Work orders on Core
session: 2
day: 2
labMinutes: 90
summary: Run orders in MES Core's work order management, then build the release action Core leaves to you, a Screen flow that gives an order its process and sends it to the line's constraint.
sims: []
packages: [MES Core]
prereqs: [l01.all]
checkpoint: Releasing a Planned order creates its process and a distribution to M2, and the order shows Released.
title: What you will build
minutes: 3
check: self.read
---
The first screen a supervisor asks for is the order list. Core has it: **Work Order Management** creates, edits and
tracks orders. What it cannot know is your plant's rule for sending an order to the floor. On Line 1 the rule is
simple: an order runs on the constraint, M2, so releasing it means giving it a process and a **distribution** to M2.

You build:

1. **`Screen 01 - Release Work Orders`**, a Screen flow: check the order, create its process and distribution, set
   the status to Released.
2. **`WorkOrderList`**, the planner's list of Planned orders with a Release button that calls the flow.

> **From your world.** Where a Perspective view or a FactoryTalk display runs a button script in the client, a Fuuz
> button calls a Screen flow on the server, so the rule lives in one place and every screen shares it.
