# Line Integration Standard (course recommendation)

This is the "golden standard" used throughout the Fuuz MES Developer course. It describes how one production line should expose its machines so an MES built in Fuuz can consume them without per-machine logic.

It is a **recommendation for this training**, not a requirement for building an MES in Fuuz. It borrows from two public standards many controls engineers already know: ISA-95 for the equipment hierarchy and PackML (ISA-TR88.00.02) for machine states and counters.

The one rule that matters most: **MES logic reads only the standard.** When a machine doesn't follow it, the Edge Gateway maps the machine onto it (see `brownfield-gap-checklist.md` and Lab 6). The flows and screens never change.

## G1. Equipment hierarchy and naming

Every signal lives under an ISA-95 path:

```
<site>/<area>/<line>/<machine>/<group>/<signal>
demo/plant1/line1/m2/Count/Good
```

- Lowercase, no spaces, letters and digits only in each segment.
- `machine` is stable for the life of the asset (`m1`, `filler`, `casepacker2`). Don't reuse it.
- The path up to the machine is the work center's `edgePath` in the MES.

## G2. Namespace and transport

| Transport | How the path appears | Direction |
| --- | --- | --- |
| OPC UA | Browse path with dots: `demo.plant1.line1.m2.Count.Good`, string node ids allowed (`ns=2;s=demo.plant1.line1.m2.Count.Good`) | Gateway subscribes; MES writes only G7/G8 tags |
| MQTT | Topic with slashes: `demo/plant1/line1/m2/Count/Reject`; JSON payload `{"value": 12, "timestamp": "2026-12-06T14:00:00Z"}` | Device publishes; QoS 1; retained for `State` and `Mode` only |

## G3. Machine state and mode

| Signal | Type | Values |
| --- | --- | --- |
| `State` | String | `STOPPED`, `IDLE`, `EXECUTE`, `HELD`, `SUSPENDED`, `ABORTED`, `COMPLETE`, `CHANGEOVER` |
| `Mode` | String | `PRODUCTION`, `MAINTENANCE`, `MANUAL` |

- `EXECUTE` is the only producing state. Anything else is downtime unless a planned reason says otherwise.
- `HELD` = stopped by an internal fault. `SUSPENDED` = starved or blocked by a neighbor. `COMPLETE` = the order's units are done. `CHANGEOVER` is planned.

## G4. Counters

| Signal | Type | Rule |
| --- | --- | --- |
| `Count/Good` | DInt | Monotonic, never reset by the PLC except at rollover (2^31, the top of a signed 32-bit counter) |
| `Count/Reject` | DInt | Same rules |
| `Count/Infeed` (optional) | DInt | For lines that track material in |

The MES computes deltas. A PLC that resets counters at shift change breaks this rule and must be mapped.

## G5. Faults and reasons

| Signal | Type | Rule |
| --- | --- | --- |
| `Fault/Code` | Int | 0 = no fault. Otherwise the first-out fault, from the machine's published fault table |
| `Fault/Text` (optional) | String | Human-readable text for the active code |
| `Flow/Blocked`, `Flow/Starved` (optional) | Bool | From neighbor handshakes, so SUSPENDED can be explained |

The fault table (code, text, category) is delivered with the machine and loaded into the line's MES Core state list, as each state's `plcCode`.

## G6. Rates and targets

| Signal | Type | Rule |
| --- | --- | --- |
| `Rate/IdealCycleTime` | Real, seconds | For the current product; used for OEE performance |
| `Rate/CurrentSpeed` (optional) | Real, units/min | For display only |

## G7. Order and product context

Written by the MES, echoed by the PLC:

| Signal | Type | Written by |
| --- | --- | --- |
| `Order/Number` | String | MES |
| `Order/Product` | String | MES |
| `Order/IdealCycleTime` | Real | MES |

## G8. MES handshakes

Request/acknowledge pairs with a timeout (default 10 s):

| Request (MES writes) | Ack (PLC writes) | Meaning |
| --- | --- | --- |
| `Mes/OrderReq` = true | `Mes/OrderAck` = true | New order context is loaded and valid |
| `Mes/LabelReq` = true (optional) | `Mes/LabelAck` = true | A label was printed and applied |

One MES-written output has no ack: `Mes/AndonLight` (String: `OFF`, `RED`, `AMBER`, `BLUE`, `WHITE`, or a color with `_FLASH` once acknowledged). The PLC drives the stack light from it.

The MES clears its request after the ack; the PLC clears its ack when the request drops.

## G9. Health and time

| Signal | Type | Rule |
| --- | --- | --- |
| `Health/Heartbeat` | Int | Increments at least every 5 s; a stalled heartbeat means data is stale |
| Source timestamps | | OPC UA source timestamp or MQTT payload `timestamp`, from a PLC clock synced by NTP |
| Quality | | Bad-quality OPC UA values are not written to the MES |

## G10. Security and ownership

- MES may write only the G7 and G8 tags. Everything else is read-only to the MES.
- The tag map (this document filled in for a line) is under change control. A PLC change that renames a tag needs a matching change in Fuuz.
- Gateway credentials are per site, never shared across sites.

## The course line on Kojo

The course runs Line 1 on the simulators in Fuuz Kojo. M1 and M2 are the Food Plant simulator's filler and capper, whose PackML mirror tags sit close to this standard: the state is a PackML state name (`Execute`), the mode is a PackML unit mode number, and the counters are PackML's processed and defective counts. Their `Mes` folder carries the order, andon and heartbeat tags. The Edge normalizer reads the PackML names and numbers as the standard's words, so you name each subscription with its standard path and point it at the node below. Every node id starts with `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/`, followed by `FILLER01/` for M1 or `CAPPER01/` for M2.

| Standard signal | Food Plant node (after the machine folder) | Notes |
| --- | --- | --- |
| `State` | `Mirror/StateCurrentText` | PackML state: `Execute`, `Held`, `Suspended`, `Stopped`, `Idle`, `Aborted`, `Complete`; acting states such as `Starting` last seconds and are dropped |
| `Mode` | `Mirror/UnitModeCurrent` | 1 Produce, 2 Maintenance, 3 Manual |
| `Count/Good` | `Mes/GoodCount` | Processed minus defective |
| `Count/Reject` | `Mirror/ProdDefectiveCount` | |
| `Fault/Code` | `Mirror/StopReasonId` | The number in the alarm code: `FIL-101` is 101, `CAP-201` is 201, 10 is clean in place |
| `Flow/Blocked`, `Flow/Starved` | `Mirror/EquipmentBlocked`, `Mirror/EquipmentStarved` | Optional |
| `Rate/CurrentSpeed` | `Mirror/CurMachSpeed` | Optional, units per minute |
| `Order/Number`, `Order/Product`, `Order/IdealCycleTime` | `Mes/OrderNumber`, `Mes/OrderProduct`, `Mes/OrderIdealCycleTime` | Written by the MES |
| `Mes/OrderReq`, `Mes/OrderAck` | `Mes/OrderReq`, `Mes/OrderAck` | The equipment acks while the request is up and an order number is set |
| `Mes/AndonLight` | `Mes/AndonLight` | Written by the MES |
| `Health/Heartbeat` | `Mes/Heartbeat` | Counts up once a second |

M3 is Kojo's ControlLogix simulator (`simsLogixL83e`), which ignores the standard and is mapped in Lab 6. M4 is the Food Plant checkweigher `CW01`, a vendor skid with its own tag names, mapped in Lab 6b.

## Files

- `tag-template.csv`: one row per signal for a machine; copy it per machine and fill in the address column.
- `brownfield-gap-checklist.md`: walk a real line, score it against G1 to G10, and plan the mapping.
