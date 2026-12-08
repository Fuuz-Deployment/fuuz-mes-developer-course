---
lab: "1"
number: 1
labTitle: Your plant on MES Core
session: 1
day: 1
labMinutes: 90
summary: Find Line 1 in MES Core's plant model, follow its relations in GraphQL, then add the two models Core does not have, EdgeMachine and OeeShiftResult, in your own module.
sims: []
packages: [MES Core]
prereqs: [setup.all]
checkpoint: EdgeMachine and OeeShiftResult exist in mesDevCourse, related to Core's Workunit and Schedule, with one EdgeMachine row per machine.
title: What you will build
minutes: 3
check: self.read
---
Before an MES can count anything, it has to know the plant: which line each machine is on, what it makes and when
shifts run. MES Core already models that the way ISA-95 does, so you start by reading it, not rebuilding it.

| Core model | In the lab plant | ISA-95 |
|---|---|---|
| `Area` | `PACK`, Packaging | Area |
| `Workcenter` | `LINE1`, Line 1 | Work center (production line) |
| `Workunit` | `M1` Filler, `M2` Capper, `M3` Case packer, `M4` Checkweigher | Work unit |
| `ScheduleGroup`, `Schedule` | `PLANT1` with `DAY`, `AFTERNOON`, `NIGHT` | Shift calendar |
| `State`, `StateList` | Core's `Running`, `Idle`, ... plus `JAM`, `ESTOP`, ... on `LINE1-PRODUCTION` | Equipment state model |

Then you add what Core does not have, in your own module `mesDevCourse`:

1. **`EdgeMachine`**: one row per workunit, with the machine's standard path at the edge and the state your Edge
   flows keep between events.
2. **`OeeShiftResult`**: OEE per workunit per shift, which Lab 8 fills in.

> **From your world.** If you have built MES tables behind Ignition or used Sepasoft's production model, this is the
> same ISA-95 hierarchy. Here it is a graph of models with relations, and saving a model gives it an API.
