# Line 1 simulators

The reference line runs on two simulators, so every learner has the same line with the same faults.

| Machine | Simulator | Protocol | What it shows |
| --- | --- | --- | --- |
| M1 Filler | `line_sim.py` (this folder) | OPC UA `demo.plant1.line1.m1.*` | Golden standard: state, counts, faults, heartbeat, `Mes.AndonLight` |
| M2 Capper (constraint) | `line_sim.py` | OPC UA `demo.plant1.line1.m2.*`, MQTT `demo/plant1/line1/m2/Count/Reject` | Golden standard plus order context and the `Mes/OrderReq` / `Mes/OrderAck` handshake; rejects come from a vision station over MQTT |
| M3 Case Packer | Fuuz ControlLogix simulator | EtherNet/IP, Allen-Bradley 1756-L83E | Brownfield: a real Logix tag database programmed for the HMI, not for an MES |

M1 and M2 follow the course's line integration standard, which only this script implements. M3 is a controller that was never set up for an MES, which is what most plants have.

## M1 and M2: `line_sim.py`

```bash
pip install asyncua paho-mqtt
# an MQTT broker, e.g. Mosquitto, on localhost:1883
python line_sim.py --mqtt-host localhost
```

Flags: `--speed` runs the line faster than real time; `--fault-rate` sets faults per running second.

The Prosys OPC UA Simulation Server can stand in for M1 and M2 if Python isn't allowed on a laptop: create the nodes listed in `../standard/tag-template.csv` under `demo.plant1.line1.m1` and `.m2`.

For the `writeOrderContext` device function used by Document 02, define a function on the M2 device in the Edge Gateway that writes `Order.Number`, `Order.Product`, `Order.IdealCycleTime` and sets `Mes.OrderReq`. The simulator acknowledges within one second.

For the andon add-on (Lab 12), define a `setAndonLight` function on the M1 and M2 devices that writes its `light` input to `Mes.AndonLight`. The simulator exposes that tag as writable on both machines.

## M3: the Fuuz ControlLogix simulator

A ControlLogix 5580 that answers on EtherNet/IP like the real controller, running a packaging line program with UDTs, program-scoped tags, alarms and fault scenarios. It installs with its own Fuuz device gateway, both in Docker. Install it from [Fuuz simulators](https://github.com/csFuuz/fuuz-simulators):

- Windows: download and run `Install-ControlLogix.cmd` from the latest release.
- macOS or Linux: `curl -fsSL https://github.com/csFuuz/fuuz-simulators/releases/latest/download/install.sh | bash -s -- enip-logix`

The installer opens the simulator's **Connect to Fuuz** page. Follow it to pair the gateway with your application and install the **Plant Sim ControlLogix EtherNet-IP** package (`simsLogix`). The package adds the `simsLogixL83e` device with six subscriptions. For Lab 6, add three more on that device: `Line_RejectCount`, `Line_FaultCode` and `HMI_Mode`. End each subscription id with the tag name, as the package's own subscriptions do: an event carries only the subscription id, at the end of its topic, and the value as a string, so the mapper reads the tag name from there. Restart the gateway after adding subscriptions so it picks them up.

The simulator's own page (port 7031 by default) lets you start and stop the line, raise alarms and run scenarios such as an infeed jam, a major fault and a program download.

What M3 gives you, compared with the standard (score it with `../standard/brownfield-gap-checklist.md` in Lab 6):

| Tag | Type | What it means |
| --- | --- | --- |
| `Line.State` | DINT | 0 Stopped, 1 Running, 2 Idle, 3 Starved, 4 Blocked, 5 Faulted |
| `Line.GoodCount`, `Line.RejectCount` | DINT | Count while running and wrap at 2^31. On the simulator's page you can write 0 to a counter, as a PLC reset or download would |
| `AlarmCode`, `Line.FaultCode` | DINT | The OEM's alarm numbers (1 e-stop, 2 guard door, 101 motor overload, 120 infeed jam, 204 I/O fault, 210 low air, 220 label low, 230 reject bin full, 420 major fault) |
| `HMI_Mode` | SINT | 1 Auto, 2 Manual, 3 Maintenance |
| `Recipe.Name`, `Batch_ID` | STRING | Set from the HMI. No order handshake, and the MES shouldn't write here |

The reference `Edge 02 - Brownfield Mapper` translates these into standard signals, including a table from the OEM's alarm numbers to the plant's fault codes in `ReasonCode.faultCode`.

If a laptop can't run Docker, `python line_sim.py --legacy-m3` adds an older OPC UA stand-in for M3 (`PLC3_*` tags and an MQTT checkweigher). Its tags are different, so you'd write your own mapper for it.

## Machine 4: vendor checkweigher (optional Lab 6b)

`checkweigher_sim.py` plays a checkweigher skid at the end of Line 1 that came with its own controller. It publishes its own JSON over MQTT, with no timestamps:

| Topic | When | Payload |
| --- | --- | --- |
| `vendor/cw01/result` | One per case | `{"seq": 1842, "wt": 12.43, "res": "OK", "cnt_ok": 1790, "cnt_rej": 52, "st": "RUN"}`; `res` is `OK`, `UW` or `OW` |
| `vendor/cw01/status` | Every 5 seconds, and when the belt starts or stops | `{"st": "RUN"}` or `{"st": "STOP", "alm": "E14"}`; E14 belt jam, E22 load cell fault, E31 reject flap air |

```bash
pip install paho-mqtt
python checkweigher_sim.py --mqtt-host <broker> [--mqtt-port 1883]
```

Its counters start again from zero every time it restarts. The reference `Edge 04 - Vendor Checkweigher Mapper` parses these payloads, stamps them with gateway time and publishes standard signals for M4.

M3's ControlLogix also packs its alarms as bits in the `Alarm` word (BOOL[64], read as two DINTs `Alarm[0]` and `Alarm[1]`): bit 0 motor overload (101), 1 e-stop (1), 2 guard door (2), 3 infeed jam (120), 4 I/O fault (204), 10 low air (210), 11 label low, 12 reject bin full, 62 battery low, 63 major fault (420). Lab 6b decodes it in place of `AlarmCode`.

