# Lab 6b: Stretch: a vendor skid on MQTT

**Session 4 · 45 min (optional), on your own · Edge flows, JSONata, MQTT**

## The situation

Machine 3 isn't the only thing on the line that ignores the standard. The checkweigher at the end of the line came from a vendor that publishes its own JSON over MQTT, with no timestamps and its alarms packed as bits in one word.

**What you'll build:** Map a vendor checkweigher that publishes its own MQTT JSON, with no timestamps and its alarms packed as bits in one word.

> **From your world.** Bit-packed alarm words and vendor MQTT payloads are the daily diet of anyone who's set up Kepware or Ignition tags on a mixed line. Here both get mapped once, at the edge, onto the same standard signals.

## Start by hand

Score rows 4 and 9 of `standard/brownfield-gap-checklist.md` for the checkweigher, then write down which alarm should win when two bits are set at once.

## Build it

1. Make sure the `checkweigher-sim` container is running (`docker compose ps` in `simulators`); it publishes to the lab broker. Workunit M4 and its MAPPED `EdgeMachine` record are already in the seed.
2. Add an MQTT client device on that broker with one subscription to `vendor/cw01/#`, payload encoding json, and restart the gateway so it picks it up. Use one subscription per topic: when two subscriptions match the same topic, only the first gets the message.
3. Build `Edge 03 - Vendor Checkweigher Mapper`, select that subscription in its Device Subscription node (a node with none selected never fires), and assign the flow to your gateway. Read the payload from `value.parsedValue`, stamp it with the gateway's time, map `cnt_ok` and `cnt_rej` to the standard counters and `st` to the state, and publish to `mes.standardSignal`.
4. Decode the alarm word `aw` in priority order: skid e-stop, load cell fault, belt jam, reject flap air. JSONata has no bitwise operators: bit b of a word is `$floor(aw / $power(2, b)) % 2`.
5. Stop and restart the checkweigher simulator. Its counters start again from zero; confirm M4's counts keep adding up.

## Check your work

**Checkpoint.** Optional: M4 reports counts, stops and the right fault state when two alarm bits are set, with no change to System 02.

Before you move on, confirm:

- With two alarm bits set, the higher-priority fault wins.
- Every M4 signal carries the gateway's time, since the vendor payload has none.
- A checkweigher restart doesn't produce a negative or huge count.

## Reflect

- Why does a bit word need a priority order when M3's AlarmCode didn't?
- What does stamping with gateway time cost you, and when would that matter?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json`
- `simulators/checkweigher_sim.py`
- `standard/brownfield-gap-checklist.md`

The AI prompt for this lab is in [`prompts/lab-06b.md`](../../prompts/lab-06b.md).
