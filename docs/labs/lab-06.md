# Lab 6: Brownfield mapping

**Session 4 · 75 min: score the gaps on your own after Session 3, then map them live · Edge flows, JSONata**

## The situation

Every plant has a Machine 3: a ControlLogix programmed years ago for the HMI, with an integer state, the OEM's own alarm numbers and no tags for the MES. The MES shouldn't have to know.

**What you'll build:** Machine 3 has none of the standard. Map it at the edge so the MES can't tell the difference.

> **From your world.** You've probably handled machines like this with expression tags or gateway scripts. The difference here is where the mapping lives: at the edge, once, in front of a standard the MES already understands.

## Start by hand

Run `standard/brownfield-gap-checklist.md` against Machine 3 and score each row before writing code.

## Build it

1. Open the ControlLogix simulator from Kojo (its package and the `simsLogixL83e` device came with the course setup), then add three subscriptions to `simsLogixL83e` by running [`lab-06.graphql`](../../starter/subscriptions/lab-06.graphql) in the API Explorer (the device's Subscriptions form makes ids of its own, which the mapper can't read): id `sims.simsLogixL83e.Line_RejectCount` on tag `Line.RejectCount` (DINT), id `sims.simsLogixL83e.Line_FaultCode` on tag `Line.FaultCode` (DINT) and id `sims.simsLogixL83e.HMI_Mode` on tag `HMI_Mode` (SINT). The PLC's tag names have a dot where the ids have an underscore, and one wrong tag name stops the whole device from reading. Restart the gateway so it picks them up. Edge 02 gets one Device Subscription node per tag, all wired to the same Set Context node, and is assigned to your gateway. The node's list searches by subscription name, which has the PLC's dot: look for `Line.State`.
2. Build `Edge 02 - Brownfield Mapper`: keep the raw event, lock, read M3's `EdgeMachine.mapperState`, then in one JSONata transform translate the integer state and the OEM alarm numbers to the standard, and publish standard signals.
3. From the simulator's page, run the infeed jam and major fault scenarios, press the e-stop alarm, and write 0 to `Line.GoodCount`; confirm the states and counts in MES Core stay right.

## Check your work

**Checkpoint.** CP6: M3's state history in Core shows Running, fault states picked by plant fault code, and ESTOP, with correct counts and no change to System 02.

Before you move on, confirm:

- Right after a deploy, M3 shows no state until `Line_State` reports, rather than a made-up STOPPED.
- An e-stop shows as ABORTED, and a jam or major fault as HELD, whatever Line.State says, and warnings like label low don't stop the clock.
- No change was needed in System 02 or any MES flow.

## Reflect

- Which brownfield gaps could only be fixed in the PLC, and which could you map around?
- How would you know if the mapping drifted after a PLC program change?

## Stuck?

Compare your work with the reference build:

- `solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json`
- `standard/brownfield-gap-checklist.md`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseEdgeBrownfieldMapper.json` for `Edge 02 - Brownfield Mapper (Machine 3)`

The AI prompt for this lab is in [`prompts/lab-06.md`](../../prompts/lab-06.md).
