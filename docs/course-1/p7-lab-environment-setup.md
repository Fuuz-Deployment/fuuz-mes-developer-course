# P7. Lab Environment Setup

**60 to 90 minutes · Self-paced · Needs admin rights on your laptop (remote learners)**

## Start here

In Session 3 you connect a three-machine packaging line to your MES. Two machines follow a clean integration standard; the third is a PLC that was never set up for an MES. Today you get all three talking to your application, so Day 2 starts with building, not installing.

Take Bootcamp 301 Parts 1 and 2 before this module. They explain the Edge Gateway, drivers, subscriptions and safe write-back, which this module puts to work.

## What you'll be able to do

- Get your application ready: MES Core installed, the plant simulators running and Line 1's plant data loaded.
- Pair a Fuuz Edge Gateway with your application.
- Run the course line simulators and see live machine values in Fuuz.
- Explain the line integration standard you'll build to, and why MES logic reads only the standard.

> **At Fuuz HQ?** Your lab workstation already has the gateway, broker and simulators installed. Do sections 0, 4, 5 and 6, then confirm with your instructor that you see live values.

## 0. What your application needs, in this order

The course builds on **Fuuz MES Core**, so set up your application in this order. Each step depends on the one before.

1. **Install MES Core** (Accelerator Package 1.0.12) from the package library. Your labs reuse its plant model, work orders, state history and production history, and call its flows.
2. **Start the plant simulators and install the `simsLogix` package** (sections 2 and 3). The package adds the `simsLogixL83e` device that Machine 3 runs on.
3. **Load Line 1's plant data onto Core** (section 6).

## 1. The line you'll connect

```
Line 1 Packaging (demo/plant1/line1)
  M1 Filler        golden standard, OPC UA
  M2 Capper        golden standard, OPC UA + MQTT vision station, line constraint
  M3 Case Packer   legacy ControlLogix PLC, no MES-ready tags, mapped at the edge
```

| Piece | What it is | Runs on |
| --- | --- | --- |
| Fuuz Edge Gateway `sims-gateway` | Subscribes to machine signals and writes back, connected to your application | Docker on your laptop, installed with the ControlLogix simulator |
| Fuuz ControlLogix simulator | M3: a real Logix tag database programmed for an HMI, not an MES | Docker on your laptop |
| `line-sim` | M1 and M2 over OPC UA, with faults, counts and the order handshake | Docker on your laptop, `opc.tcp://line-sim:4840/fuuz-course/` |
| `mqtt-broker` | Mosquitto, for the M2 vision station and the M4 checkweigher | Docker on your laptop, `mqtt://mqtt-broker:1883` |

Everything runs on one Docker network, `plant-floor`, so the gateway reaches each simulator by its container name.

## 2. Install the ControlLogix simulator and pair the Edge Gateway

1. Install Docker Desktop (Windows or macOS) or Docker Engine (Linux).
2. Install the Fuuz ControlLogix simulator from the [Fuuz simulators releases](https://github.com/Fuuz-Deployment/fuuz-simulators/releases/latest): `Install-ControlLogix.cmd` on Windows, or `install.sh enip-logix` on macOS or Linux. It installs the simulator and a shared Edge Gateway, `sims-gateway`, in Docker.
3. Its **Connect to Fuuz** page walks you through pairing: in your application, open **Device Gateways**, add a gateway named `sims-gateway`, and enter the pairing code the gateway shows at `http://localhost:5990`. Then install the **Plant Sim ControlLogix EtherNet-IP** package from the same page, which adds the `simsLogixL83e` device.
4. Back in Fuuz, confirm the gateway shows as connected, and that `simsLogixL83e` uses your gateway.

The gateway dials out to your application, so you don't need an inbound firewall rule. If your corporate network blocks the connection, ask IT to allow outbound HTTPS to your application's address, or work from another network.

## 3. Start the Line 1 simulators

From the course repository:

```bash
cd simulators
docker compose up -d --build
```

This starts `line-sim` (M1 and M2), `mqtt-broker` and `checkweigher-sim` (M4, for the optional Lab 6b). If Docker isn't an option for them, `simulators/README.md` shows how to run them in Python, or how the Prosys OPC UA Simulation Server can stand in for M1 and M2.

## 4. See live values

1. Add an OPC UA client device named `line1Opcua` on your gateway, pointing at `opc.tcp://line-sim:4840/fuuz-course/`, anonymous access.
2. Subscribe to `demo.plant1.line1.m1.State`, `demo.plant1.line1.m1.Count.Good` and `demo.plant1.line1.m1.Health.Heartbeat` (node ids `ns=2;s=` followed by the path), with the path as each subscription's id.
3. Restart the gateway so it picks up the new subscriptions (`docker compose -p fuuz-sims-gateway restart gateway`), then watch the values change in Fuuz. The heartbeat should tick at least every five seconds.
4. Open the `simsLogixL83e` device and confirm its subscriptions receive values too.

Take a screenshot showing live M1 values in Fuuz. It's this module's evidence.

## 5. Read the standard you'll build to

Read `standard/line-integration-standard.md` in the course repository. It defines ten topics, G1 to G10: hierarchy and naming, namespace and transport, machine state and mode, counters, faults, rates, order context, MES handshakes, health and time, and security.

The standard is the course's recommendation, drawn from ISA-95 and PackML. Fuuz doesn't require it to build an MES, but it rests on one rule worth adopting anywhere: **MES logic reads only the standard.** When a machine doesn't follow it, you fix that once at the edge, and the flows and screens never change. M3 is where you'll practice that, in Lab 6.

> **From your world.** If you've ever written the same "is this machine running?" logic three different ways for three OEMs, the standard is the cure. Ask yourself which of G1 to G10 your own plant's lines already meet.

## 6. Load Line 1's plant data

Line 1 needs its shifts, machine states, area, line, machines, products and reasons as MES Core records, and the course's training roles. The **MES Developer Course Starter** package has all of them:

1. In your application, open **Installed Packages** and choose **Install From URL** with
   `https://raw.githubusercontent.com/Fuuz-Deployment/fuuz-mes-developer-course/main/packages/dist/MES%20Developer%20Course%20Starter%401.0.0.fuuz`,
   or download the file from the repository's `packages/dist/` folder and use **Install From File**.
2. Wait for the installation to reach **Completed**.
3. Open MES Core's **Workunit Management** and find M1 to M4 under Line 1. You'll add the course's own models on top of these in Lab 1.

If you'd rather use the API, `python tools/install.py --plant-only` loads the same plant records from `starter/seed-data.json` (not the roles), with the API URL in `FUUZ_API_URL` and the API key of a developer or administrator in `FUUZ_API_TOKEN`. Keep the key in your shell, never in a file.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- MES Core comes first, then the simulators, then Line 1's plant data.
- The Edge Gateway dials out to your application and brings machine signals in as events.
- M1 and M2 follow the standard; M3 shows what most real lines look like.
- MES logic reads only the standard; the edge maps everything else onto it.
