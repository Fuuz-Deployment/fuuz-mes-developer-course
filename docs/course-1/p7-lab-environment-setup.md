# P7. Lab Environment Setup

**60 to 90 minutes · Self-paced · Needs admin rights on your laptop (remote learners)**

## Start here

In Session 3 you connect a three-machine packaging line to your MES. Two machines follow a clean integration standard; the third is a PLC that was never set up for an MES. Today you get all three talking to your application, on the same Fuuz plant simulation suite Fuuz uses in its other training, so Day 2 starts with building, not installing.

Take Bootcamp 301 Parts 1 and 2 before this module. They explain the Edge Gateway, drivers, subscriptions and safe write-back, which this module puts to work.

## What you'll be able to do

- Get your application ready: its time zone set, MES Core installed, the plant simulators running and Line 1's plant data loaded.
- Pair a Fuuz Edge Gateway with your application.
- Run the course line simulators and see live machine values in Fuuz.
- Explain the line integration standard you'll build to, and why MES logic reads only the standard.

> **At Fuuz HQ?** Your lab workstation already has the gateway and simulators installed. Do sections 0, 4, 5 and 6, then confirm with your instructor that you see live values.

## 0. What your application needs, in this order

The course builds on **Fuuz MES Core**, so set up your application in this order. Each step depends on the one before.

1. **Set the application's time zone** in Settings (`/system/configuration/settings/TimeZone`): the Time Zone
   setting's Default Value, `America/Detroit` for Line 1. Shifts, OEE periods and every timestamp depend on it, and it
   is the setting most often missed.
2. **Install MES Core** (Accelerator Package 1.0.12) from the package library. Your labs reuse its plant model, work orders, state history and production history, and call its flows.
3. **Install the plant simulators and their packages** (sections 2 and 3). The packages add the devices the line runs on: `simsFoodPlantOpcua` for Machines 1, 2 and 4 and `simsLogixL83e` for Machine 3.
4. **Load Line 1's plant data onto Core** (section 6).

The in-app walkthrough's first path, **Get your application ready**, takes you through the same order, checks each
step, and ends with a short tour of the designers, the API Explorer, settings and app configurations, the logs and
the installed packages.

## 1. The line you'll connect

```
Line 1 Packaging (demo/plant1/line1)
  M1 Filler        golden standard (PackML), OPC UA
  M2 Capper        golden standard (PackML), OPC UA, line constraint
  M3 Case Packer   legacy ControlLogix PLC, no MES-ready tags, mapped at the edge
```

| Piece | What it is | Runs on |
| --- | --- | --- |
| Fuuz Edge Gateway `sims-gateway` | Subscribes to machine signals and writes back, connected to your application | Docker on your laptop, installed with the simulators |
| Food plant simulator | M1 and M2, the filler and capper on a dairy's PackML filling line, with faults, counts, clean in place and the MES interface tags for the order handshake, andon light and heartbeat. Also M4, the checkweigher, for the optional Lab 6b | Docker on your laptop, `opc.tcp://opcua-food-plant:4840/UA/FoodPlant` |
| ControlLogix simulator | M3: a real Logix tag database programmed for an HMI, not an MES | Docker on your laptop |
| SAP S/4HANA simulator | The ERP for Lab 9 | Docker on your laptop, `http://sap-s4hana:8000` |
| Siemens S7 simulator | A second line for the Line Setup page | Docker on your laptop |

Everything runs on one Docker network, `plant-floor`, so the gateway reaches each simulator by its name. The suite's launch panel (`http://localhost:7990`) starts, stops and updates them.

## 2. Install the simulators

1. Open the suite's [latest release](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest). On Windows, download `Install-MesDeveloperBundle.cmd` and double-click it. On a Mac, download `Install-MesDeveloperBundle-macOS.zip`, double-click it, then double-click the `.command` inside; the first time, confirm it in System Settings, **Privacy & Security**, **Open Anyway** (on macOS 14 and earlier, right-click it and choose **Open**). On Linux, unzip `Install-MesDeveloperBundle-Linux.zip` and double-click the `.sh` inside (or right-click, **Run as a Program**).
2. Let it run. It installs Docker Desktop if the computer has none, then the four simulators and the shared Edge Gateway, `sims-gateway`, and opens the launch panel.

If you installed the Food plant simulator before, press **Update** for it on the launch panel, then **Reset to preset** on its Tags page, so it has the MES interface tags.

## 3. Pair the gateway and install the packages

1. Open the Food plant simulator's **Connect to Fuuz** page from the launch panel. It walks you through pairing: open `http://localhost:5990`, sign in with your Fuuz account and pick your application. The gateway's id is always `sims-gateway`: don't add or rename a gateway in Fuuz, because the simulator packages bind their devices to that id.
2. Install the simulator's package from the same page: **Plant Sim OPC UA Food Plant** adds the `simsFoodPlantOpcua` device. Do the same from the ControlLogix and Siemens S7 simulators' pages: **Plant Sim ControlLogix EtherNet-IP** adds `simsLogixL83e`, and **Plant Sim Siemens S7 (OPC UA)** adds `simsS7Opcua`.
3. Back in Fuuz, confirm the gateway shows as connected, and that each device uses it.

The gateway dials out to your application, so you don't need an inbound firewall rule. If your corporate network blocks the connection, ask IT to allow outbound HTTPS to your application's address, or work from another network.

## 4. See live values

1. On `simsFoodPlantOpcua`, add three subscriptions for M1, the filler, with these ids and nodes: `demo.plant1.line1.m1.State` on `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mirror/StateCurrentText`, `demo.plant1.line1.m1.Count.Good` on `.../FILLER01/Mes/GoodCount` and `demo.plant1.line1.m1.Health.Heartbeat` on `.../FILLER01/Mes/Heartbeat`.
2. Restart `sims-gateway` from the launch panel or Docker Desktop's **Containers** list so it picks up the new subscriptions (or wait up to 15 minutes for its next sync), then watch the values change in Fuuz. The heartbeat ticks every second.
3. Open the `simsLogixL83e` device and confirm its subscriptions receive values too.

Take a screenshot showing live M1 values in Fuuz. It's this module's evidence.

## 5. Read the standard you'll build to

Read `standard/line-integration-standard.md` in the course repository. It defines ten topics, G1 to G10: hierarchy and naming, namespace and transport, machine state and mode, counters, faults, rates, order context, MES handshakes, health and time, and security.

The standard is the course's recommendation, drawn from ISA-95 and PackML. Fuuz doesn't require it to build an MES, but it rests on one rule worth adopting anywhere: **MES logic reads only the standard.** When a machine doesn't follow it, you fix that once at the edge, and the flows and screens never change. M3 is where you'll practice that, in Lab 6.

> **From your world.** If you've ever written the same "is this machine running?" logic three different ways for three OEMs, the standard is the cure. Ask yourself which of G1 to G10 your own plant's lines already meet.

## 6. Load Line 1's plant data

Line 1 needs its shifts, machine states, area, line, machines, products and reasons as MES Core records. The **MES Developer Course** package carries them, together with MES Core itself, the course's training roles, the Machine Control Panel and a week of sample history. In your application, open **Installed Packages**, choose **Install From URL** and paste the package link from the getting-started guide (step 2), then wait for the installation to reach **Completed**. There is nothing to script.

Then open MES Core's **Workunit Management** and find M1 to M4 under Line 1, and open **Course Data** (`/mesCourseData/courseData`) to see the sample history. You'll add the course's own models on top of these in Lab 1.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- MES Core comes first, then the simulators, then Line 1's plant data.
- The Edge Gateway dials out to your application and brings machine signals in as events.
- M1 and M2 follow the standard, PackML underneath; M3 shows what most real lines look like.
- MES logic reads only the standard; the edge maps everything else onto it.
