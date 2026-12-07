# Lab 6b: Stretch: more brownfield mapping

**Day 2 · 45 min (optional) · Edge flows, JSONata, MQTT**

## The situation

Machine 3 isn't the only thing on the line that ignores the standard. Its alarms also live as bits in one word, and the checkweigher at the end of the line came from a vendor that publishes its own JSON over MQTT, with no timestamps.

**What you'll build:** Map two more gaps every plant has: alarms packed as bits in a word, and a vendor skid that publishes its own MQTT JSON with no timestamps.

> **From your world.** Bit-packed alarm words and vendor MQTT payloads are the daily diet of anyone who's set up Kepware or Ignition tags on a mixed line. Here both get mapped once, at the edge, onto the same standard signals.

## Start by hand

Score rows 4 and 9 of `standard/brownfield-gap-checklist.md` for the Alarm word and the checkweigher before you map anything.

## Build it

1. Part A, packed alarm word: replace M3's `AlarmCode` subscription with two on the `Alarm` word read as DINTs, with ids ending `Alarm_0` and `Alarm_1`, and restart the gateway. Extend the Edge 02 mapper to decode the bits in priority order (e-stop, major fault, guard door, motor overload, infeed jam, I/O fault, low air). JSONata has no bitwise operators: bit b of a word is `$floor(word / $power(2, b)) % 2`, and a word with bit 31 set arrives negative.
2. From the simulator's page, raise the guard door alarm, then the e-stop with the guard door still open. The MES should show the guard door fault first, then ABORTED with the e-stop fault.
3. Part B, vendor checkweigher: add work center M4 from `starter/seed-data.json`, start `simulators/checkweigher_sim.py` against the lab broker, and add an MQTT client device on that broker with one subscription to `vendor/cw01/#`.
4. Build `Edge 04 - Vendor Checkweigher Mapper`: parse the vendor payload, stamp it with the gateway's time, map `cnt_ok` and `cnt_rej` to the standard counters, `st` to the state and the vendor alarm to the plant's fault table, and publish to `mes.standardSignal`.
5. Stop and restart the checkweigher simulator. Its counters start again from zero; confirm M4's counts in the MES keep adding up.

## Check your work

**Checkpoint.** Optional: the guard door and e-stop show in the right order from the bit word alone, and M4 reports counts, stops and faults with no change to Edge 03.

Before you move on, confirm:

- With two alarm bits set, the higher-priority fault wins.
- Every M4 signal carries the gateway's time, since the vendor payload has none.
- A checkweigher restart doesn't produce a negative or huge count.

## Reflect

- Why does a bit word need a priority order when AlarmCode didn't?
- What does stamping with gateway time cost you, and when would that matter?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json`
- `solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json`
- `simulators/checkweigher_sim.py`
- `standard/brownfield-gap-checklist.md`

The AI prompt for this lab is in [`prompts/lab-06b.md`](../../prompts/lab-06b.md).
