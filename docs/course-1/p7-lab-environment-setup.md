# P7. Lab Environment Setup

**60 to 90 minutes · Self-paced · Needs admin rights on your laptop (remote learners)**

## Start here

In Session 3 you connect a three-machine packaging line to your MES. Two machines follow a clean integration standard; the third is a PLC that was never set up for an MES. Today you get all three talking to your application, on Fuuz Kojo, the simulated plant Fuuz uses in its other training, so Session 3 starts with building, not installing.

Take Bootcamp 301 Parts 1 and 2 before this module. They explain the Edge Gateway, drivers, subscriptions and safe write-back, which this module puts to work.

## What you'll be able to do

- Get your application ready: its time zone set, the course package installed (MES Core and Line 1's plant data), and the plant simulators running.
- Pair a Fuuz Edge Gateway with your application.
- Run the course line simulators and see live machine values in Fuuz.
- Explain the line integration standard you'll build to, and why MES logic reads only the standard.

> **At Fuuz HQ?** Your lab workstation already has Kojo, the simulators and the gateway installed. Do sections 0, 4, 5 and 6, then confirm with your instructor that you see live values.

## 0. What your application needs, in this order

The course builds on **Fuuz MES Core**, so set up your application in this order. Each step depends on the one before.

1. **Set the application's time zone** in Settings (`/system/configuration/settings/TimeZone`): the Time Zone
   setting's Default Value, `America/Detroit` for Line 1. Shifts, OEE periods and every timestamp depend on it, and it
   is the setting most often missed.
2. **Install the MES Developer Course package.** It holds Fuuz MES Core 1.0.12, Line 1's plant data, the course's training roles, the Machine Control Panel and a week of sample history. Your labs reuse Core's plant model, work orders, state history and production history, and call its flows. In your application, open **Installed Packages**, choose **Install From URL** and paste the package link from step 2 of the [getting-started guide](../../GETTING-STARTED.md), then wait until the newest line in the installation's **Package Installation Logs** is `[INSTALL END]`. The stage can say **completed** before that. Don't install MES Core separately: the same records would come from two packages.
3. **Install the plant simulators and their packages** (sections 2 and 3). The packages add the devices the line runs on: `simsFoodPlantOpcua` for Machines 1, 2 and 4 and `simsLogixL83e` for Machine 3.
4. **Check that Line 1's plant data is there** (section 6).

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
| Fuuz Edge Gateway `sims-gateway` | Subscribes to machine signals and writes back, connected to your application | Docker on your laptop |
| Food plant simulator | M1 and M2, the filler and capper on a dairy's PackML filling line, with faults, counts, clean in place and the MES interface tags for the order handshake, andon light and heartbeat. Also M4, the checkweigher, for the optional Lab 6b | Kojo on your laptop. The gateway reads it at `opc.tcp://host.docker.internal:4841/UA/FoodPlant` |
| ControlLogix simulator | M3: a real Logix tag database programmed for an HMI, not an MES | Kojo on your laptop, at an address of its own, `198.18.0.31` |
| SAP S/4HANA simulator | The ERP for Lab 9 | Kojo on your laptop. The gateway calls it at `http://host.docker.internal:8123` |
| Siemens S7 simulator | A second line for the Line Setup page | Kojo on your laptop. The gateway reads it at `opc.tcp://host.docker.internal:4941` |

**Fuuz Kojo** is an app that runs simulated factory equipment on your computer. Its page, `http://localhost:4880`, installs, starts, stops and updates the simulators. The gateway runs in Docker, where `localhost` would mean the gateway's own container, so it reaches the simulators through `host.docker.internal`, the name Docker gives your computer. The ControlLogix is the exception. Fuuz's EtherNet/IP driver takes an IP address and no port, so that simulator gets an address of its own, as a real controller would.

## 2. Install Kojo and the simulators

Step 3 of the course's [getting-started guide](../../GETTING-STARTED.md) has the download for each kind of computer and every command. In short:

1. Download Kojo from its [latest release](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest) and start it. It isn't signed yet, so Windows and macOS warn you the first time; the guide shows how to go on. If Windows Firewall asks, click **Allow**. If you can't, click **Cancel**: with Docker Desktop, Kojo doesn't need the rule.
2. In Kojo, open **All simulators**, **Install and update**, and install the Food plant, ControlLogix, Siemens S7 and SAP S/4HANA simulators.
3. Give the ControlLogix its two addresses, `198.18.0.31` and `198.18.0.32`, with the command for your computer. This needs administrator rights. On macOS and Linux, repeat it after every restart.
4. Start all four simulators.

## 3. Start and pair the gateway, and install the packages

1. Open Kojo's **Setup wizard**, add your application, and follow its gateway step: download `docker-compose.yml`, create the `plant-floor` network and start the gateway with Docker. The wizard checks each part. On Windows, use Docker Desktop, not a Docker you installed inside WSL yourself: Windows Firewall stops a gateway inside WSL from reaching the simulators. If you can't use Docker Desktop, the getting-started guide shows how to install the gateway on Windows itself.
2. Pair the gateway: open `http://localhost:5990`, sign in with your Fuuz account and pick your application. The gateway's id is always `sims-gateway`: don't add or rename a gateway in Fuuz, because the simulator packages bind their devices to that id.
3. Install the simulators' packages from the install URL on each one's **Fuuz package** tab in Kojo: **Plant Sim OPC UA Food Plant** adds the `simsFoodPlantOpcua` device, **Plant Sim ControlLogix EtherNet-IP** adds `simsLogixL83e`, and **Plant Sim Siemens S7 (OPC UA)** adds `simsS7Opcua`. SAP's package comes in Lab 9.
4. Restart the gateway so it loads the new devices: `docker compose -p fuuz-sims-gateway restart gateway`.
5. Back in Fuuz, confirm the gateway shows as connected, and that each device uses it.

The gateway dials out to your application, so Fuuz needs no opening in your company's firewall. If your corporate network blocks the connection, ask IT to allow outbound HTTPS to your application's address, or work from another network.

## 4. See live values

1. Add three subscriptions for M1, the filler, to `simsFoodPlantOpcua`: its state, good count and heartbeat. Open the API Explorer (`/system/businessIntelligence/graphiQL`) and run the command in [setup-m1.graphql](https://github.com/Fuuz-Deployment/fuuz-mes-developer-course/blob/main/starter/subscriptions/setup-m1.graphql). Don't add them in the device's **Subscriptions** form: it makes an id of its own (`demoPlant1Line1M1State`), and the labs' flows look for the id with dots. If you already did, delete those first, because each name can be used only once.
2. Restart the gateway with `docker compose -p fuuz-sims-gateway restart gateway` so it picks up the new subscriptions, then watch the values change in **System**, **Orchestration**, **Event Explorer**, **Device Subscriptions**. The heartbeat ticks every second, and M1's state appears the next time it changes.
3. Open the `simsLogixL83e` device and confirm its subscriptions receive values too.

Take a screenshot showing live M1 values in Fuuz. It's this module's evidence.

## 5. Read the standard you'll build to

Read `standard/line-integration-standard.md` in the course repository. It defines ten topics, G1 to G10: hierarchy and naming, namespace and transport, machine state and mode, counters, faults, rates, order context, MES handshakes, health and time, and security.

The standard is the course's recommendation, drawn from ISA-95 and PackML. Fuuz doesn't require it to build an MES, but it rests on one rule worth adopting anywhere: **MES logic reads only the standard.** When a machine doesn't follow it, you fix that once at the edge, and the flows and screens never change. M3 is where you'll practice that, in Lab 6.

> **From your world.** If you've ever written the same "is this machine running?" logic three different ways for three OEMs, the standard is the cure. Ask yourself which of G1 to G10 your own plant's lines already meet.

## 6. Check Line 1's plant data

Line 1 needs its shifts, machine states, area, line, machines, products and reasons as MES Core records. The course package you installed first (section 0) loaded them, so there is nothing to script.

Open MES Core's **Workunit Management** and find M1 to M4 under Line 1, and open **Course Data** (`/mesCourseData/courseData`) to see the sample history. You'll add the course's own models on top of these in Lab 1.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- The course package comes first, because MES Core and Line 1's plant data are in it. Then come Kojo, the gateway and the simulators' packages.
- The Edge Gateway dials out to your application and brings machine signals in as events.
- M1 and M2 follow the standard, PackML underneath; M3 shows what most real lines look like.
- MES logic reads only the standard; the edge maps everything else onto it.
