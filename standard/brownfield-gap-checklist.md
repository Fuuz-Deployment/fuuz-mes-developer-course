# Brownfield gap checklist

Use this on a real line before you build anything. Score each item, then decide where the gap is fixed: in the PLC (best), at the Edge (usual), or in the MES (last resort).

| # | Question | Standard | Common gap | Edge mapping pattern (Labs 6 and 6b) |
| --- | --- | --- | --- | --- |
| 1 | Can every machine be named on one ISA-95 path? | G1 | PLC tag names like `Line.State` or `Program:Filler.Rejects` | Map raw tag names to the standard path in the mapper; set `EdgeMachine.integrationProfile = MAPPED` |
| 2 | Is there one state tag per machine? | G3 | An integer state with its own meanings, or only motor, fault and door bits | Translate the integer to the standard state, or derive it in priority order: e-stop, fault, door, running, idle |
| 3 | Are counters monotonic? | G4 | 16- or 32-bit counters that wrap, or reset at shift change or a PLC download | Pass raw values with `rolloverAt`; the handler treats a drop as rollover or reset |
| 4 | Is there a single fault code? | G5 | The OEM's alarm numbers, or faults packed in bits of a word | Translate OEM numbers to the plant's fault table (decode bit words in priority order); keep the table in the mapper and the plant codes in `plcCode` on the line's MES Core state list |
| 5 | Is the ideal rate known per product? | G6 | Only on the HMI or in someone's head | Keep it on `Product.idealCycleTimeSeconds` in the MES |
| 6 | Can the PLC hold order context? | G7 | No spare tags, no change window | Keep the context in the MES only; Document 02 skips the download for MAPPED machines |
| 7 | Are there MES handshakes? | G8 | None | Don't fake one; log and alert instead |
| 8 | Is there a heartbeat and a synced clock? | G9 | Neither | Use gateway receive time; watch the gateway connection status |
| 9 | Does any vendor skid use its own tags or payloads? | G2 | Its own tag names, MQTT JSON without timestamps, no state tag at all | Map its tags in a mapper of their own, infer the state from what it does have, stamp with gateway time when it has none, and publish standard signals (Lab 6b, M4 checkweigher) |
| 10 | Who owns the tag map? | G10 | Nobody | Agree an owner before go-live |

## Scoring

- **Green**: matches the standard. No mapping.
- **Amber**: mappable at the Edge with the patterns above.
- **Red**: data doesn't exist. Needs a PLC change or manual entry on a screen.

A line with any red item on rows 2 to 4 can't produce trustworthy OEE until it's fixed.
