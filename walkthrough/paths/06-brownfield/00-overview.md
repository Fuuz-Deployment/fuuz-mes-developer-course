---
lab: "6"
number: 6
labTitle: Brownfield mapping
session: 4
day: 4
labMinutes: 75
summary: Bring in M3, a ControlLogix programmed for its HMI and not for an MES. Map its integer state, OEM alarm numbers and resettable counters onto the line standard at the edge, so nothing to the right of the topic changes.
sims: [simsLogix]
packages: [MES Core, Plant Sim ControlLogix EtherNet-IP]
prereqs: [l05.all]
checkpoint: M3 reports Core states and fault-named stops and correct counts after a counter reset, with no change to System 02 or any MES flow.
title: What you will build
minutes: 3
check: self.read
homeworkSteps: [02-gap-checklist]
---
Every plant has a Machine 3: a controller programmed years ago for its HMI, with no tags for the MES. M3 is that
machine, a real Logix program in Fuuz's ControlLogix simulator.

| M3 gives you | The standard expects |
|---|---|
| `Line.State` 0 to 5 | `STOPPED`, `EXECUTE`, `HELD`, ... |
| `AlarmCode` with the OEM's numbers (120 infeed jam, 420 major fault) | The plant's fault codes |
| Counters a download resets to 0 | Monotonic counters |
| No order handshake | G7 and G8 tags |

You build `Edge 02 - Brownfield Mapper`, which keeps M3's raw tag image in `EdgeMachine.mapperState`, translates it
in one JSONata transform, and publishes the same standard signals M1 and M2 do. System 02 does not change.

> **From your world.** Expression tags and gateway scripts did this in Ignition. Here the mapping sits in one Edge flow
> in front of the standard, and the MES behind it never knows M3 is different.
