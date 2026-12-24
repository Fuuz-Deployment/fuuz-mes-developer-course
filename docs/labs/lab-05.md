# Lab 5: Golden standard line

**Session 3 · 75 min, live · Edge Gateway, Edge flows, System flows, Document flows**

## The situation

When every machine follows the same standard, the MES needs no machine-specific logic, and adding Machine 4 becomes configuration instead of code.

**What you'll build:** Machines 1 and 2 follow the line standard and feed MES Core with no machine-specific logic.

> **From your world.** If you've used UDTs in Ignition or tag templates in Kepware, the line standard is the same idea, applied across every machine on the line.

## Start by hand

Fill in the `opcua_address` column of `standard/tag-template.csv` for Machine 2, the Food Plant capper, before touching the gateway. Its tags are on the simulator's Tags page; check your answers against the table at the end of `standard/line-integration-standard.md`.

## Build it

1. Open the Food Plant simulator from Kojo (`http://localhost:4880`) and check that the filler and capper on `LINE-FILL1` are running. Its Fuuz package already gave your `sims-gateway` an OPC UA client device, `simsFoodPlantOpcua`, at `opc.tcp://host.docker.internal:4841/UA/FoodPlant`: `host.docker.internal` is how the gateway, in Docker, reaches your computer. M1 is `FILLER01` and M2 is `CAPPER01`.
2. Create the `mes.standardSignal` topic, and give your gateway's user access to it and to the `mesDevCourse` module: follow [Give the gateway access](../../GETTING-STARTED.md#give-the-gateway-access). Without it no signal reaches the topic, and the gateway's log fills with access errors.
3. On `simsFoodPlantOpcua`, add one subscription per M1 and M2 tag in your tag template, with the tag's standard path as its id, such as `demo.plant1.line1.m2.Count.Good` for the capper's `Mes/GoodCount`. Create them in the API Explorer with [`setup-m1.graphql`](../../starter/subscriptions/setup-m1.graphql) (skip it if you ran it during setup) and [`lab-05.graphql`](../../starter/subscriptions/lab-05.graphql): the device's Subscriptions form makes an id of its own, such as `demoPlant1Line1M2CountGood`, which the flow can't read. The count subscriptions have an update frequency of 5 seconds: the filler and capper count about five bottles a second, and a message per bottle swamps System 02. An event carries only that subscription id, at the end of its topic, and the value as a string. Restart the gateway so it picks up the new subscriptions. On the gateway, a Device Subscription node listens to exactly one subscription, so give an Edge flow one node per subscription, all wired to the same next node, and select a subscription in each (a node with none selected never fires). Then assign the flow to your gateway: in **Device Gateways**, open `sims-gateway` and add it on the **Device Gateway Data Flows** tab. An Edge flow that isn't assigned to a gateway never runs. `tools/install.py --gateway <gateway id>` does both for the reference flows.
4. Build `Edge 01 - Standard Signal Normalizer`: device subscription, a JSONata transform that turns the subscription id into a standard signal (reading PackML's `Execute` as `EXECUTE` and unit mode 1 as `PRODUCTION`), and a Mutate node that publishes it to `mes.standardSignal` with the `publishMessages` mutation. On the gateway the Publish node can't find application topics, so Edge flows publish through the API.
5. Build `System 02 - Standard Signal Handler` in the cloud: a topic source (the signal arrives in `value`), a lock per machine (few retries for good counts, many more for rejects, states and faults, because the next one can be minutes away), the `EdgeMachine` and loaded-order queries, a JSONata decision, and an Execute Flow node that calls MES Core's `productionFunctions` flow with `PRODUCE`. Start with the count branch only.
6. Link M1 and M2 to `simsFoodPlantOpcua` (named *sims: OPC UA food plant* in lists), with **Primary** ticked: press **Add mapping** on **Work Unit Device Map** (`/resourceManagement/workunits/workunitDevices`), once for each. Then build `Document 01 - Order Download Handshake` on `ProductionSetupOutput` creates. Device functions come with the driver: write `Mes/OrderNumber`, `Mes/OrderProduct`, `Mes/OrderIdealCycleTime` and `Mes/OrderReq` in the machine's `Mes` folder with the OPC UA driver's `opcuaWrite` function, an array of `{ nodeId, value, dataType }`. The flow finds that folder from the machine's heartbeat subscription, so no node id is typed into it.

## Check your work

**Checkpoint.** CP5: load an order on M2's control panel and watch its good count climb, while M1's units collect on its EdgeMachine record and the order context lands in M2.

Before you move on, confirm:

- Counts go to the order loaded on the workunit, through Core's flow, never by writing `ProductionHistory` directly.
- A counter rollover produces a small positive delta, not a negative one.
- Units counted with no order loaded aren't lost.

## Reflect

- What in the standard would be hardest to get your controls team or machine builders to adopt? How would you make the case?
- Why does the course dispatch orders only to M2, the constraint, and keep the other machines' units on their edge records?

## Stuck?

If the count on M2's control panel stands still, reload the page first: the panel can miss updates while the counts are still being recorded.

If counts stop and the Food plant's machines show "Plant not in production (CIP)", the plant is cleaning: press **Production** on its Live View. It finishes the cleaning cycle first, which can take up to an hour.

Compare your work with the reference build:

- `standard/line-integration-standard.md`
- `solution/flows/edge/mesDevCourseEdgeStandardNormalizer.json`
- `solution/flows/system/mesDevCourseSysStandardSignalHandler.json`
- `solution/flows/document/mesDevCourseDocOrderDownload.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseEdgeStandardNormalizer.json` for `Edge 01 - Standard Signal Normalizer`
- `solution/import/flows/mesDevCourseSysStandardSignalHandler.json` for `System 02 - Standard Signal Handler`
- `solution/import/flows/mesDevCourseDocOrderDownload.json` for `Document 01 - Order Download Handshake`

The AI prompt for this lab is in [`prompts/lab-05.md`](../../prompts/lab-05.md).
