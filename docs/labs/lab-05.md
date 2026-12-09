# Lab 5: Golden standard line

**Session 3 · 75 min, live · Edge Gateway, Edge flows, System flows, Document flows**

## The situation

When every machine follows the same standard, the MES needs no machine-specific logic, and adding Machine 4 becomes configuration instead of code.

**What you'll build:** Machines 1 and 2 follow the line standard and feed MES Core with no machine-specific logic.

> **From your world.** If you've used UDTs in Ignition or tag templates in Kepware, the line standard is the same idea, applied across every machine and both transports.

## Start by hand

Fill in `standard/tag-template.csv` for Machine 2 before touching the gateway.

## Build it

1. Start the Line 1 simulators (`docker compose up -d` in `simulators`). On your gateway, add one OPC UA client device, `line1Opcua`, at `opc.tcp://line-sim:4840/fuuz-course/` for M1 and M2, and an MQTT client device, `labMqttBroker`, at `mqtt://mqtt-broker:1883` for M2's vision station (`demo/plant1/line1/m2/Count/Reject`).
2. Create the `mes.standardSignal` topic, and give your gateway's user access to the `mesDevCourse` module and that topic so Edge flows can publish.
3. Name each M1 and M2 subscription with the tag's standard path, such as `demo.plant1.line1.m2.Count.Good`. An event carries only that subscription id, at the end of its topic, and the value as a string. A running gateway picks up new subscriptions after a restart, or after you remove the device from it and add it back. On the gateway, a Device Subscription node listens to exactly one subscription, so give an Edge flow one node per subscription, all wired to the same next node, and select a subscription in each (a node with none selected never fires). Then assign the flow to your gateway: an Edge flow that isn't assigned to a gateway never runs. `tools/install.py --gateway <gateway id>` does both for the reference flows.
4. Build `Edge 01 - Standard Signal Normalizer`: device subscription, a JSONata transform that turns the subscription id into a standard signal, and a Mutate node that publishes it to `mes.standardSignal` with the `publishMessages` mutation. On the gateway the Publish node can't find application topics, so Edge flows publish through the API.
5. Build `System 02 - Standard Signal Handler` in the cloud: a topic source (the signal arrives in `value`), a lock per machine, the `EdgeMachine` and loaded-order queries, a JSONata decision, and an Execute Flow node that calls MES Core's `productionFunctions` flow with `PRODUCE`. Start with the count branch only.
6. Link M1 and M2 to the line's OPC UA device with a primary `WorkunitDevice` record each, and build `Document 01 - Order Download Handshake` on `ProductionSetupOutput` creates. Device functions come with the driver: write the order tags and `Mes.OrderReq` with the OPC UA driver's `opcuaWrite` function, an array of `{ nodeId, value, dataType }`.

## Check your work

**Checkpoint.** CP5: load an order on M2 in Core's control panel and watch its good count climb, while M1's units collect on its EdgeMachine record and the order context lands in M2.

Before you move on, confirm:

- Counts go to the order loaded on the workunit, through Core's flow, never by writing `ProductionHistory` directly.
- A counter rollover produces a small positive delta, not a negative one.
- Units counted with no order loaded aren't lost.

## Reflect

- What in the standard would be hardest to get your controls team or machine builders to adopt? How would you make the case?
- Why does the course dispatch orders only to M2, the constraint, and keep the other machines' units on their edge records?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `standard/line-integration-standard.md`
- `solution/flows/edge/mesDevCourseEdgeStandardNormalizer.json`
- `solution/flows/system/mesDevCourseSysStandardSignalHandler.json`
- `solution/flows/document/mesDevCourseDocOrderDownload.json`
- `simulators/README.md`

The AI prompt for this lab is in [`prompts/lab-05.md`](../../prompts/lab-05.md).
