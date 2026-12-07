---
lab: "5"
number: 5
labTitle: Golden standard line
session: 3
day: 3
labMinutes: 75
summary: Connect M1 and M2, which follow the line standard, through the Edge Gateway. One normalizer publishes standard signals and one handler turns them into Core's state and production history, with no machine-specific logic.
sims: [line-sim]
packages: [MES Core]
prereqs: [l04.all, setup.sims]
checkpoint: A loaded order on M2 gains good counts from the machine, M1 and M2 states land in Core's state history, and the order context reaches M2's PLC.
title: What you will build
minutes: 3
check: self.read
---
When every machine follows the same standard, the MES needs no machine-specific logic, and adding a machine is
configuration, not code. M1 and M2 follow the course's line standard (G1 to G10 in `standard/`), so you can prove it.

| Flow | Type | Job |
|---|---|---|
| `Edge 01 - Standard Signal Normalizer` | Edge | Turns each OPC UA or MQTT tag event into one standard signal on `mes.standardSignal` |
| `System 02 - Standard Signal Handler` | System | Finds the workunit by its edge path, turns counters into deltas, and calls Core: `workunitFunctions` STATE_CHANGE and `productionFunctions` PRODUCE |
| `Document 01 - Order Download Handshake` | Document | When an order is loaded on M2, writes its number, product and ideal cycle time to the PLC |

Edge flows run on the gateway and use JSONata for their logic. Every flow carries comment nodes that say what each
step does.

> **From your world.** UDTs in Ignition and tag templates in Kepware are the same idea, applied to every machine and
> both transports, so the MES never asks which OEM built the machine.
