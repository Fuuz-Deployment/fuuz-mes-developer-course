# Lab 6b: Stretch: a vendor checkweigher

**Session 4 · 45 min (optional), on your own · Edge flows, JSONata, OPC UA**

## The situation

Machine 3 isn't the only thing on the line that ignores the standard. The checkweigher at the end of the line came from a vendor with its own tag names. It has no state, no mode and no fault code: only its own counters, its weights and a belt.

**What you'll build:** Map the vendor checkweigher onto the standard, inferring its state from what it does report.

> **From your world.** Vendor skids with their own tag lists are the daily diet of anyone who's set up Kepware or Ignition tags on a mixed line. Here the skid gets mapped once, at the edge, onto the same standard signals.

## Start by hand

Open the Food Plant simulator's Tags page and find the checkweigher `CW01` on `LINE-FILL1`. Score rows 2, 4 and 9 of `standard/brownfield-gap-checklist.md` for it, then write down how you'd tell running from stopped, and whether a full reject bin is a stop.

## Build it

1. Workunit M4 and its MAPPED `EdgeMachine` record are already in the seed. On `simsFoodPlantOpcua`, add one subscription each, by running [`lab-06b.graphql`](../../starter/subscriptions/lab-06b.graphql) in the API Explorer (the device's Subscriptions form makes ids of its own, which the mapper can't read), for `CW01/AcceptCount`, `CW01/RejectCount` and `CW01/BeltSpeed` (node ids start `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/`), with the ids `cw01.AcceptCount`, `cw01.RejectCount` and `cw01.BeltSpeed`, the two counters with an update frequency of 5 seconds. Restart the gateway so it picks them up.
2. Build `Edge 03 - Checkweigher Mapper (Machine 4)` with one Device Subscription node per tag (a node with none selected never fires), and assign the flow to your gateway.
3. Map `AcceptCount` and `RejectCount` to the standard counters with `rolloverAt` set to 2^32, since they are 32-bit unsigned counters. Turn `BeltSpeed` into the state: above zero is `EXECUTE`, zero is `STOPPED`. Stamp every signal with the gateway's time and publish to `mes.standardSignal`.
4. On the simulator's Tags page, write 0 to `CW01/AcceptCount`, as an operator resetting the counter would. Confirm M4's good count in MES Core doesn't drop or jump.

## Check your work

**Checkpoint.** Optional: M4 reports counts and stops, with no change to System 02.

Before you move on, confirm:

- When the line stops for clean in place, M4 shows Stopped within seconds of its belt.
- Every M4 signal carries the gateway's time.
- A counter reset doesn't produce a negative or huge count.

## Reflect

- What can't you know about M4 because it has no fault code, and who would you ask to add one?
- Inferring state from belt speed works here. Where would it give you the wrong answer?

## Stuck?

Compare your work with the reference build:

- `solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json`
- `standard/brownfield-gap-checklist.md`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseEdgeCheckweigherMapper.json` for `Edge 03 - Checkweigher Mapper (Machine 4)`

The AI prompt for this lab is in [`prompts/lab-06b.md`](../../prompts/lab-06b.md).
