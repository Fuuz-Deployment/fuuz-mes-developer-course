# P7. Lab Environment Setup

**60 to 90 minutes · Self-paced · Needs admin rights on your laptop (remote learners)**

## Start here

In Session 3 you connect a three-machine packaging line to your MES. Two machines follow a clean integration standard; the third is a PLC that was never set up for an MES. Today you get all three talking to your application, so Day 2 starts with building, not installing.

Take Bootcamp 301 Parts 1 and 2 before this module. They explain the Edge Gateway, drivers, subscriptions and safe write-back, which this module puts to work.

## What you'll be able to do

- Get your application ready: its time zone set, MES Core installed, the plant simulators running and Line 1's plant data loaded.
- Pair a Fuuz Edge Gateway with your application.
- Run the course line simulators and see live machine values in Fuuz.
- Explain the line integration standard you'll build to, and why MES logic reads only the standard.

> **At Fuuz HQ?** Your lab workstation already has the gateway, broker and simulators installed. Do sections 0, 4, 5 and 6, then confirm with your instructor that you see live values.

## 0. What your application needs, in this order

The course builds on **Fuuz MES Core**, so set up your application in this order. Each step depends on the one before.

1. **Set the application's time zone** in Settings (`/system/configuration/settings/TimeZone`): the Time Zone
   setting's Default Value, `America/Detroit` for Line 1. Shifts, OEE periods and every timestamp depend on it, and it
   is the setting most often missed.
2. **Install MES Core** (Accelerator Package 1.0.12) from the package library. Your labs reuse its plant model, work orders, state history and production history, and call its flows.
3. **Start the plant simulators and install the `simsLogix` package** (section 3). The package adds the `simsLogixL83e` device that Machine 3 runs on.
4. **Load Line 1's plant data onto Core** (section 6).

The in-app walkthrough's first path, **Get your application ready**, takes you through the same order, checks each
step, and ends with a short tour of the designers, the API Explorer, settings and app configurations, the logs and
the installed packages.

## 1. The line you'll connect

```
Line 1 Packaging (demo/plant1/line1)
  M1 Filler        golden standard, OPC UA
  M2 Capper        golden standard, OPC UA + MQTT vision station, line constraint
  M3 Case Packer   legacy ControlLogix PLC, no MES-ready tags, mapped at the edge
```

| Piece | What it is | Runs on |
| --- | --- | --- |
| Fuuz Edge Gateway | Subscribes to machine signals and writes back, connected to your application | Your laptop |
| Mosquitto | MQTT broker for the M2 vision station | Your laptop, port 1883 |
| `simulators/line_sim.py` | M1 and M2 over OPC UA, with faults, counts and the order handshake | Your laptop, `opc.tcp://localhost:4840/fuuz-course/` |
| Fuuz ControlLogix simulator | M3: a real Logix tag database programmed for an HMI, not an MES | Docker on your laptop, with its own gateway |

## 2. Install and pair the Edge Gateway

1. In your application, open **Device Gateways** and add a gateway. Copy its pairing details.
2. Install the Fuuz Edge Gateway on your laptop, following the installer for your operating system, and pair it using those details.
3. Back in Fuuz, confirm the gateway shows as connected.

The gateway dials out to your application, so you don't need an inbound firewall rule. If your corporate network blocks the connection, ask IT to allow outbound HTTPS to your application's address, or work from another network.

## 3. Start the simulators

```bash
# MQTT broker (Mosquitto), listening on localhost:1883
# then the M1 and M2 simulator, from the course repository:
pip install asyncua paho-mqtt
python simulators/line_sim.py --mqtt-host localhost
```

For M3, install the Fuuz ControlLogix simulator from the Fuuz simulators releases page (`Install-ControlLogix.cmd` on Windows, `install.sh` on macOS or Linux). Its **Connect to Fuuz** page pairs its gateway with your application and installs the **Plant Sim ControlLogix EtherNet-IP** package, which adds the `simsLogixL83e` device.

If Python isn't allowed on your laptop, the Prosys OPC UA Simulation Server can stand in for M1 and M2; `simulators/README.md` explains how.

## 4. See live values

1. Add an OPC UA device for M1 on your gateway, pointing at `opc.tcp://localhost:4840/fuuz-course/`, anonymous access.
2. Browse to `demo.plant1.line1.m1` and subscribe to `State`, `Count.Good` and `Health.Heartbeat`.
3. Watch the values change in Fuuz. The heartbeat should tick at least every five seconds.
4. Open the `simsLogixL83e` device and confirm its subscriptions receive values too.

Take a screenshot showing live M1 values in Fuuz. It's this module's evidence.

## 5. Read the standard you'll build to

Read `standard/line-integration-standard.md` in the course repository. It defines ten topics, G1 to G10: hierarchy and naming, namespace and transport, machine state and mode, counters, faults, rates, order context, MES handshakes, health and time, and security.

The standard is the course's recommendation, drawn from ISA-95 and PackML. Fuuz doesn't require it to build an MES, but it rests on one rule worth adopting anywhere: **MES logic reads only the standard.** When a machine doesn't follow it, you fix that once at the edge, and the flows and screens never change. M3 is where you'll practice that, in Lab 6.

> **From your world.** If you've ever written the same "is this machine running?" logic three different ways for three OEMs, the standard is the cure. Ask yourself which of G1 to G10 your own plant's lines already meet.

## 6. Load Line 1's plant data

Line 1 needs its shifts, machine states, area, line, machines, products and reasons as MES Core records. The
**MES Developer Course Starter** package loads them, with the training roles and the **Course Data** screen. Open
**Installed Packages** (`/system/configuration/installedPackages`), choose **Install From URL**, and use the Starter
link in the course repo's `GETTING-STARTED.md`. (Without the package, the course installer loads the same records:
`python tools/install.py --plant-only` with `FUUZ_API_URL` and `FUUZ_API_TOKEN` set in your shell, never in a file.)

A few minutes after the install, the Starter loads a week of sample history for Line 1, every record with an id that
starts `TEST-`. **Course Data** (`/mesCourseData/courseData`) generates, adds to, resets or removes it, and the
walkthrough's checks ignore it.

Then open MES Core's workunit management screen and find M1 to M4 under Line 1. You'll add the course's own models on top of these in Lab 1.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- MES Core comes first, then the simulators, then Line 1's plant data.
- The Edge Gateway dials out to your application and brings machine signals in as events.
- M1 and M2 follow the standard; M3 shows what most real lines look like.
- MES logic reads only the standard; the edge maps everything else onto it.
