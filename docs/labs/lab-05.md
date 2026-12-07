# Lab 5: Golden standard line

**Day 2 · 75 min · Edge Gateway, Edge flows, Document flows**

## The situation

When every machine follows the same standard, the MES needs no machine-specific logic, and adding Machine 4 becomes configuration instead of code.

**What you'll build:** Machines 1 and 2 follow the line standard and feed the MES with no machine-specific logic.

> **From your world.** If you've used UDTs in Ignition or tag templates in Kepware, the line standard is the same idea, applied across every machine and both transports.

## Start by hand

Fill in `standard/tag-template.csv` for Machine 2 before touching the gateway.

## Build it

1. Start `simulators/line_sim.py` for M1 and M2. In the Edge Gateway, add OPC UA devices for M1 and M2 and an MQTT device for the vision station.
2. Create the `mes.standardSignal` topic, and give your gateway's user access to the `mesDevCourse` module and that topic so Edge flows can query, write and publish.
3. Name each M1 and M2 subscription with the tag's standard path, such as `demo.plant1.line1.m2.Count.Good`. An event carries only that subscription id, at the end of its topic, and the value as a string. A running gateway picks up new subscriptions after a restart, or after you remove the device from it and add it back. In each Edge flow, select the subscriptions in the Device Subscription node: a node with none selected never fires.
4. Build `Edge 01 - Standard Signal Normalizer`: device subscription, a JSONata transform that turns the subscription id into a standard signal, publish to `mes.standardSignal`.
5. Build `Edge 03 - Standard Signal Handler`: topic, lock, query, decide in JSONata, write. Start with the COUNT branch only.
6. Add the `writeOrderContext` device function to M2 and build `Document 02 - Order Download Handshake`.

## Check your work

**Checkpoint.** CP5: start an order on the operator station and watch good counts climb and the order context land in M2.

Before you move on, confirm:

- Only the constraint machine's counts update the work order.
- A counter rollover produces a small positive delta, not a negative one.

## Reflect

- What in the standard would be hardest to get your controls team or machine builders to adopt? How would you make the case?
- Why do only the constraint machine's counts update the work order?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `standard/line-integration-standard.md`
- `solution/flows/edge/mesDevCourseEdgeStandardNormalizer.json`
- `solution/flows/edge/mesDevCourseEdgeStandardSignalHandler.json`
- `solution/flows/document/mesDevCourseDocOrderDownload.json`
- `simulators/README.md`

The AI prompt for this lab is in [`prompts/lab-05.md`](../../prompts/lab-05.md).
