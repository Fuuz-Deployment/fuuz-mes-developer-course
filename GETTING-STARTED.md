# Getting started

This page takes you from nothing to a Fuuz application that is ready for Lab 1 of the MES Developer course. Plan on about two hours. Do the steps in order: each one needs the one before it.

| Step | What you do | About |
| --- | --- | --- |
| 1 | Get a Fuuz application | 10 min |
| 2 | Install the course package | 10 min |
| 3 | Install Kojo and start the simulators | 25 min |
| 4 | Start and pair your gateway, and install the simulator packages | 25 min |
| 5 | Check that everything is talking | 10 min |
| 6 | Sign up for the course in Fuuz Academy | 5 min |

Instructors who want the finished course in an application, for demos or to compare against a learner's work, add step 7. A test or demo application adds step 8, the test data.

Nothing in this guide needs coding or an API key. Every Fuuz step happens in the application, and the simulators run in **Fuuz Kojo**, an app on your computer. You copy and paste a few commands to start the gateway and give the simulated PLC its address.

## 1. Get a Fuuz application

You need a Fuuz application of your own, where your user has a developer or administrator role.

- **Workshop learners:** Fuuz gives you a cloud-hosted training application for 30 days. The link is in your welcome email. Sign in and check the environment name at the top of the page: build everything in **Build**.
- **Everyone else:** start a free trial at [fuuz.com/trial](https://www.fuuz.com/trial). Follow the trial's own setup to get into your application.

Open the menu and confirm you can see **Data Models**, **Data Flows** and **Screens**. If you can't, ask your administrator or instructor for a developer role.

Then set the application's time zone, the setting most often missed. Shift boundaries, OEE periods and every timestamp the labs record depend on it. Open **Settings** (`/system/configuration/settings/TimeZone`), set the **Time Zone** setting's **Default Value** to your plant's zone (Line 1 runs on `America/Detroit`), and save. While you are there, set **Always Display Time Zones** to `true` (the box starts as a dash: click it until it shows a check), so every timestamp shows its zone. A role or a user can override both on the setting's other tabs.

## 2. Install the course package

One package, **MES Developer Course**, sets up everything the labs build on:

- **Fuuz MES Core 1.0.12**, the MES accelerator the course builds on from the first hour: the plant model, products, work orders, state and production history, and Core's flows and screens.
- **Line 1's plant data on MES Core:** the Plant 1 shift schedules, Line 1's machine states and state lists, area `PACK`, line `LINE1`, machines `M1` to `M4`, products, the `Default` process, and the scrap and andon reasons.
- **People and access:** the course's training roles (see [Training users and roles](#training-users-and-roles)) and three badge-in employees (`course-operator-1` with badge 1001, `course-operator-2` with 1002 and `course-supervisor-1` with 2001).
- **The Course Data screen** with Line 1's sample history (see below).
- **The Machine Control Panel**, the course's operator screen on MES Core's flows: a status band, the order card and five big buttons that change with the machine's state, sized for desktops, tablets and phones. Line 1's machines and MES Core's own control panel links open it.

It has none of the models, flows or screens the labs build.

1. In your application, open **Installed Packages** (`/system/configuration/installedPackages`), go to the **Manual Installation** tab and use **Install From URL** with
   `https://raw.githubusercontent.com/Fuuz-Deployment/fuuz-mes-developer-course/main/packages/dist/MES%20Developer%20Course%401.18.0.fuuz`
   or download [`MES Developer Course@1.18.0.fuuz`](packages/dist/) and use **Install From File**. Click **Standalone** first (the install button stays disabled until you do; if the box then shows a check, click it again to clear it), and confirm when Fuuz asks whether to upload the package.
2. Wait for the installation to finish, which takes a few minutes. Open it from Installed Packages, then open **Package Installation Logs** and search again until the newest line is `[INSTALL END]`. The stage can say **completed** before that, while the package is still loading.
3. Open MES Core's **Workunit Management** (`/resourceManagement/workunits/workunitManagement`) and find M1 to M4 under Line 1, then open `/mesDevCourse/controlPanel/M2` and check M2's control panel loads.

Install it into a new, empty application. An application that already has MES Core or the course's separate packages shouldn't install it: the same records would come from two packages.

### Sample history and the Course Data screen

So every screen has something to show before your own line runs, the package loads a week of sample history for Line 1 within about ten minutes of the install: machine states (running, starved, blocked, jams and other stops, a team meeting at the start of most day shifts), good counts and scrap with reasons, and each machine's current state. The flow that loads it, **Course Data 02 - First Load**, runs once and then turns its own schedule off.

### When a machine state ends

MES Core writes a machine state record when the state starts. Its flow **Back Fill End Dates of Workunit History** adds the end time once the next state starts, but MES Core installs that flow without a schedule. The course package adds one, **Course Data 04 - End Machine States every minute**, so a state or a stop that ended gets its end time within about a minute, and the reports in Labs 2 and 7 list only what is still open.

If your application had the course before version 1.2.0, add the schedule yourself: in **Data Flow Schedules**, create a schedule for **Back Fill End Dates of Workunit History**, add a frequency with the cron expression `* * * * *`, and make both active.

### Manage the sample history

Open **Course Data** (`/mesCourseData/courseData`, the Developer role's home screen and in the Supervisor menu) to manage it. Each button asks before it changes anything, and each runs as one flow, **Course Data 01 - Sample History** (`mesCourseDataSampleHistory`):

| Button | What it does |
| --- | --- |
| **Generate** | Fills any gaps in the last 7 days. Safe to press any time: it never duplicates a record. |
| **Add a week** | Adds a week before the oldest sample day, up to 30 days. |
| **Reset** | Deletes the sample history and loads a fresh last 7 days. |
| **Remove** | Deletes all sample history and clears each machine's sample current state. |

Each press writes one line to **Data Flow Logs**, such as "Course sample data (reset): Reset: removed 611 sample states and 1524 counts, then added 611 states and 1524 counts." MES Core's **Production Run Functions** flow runs on every new count record and logs an error for each sample count ("Variable \"$workunitId\" ... was not provided"), because no order is loaded for it. Those errors are expected and change nothing.

Every sample record's id starts with `TEST-` (`TEST-WSH-` states, `TEST-PH-` counts), so it never mixes with what your line records, and the walkthrough's **Check my work** ignores it. A machine you ran for real in the last 8 hours keeps its own current state. Your Document flows fire on the new records when you press Generate, Add a week or Reset after building them. Operators can't run the flow. The sample data lives in its own module group, `mesCourseData`, so the `mesDevCourse` group and module you create in Lab 1 stay yours.

Course Data also loads the records two labs ask for, once the learner has built their models: **Add Lab 1 equipment** adds Line 1's four `EdgeMachine` rows, and **Load the Lab 12c traced order** loads the traced order from `starter/traceability-seed.json`. Each button stays off until its models are deployed, adds only what's missing, and runs flow **Course Data 03 - Lab Records** (`mesCourseDataLabRecords`).

The course package uses MES Core's own `Running`, `Idle`, `Starved`, `Blocked` and `ChangeOver` states and adds Line 1's stop reasons (`JAM`, `ESTOP` and the rest).

## 3. Install Kojo and start the simulators

The course line runs on **Fuuz Kojo**, an app that runs simulated factory equipment on your own computer. Kojo runs the simulators directly on the computer. The Fuuz Edge Gateway that reads them, `sims-gateway`, still runs in Docker, so you need both. Every machine reaches your application through that one gateway.

| Simulator in Kojo | What the course uses it for | Its page | The address its Fuuz device uses |
| --- | --- | --- | --- |
| **Food plant (OPC UA)** | Line 1's filler (M1), capper (M2) and checkweigher (M4) on `LINE-FILL1`, with the MES interface tags for the order download, the andon light and the heartbeat | `http://localhost:7011` | `opc.tcp://host.docker.internal:4841/UA/FoodPlant` |
| **Allen-Bradley ControlLogix (EtherNet/IP)** | M3, a real ControlLogix program with no MES-ready tags (Lab 6) | `http://localhost:7031` | `198.18.0.31`, slot 0 |
| **Siemens S7 PLCs (S7comm + OPC UA)** | A second line for the Line Setup page | `http://localhost:7041` | `opc.tcp://host.docker.internal:4941` |
| **SAP S/4HANA** | The ERP for Lab 9 | `http://localhost:7123` | `http://host.docker.internal:8123` |

You don't type the addresses in the last column: each simulator's Fuuz package sets them. `host.docker.internal` is the name the gateway, inside Docker, uses for your computer. From your own browser, the same computer is `localhost`.

**Install Kojo**

1. Open the [latest release](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest) and download Kojo for your computer:

   | Computer | File |
   | --- | --- |
   | Windows | `fuuz-sim-win-x64.exe` |
   | Mac with Apple silicon | `fuuz-sim-darwin-arm64` |
   | Mac with an Intel processor | `fuuz-sim-darwin-x64` |
   | Linux on Intel or AMD | `fuuz-sim-linux-x64` |
   | Linux on ARM | `fuuz-sim-linux-arm64` |

2. Move the file to a folder where it can stay, because Kojo's shortcut points to it. Then start it:
   - **Windows:** double-click it. If Windows says it protected your PC, click **More info**, then **Run anyway**. If Windows Firewall asks, click **Allow**. If you can't, click **Cancel**: with Docker Desktop, Kojo doesn't need the rule.
   - **macOS:** in Terminal, go to the folder and run `chmod +x fuuz-sim-darwin-arm64`, then `./fuuz-sim-darwin-arm64` (use your file's name). If macOS says it can't verify the file, click **Done**, open System Settings, **Privacy & Security**, click **Open Anyway**, and run it again. If the macOS firewall asks, allow incoming connections.
   - **Linux:** in a terminal, go to the folder and run `chmod +x fuuz-sim-linux-x64`, then `./fuuz-sim-linux-x64` (use your file's name).
3. Kojo opens its page at `http://localhost:4880` and adds a **Fuuz Kojo** shortcut, which you use from then on.

**Install the four simulators**

1. In Kojo, open **All simulators**, then the **Install and update** tab.
2. Click **Install** for each of the four simulators in the table above.

**Give the ControlLogix its addresses**

A Fuuz EtherNet/IP device takes an IP address and no port, so this simulator needs addresses of its own on your computer. It runs two controllers and needs both addresses, although the course uses only the first. Adding them needs administrator rights:

- **Windows:** in PowerShell, opened with **Run as administrator**. Windows keeps the addresses after a restart.

  ```powershell
  New-NetIPAddress -InterfaceAlias 'Loopback Pseudo-Interface 1' -IPAddress 198.18.0.31 -PrefixLength 32 -SkipAsSource $true
  New-NetIPAddress -InterfaceAlias 'Loopback Pseudo-Interface 1' -IPAddress 198.18.0.32 -PrefixLength 32 -SkipAsSource $true
  ```

- **macOS:** in Terminal. Run these again after every restart of the Mac.

  ```bash
  sudo ifconfig lo0 alias 198.18.0.31/32
  sudo ifconfig lo0 alias 198.18.0.32/32
  ```

- **Linux:** in a terminal. Run these again after every restart.

  ```bash
  sudo ip addr add 198.18.0.31/32 dev lo
  sudo ip addr add 198.18.0.32/32 dev lo
  ```

**Start them**

On **All simulators**, click **Start** for each of the four. Each should say **Running**. Click a simulator's name to see its live data, its Fuuz package and its log.

If Kojo was closed or the computer restarted, start the simulators again here: they don't start by themselves.

At Fuuz HQ, your lab workstation already runs the simulators and a paired gateway: confirm with your instructor that `simsFoodPlantOpcua` and `simsLogixL83e` show values, then go on to step 5.

## 4. Start and pair your gateway, and install the simulator packages

Kojo's **Setup wizard** (under **Help**) takes you through the gateway and the first simulator, the Food plant, and checks each step. Its API key is optional: without one, you confirm the package install yourself. The steps below are the same ones, with what this course needs from each.

1. **Add your application:** in the wizard's first step, add your Fuuz application by the address you open it at. Kojo calls an application a *tenant*.
2. **Install Docker** if you don't have it: Docker Desktop on Windows and macOS, or Docker Engine with the compose plugin on Linux. Start it and wait until it says it is running. On Windows, use Docker Desktop, not a Docker you installed inside WSL yourself: Windows Firewall stops a gateway inside WSL from reaching the simulators. With Docker Desktop you need no firewall rule. If you can't use it, see [Windows without Docker Desktop](#windows-without-docker-desktop) below.
3. **Start the gateway:** in the wizard's gateway step, download `docker-compose.yml`. Then, in a terminal in the folder you saved it to, run these two commands. The first creates the gateway's network and is needed only once per computer.

   ```bash
   docker network create --subnet 172.30.0.0/24 plant-floor
   docker compose -p fuuz-sims-gateway -f docker-compose.yml up -d
   ```

4. **Pair the gateway:** on the computer that runs Kojo, open `http://localhost:5990`. Enter your Fuuz email, password and domain (the address you open Fuuz at, without `https://`), click **Continue**, pick your application, keep the suggested gateway user and click **Create/Log in user**. The gateway's id is always `sims-gateway`: there's nothing to type. Don't add a gateway by hand in **Device Gateways** or rename it, because every simulator package binds its device to `sims-gateway` by that id. Pair only one computer with an application: a second gateway with the same id takes over the first one's devices.
5. **Install three simulator packages.** On each simulator's page in Kojo, open the **Fuuz package** tab and copy the install URL. In Fuuz, open **Installed Packages** (`/system/configuration/installedPackages`), go to the **Manual Installation** tab, paste it under **Install From URL**, click **Standalone** (the install button stays disabled until you do; if the box then shows a check, click it again to clear it) and install. Each one has finished when its newest line in **Package Installation Logs** is `[INSTALL END]`.

   | Package | Version | Device it creates |
   | --- | --- | --- |
   | **Plant Sim OPC UA Food Plant** | 1.3.6 or later | `simsFoodPlantOpcua` |
   | **Plant Sim ControlLogix EtherNet-IP** | 1.3.4 or later | `simsLogixL83e` (and `simsLogixL83eSlow`, which the course doesn't use) |
   | **Plant Sim Siemens S7 (OPC UA)** | 1.1.5 or later | `simsS7Opcua` |

   Older versions look for the simulators at addresses that no longer exist. You install SAP S/4HANA's package in Lab 9.
6. **Restart the gateway** so it loads the new devices:

   ```bash
   docker compose -p fuuz-sims-gateway restart gateway
   ```

7. In Fuuz, open **Device Gateways** and confirm `sims-gateway` shows online. Open **Devices** and check that each simulator device is on it.

The packages also add a **Plant Simulators** role with a dashboard for each simulator. The labs don't need it.

### Windows without Docker Desktop

You can install the gateway on Windows itself, on the computer that runs Kojo. Traffic between the two then stays on that computer, so Windows Firewall doesn't block it. This replaces steps 2 and 3 above, and it is the one case where you add the gateway's record yourself.

Do steps 1 to 3 before you install. Without them the gateway takes the computer's name as its ID, and the simulator packages can't use it.

1. In PowerShell, run `hostname`. Copy the name exactly as it prints, with the same capital and small letters.
2. In your application, open **Schema & GraphQL**, **GraphQL API Explorer**. Keep **Application** selected at the top right.
3. Run this, with your computer's name in place of `YOUR-PC-NAME`. The gateway fills in the real address and version later.

   ```graphql
   mutation {
     createDeviceGateway(payload: [{ create: {
       id: "sims-gateway"
       name: "sims-gateway"
       hostname: "YOUR-PC-NAME"
       ipAddress: "127.0.0.1"
       macAddress: "00:00:00:00:00:00"
       applicationVersion: "0.0.0"
       hasUpdates: false
     } }]) { id name hostname }
   }
   ```

   The answer shows `sims-gateway` and your computer's name.
4. On the Fuuz home page, click **Install Gateway**, and run the installer it downloads.
5. The simulator packages use a name that Docker normally sets up. In PowerShell, opened with **Run as administrator**, check if this computer already has it:

   ```powershell
   Select-String "host.docker.internal" "$env:SystemRoot\System32\drivers\etc\hosts"
   ```

   If it prints a line with `127.0.0.1` or this computer's own address, go on to step 6. If it prints nothing, run:

   ```powershell
   Add-Content "$env:SystemRoot\System32\drivers\etc\hosts" "`r`n127.0.0.1 host.docker.internal"
   ```

6. Open `http://localhost:5500`. Use that address wherever this course says `http://localhost:5990`. If it doesn't open, start **Fuuz Device Gateway** in Windows **Services**.
7. The page should ask you to sign in. If it's signed in already, this computer had a gateway before, and the new one has connected to the old one's application. Sign out with the power icon at the top right.
8. Pair it as in step 4 of the setup above. **Device Gateways** must then list `sims-gateway`. If it lists your computer's name instead, the name in step 3 didn't match.
9. Where the course restarts the gateway with a `docker` command, run `Restart-Service io.mfgx.FuuzDeviceGateway -Force` as administrator instead.

To remove it later, sign out on its page first: Windows keeps the sign-in after an uninstall, and the next gateway on this computer would use it. Then uninstall **Fuuz Device Gateway**, delete the folder `C:\Fuuz Device Gateway`, and delete the hosts line if you added it.

Run only one gateway, the Docker one or this one. Kojo's wizard checks only the Docker one.

### If a simulator doesn't reach Fuuz

| What you see | What to do |
| --- | --- |
| The ControlLogix won't start and its log says `198.18.0.31 is not an address of this computer` | Add both addresses again (step 3). On macOS and Linux they are gone after a restart |
| A simulator won't start because a port is in use | Kojo's **All simulators**, **Ports** tab shows which simulators share a port. If this computer still has the earlier Docker version of the simulators, stop those containers: they use the same ports |
| On Linux, the Siemens S7 log says `listen EACCES` on port 102 | Linux reserves ports below 1024. Run `sudo sysctl -w net.ipv4.ip_unprivileged_port_start=102`, then start it again |
| The simulators run, but no device gets values | Check that the simulators' packages are installed in the application the gateway is paired with, then restart the gateway (step 6). On Windows, also check the Docker Desktop row below |
| Devices show an error such as `Driver unavailable` on the gateway's page | The gateway loaded the devices before their drivers. On the gateway's page (`http://localhost:5990`), open **Device Drivers** and install `opcuaClient`, `ethernetIpPlc` and `HTTPClient`. The devices connect without another restart. Restarting the gateway once more can also install a missing driver |
| No device gets values on Windows, and `docker info --format "{{.OperatingSystem}}"` in PowerShell doesn't print **Docker Desktop** | Docker runs inside WSL, and Windows Firewall blocks its gateway. Stop that gateway (`docker compose -p fuuz-sims-gateway down`), start Docker Desktop, run `docker context use desktop-linux`, then start and pair the gateway again (steps 3 and 4) |
| A device shows no gateway | The gateway is paired under another id, or the package is an older version. Pair again at `http://localhost:5990` and reinstall the package from the simulator's **Fuuz package** tab |
| You signed the gateway in to the wrong application | On the gateway's page, click **Sign out** once and wait about five minutes: the page can keep looking signed in. Then reload it and sign in to the right application |
| The gateway's page doesn't open | Check that Docker is running, then run `docker compose -p fuuz-sims-gateway ps` |
| The gateway image won't download (`Data limit exceeded` or `Too Many Requests`) | The public image site limits downloads per network. Wait and try again, or use another network |

## 5. Check that everything is talking

1. Add three subscriptions for M1, the filler, to `simsFoodPlantOpcua`: its state, good count and heartbeat. Open the API Explorer (`/system/businessIntelligence/graphiQL`) and run:

   ```graphql
   mutation {
     createDeviceSubscription(payload: [
       { create: { id: "demo.plant1.line1.m1.State", name: "demo.plant1.line1.m1.State",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mirror/StateCurrentText"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m1.Count.Good", name: "demo.plant1.line1.m1.Count.Good",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 5,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mes/GoodCount"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m1.Health.Heartbeat", name: "demo.plant1.line1.m1.Health.Heartbeat",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mes/Heartbeat"], storeAndForward: false, continuousValues: false } } }
     ]) { id fullyQualifiedTopicName }
   }
   ```

   Don't add them in the device's **Subscriptions** form: it makes an id of its own (`demoPlant1Line1M1State`), and the labs' flows look for the id with dots. If you already did, delete those first, because each name can be used only once. If the command says a record already exists, it added none of them.
2. Restart the gateway so it picks up the new subscriptions: run `docker compose -p fuuz-sims-gateway restart gateway`, or restart it under `fuuz-sims-gateway` in Docker Desktop's **Containers** list. Then watch the values change in **System**, **Orchestration**, **Event Explorer**, **Device Subscriptions**: the subscription's own page doesn't show them. The heartbeat ticks every second, and M1's state appears the next time it changes.
3. Open `simsLogixL83e` and confirm its subscriptions show values too.

Take a screenshot of the live M1 values: it's your evidence for the P7 module. You add the rest of Line 1's subscriptions in Lab 5.

## 6. Sign up for the course in Fuuz Academy

The course runs in [Fuuz Academy](https://lms.fuuz.com) as the **MES Developer Path**, in the **Fuuz MES Developer** category. The path is free and runs in this order:

1. MES Parts 1 to 3: MES and the industrial stack, the Fuuz platform for MES developers, data models, GraphQL, JSONata and your first data flow.
2. Bootcamp 301 Parts 1 and 2: the Edge Gateway, drivers, subscriptions and safe write-back.
3. MES Parts 4 and 5: this lab environment setup (P7) and the pre-workshop checkpoint (P8).
4. **Fuuz Certified MES Developer: Workshop and Capstone**, the six live sessions and the capstone. Your instructor enrolls you, and its certificate is the credential.

Start the labs at [docs/labs/lab-01.md](docs/labs/lab-01.md), or follow them step by step in the in-app walkthrough if your instructor installed it.

## 7. For instructors: the finished course

Two more packages hold the course's reference build. Install them the same way (Installed Packages, **Install From File** or **Install From URL**), after steps 1 to 3, in this order:

| Package | What it adds |
| --- | --- |
| `MES Developer Course Solution@1.19.0.fuuz` | The `MES Developer Course` module group and modules, the `mes.standardSignal` topic, the `EdgeMachine` and `OeeShiftResult` models and the Lab 12c lot models, every course flow (Edge 01 to 03, System 01 and 02, Document 01 to 03, Integration 01 and 02, Screen 01 and 02), the work order, Line Board and OEE screens with their menu routes, the hourly OEE rollup schedule, Line 1's `EdgeMachine` rows and the Lab 12c traced order |
| `MES Developer Course Andon Add-on@1.3.0.fuuz` | The Lab 12 andon call add-on and the Lab 12b scrap Pareto: the `AndonCall` model and `andonCallNumber` sequence, Core Ext 01 to 03, the Andon Call button, the Andon board and Scrap Pareto screens, and a substitute for the Machine Control Panel with the button in its Andon sheet: every link to the panel opens it, and the original stays as it is. If you already made a substitute for the panel, delete it first, because a screen should have only one. It reads `EdgeMachine`, so it needs the solution package (or your own Lab 1 model) |

Two things the packages can't carry, because they depend on your own gateway:

- **Edge flows.** A Device Subscription node listens to one subscription on one gateway, so a flow needs one node per subscription: 13 in Edge 01, 6 in Edge 02 and 3 in Edge 03. The flows come with one node each. In the flow designer, copy it until you have one per subscription, wire each copy to the same next node, and pick your gateway's subscription in each (the list searches by subscription name). Save and deploy. A flow runs only once it is assigned to the gateway: in **Device Gateways**, open `sims-gateway` and add the three flows on its **Device Gateway Data Flows** tab, then restart the gateway. Course maintainers can do both with `tools/install.py --gateway sims-gateway`.
- **The ERP pull.** Integration 01's five-minute schedule is installed turned off. Install the SAP S/4HANA simulator's package, which creates the `simsSapS4` device, as Lab 9 describes, and turn the schedule on when you reach Lab 9.

Learners never install these two packages: they build the same things in the labs. `solution/` holds the same artifacts as readable files, one per model, flow and screen. To carry on from one of them in your own application, load its copy in [solution/import/](solution/import/README.md).

## 8. For test and demo applications: test data

A test or demo application should show data on every screen from the first minute, without anyone running the line by hand. The **Test Data** package does that. Install it last, after the course package and the solution and andon packages, the same way (**Install From File** or **Install From URL** with `packages/dist/MES Developer Course Test Data@1.4.0.fuuz`). It fills in what learners build in the labs, so it goes beyond the starter's sample history.

| What it adds | Details |
| --- | --- |
| Test work orders | `TEST-WO-101` and `TEST-WO-102` released to M2, ready to load on the control panel; `TEST-WO-103` and `TEST-WO-104` planned, for the Release Orders screen; `TEST-WO-105` on hold; `TEST-WO-100` complete. |
| A rolling Line 1 history | Flow **Test 01 - Rolling Test History** runs every 10 minutes. It keeps the last 7 days of machine states (running, starved, blocked, jams and other stops, a team meeting at the start of most day shifts), good counts, scrap with reasons and andon calls, and 14 days of shift OEE, and sets each machine's current state. |

The first run, within 10 minutes of the install, loads the whole history; later runs add the last half hour and resolve andon calls whose stop has ended. The history is the same on every application and every run (each machine and half hour always gets the same state), so a run never duplicates a record. A machine someone has run for real on the control panel in the last 8 hours keeps its own current state.

Every test record's id starts with `TEST-` (`TEST-WSH-`, `TEST-PH-`, `TEST-SC-`, `TEST-AC-`, `TEST-WO-`). To stop it, turn off the flow's schedule in **Data Flow Schedules**. Never install this package in a learner's application: the labs build these things, and the history would mix with the learner's own. Learners get the starter's sample history instead.

Course maintainers: the fixed records come from [solution/test-data/records.json](solution/test-data/records.json), and the history from [tools/test_history.js](tools/test_history.js); `tools/package.py` builds every package from the repository.

## Training users and roles

The course package adds three roles, each with its own policy group and policy. Assign them in **Users** (`/system/accessControl/users`): add the user, then the role, and mark that role as the user's **default** so its menu and home screen load at sign-in. A user you add gets the `limitedWebAccess` access type, which suits operators and supervisors; give learners `developerAccess`.

| Role | Access type | What the user can do |
| --- | --- | --- |
| **MES Course Developer** | `developerAccess` | Build the MES: every model, flow, connector, screen, live data and MCP tool in the application. Give it to each learner. |
| **MES Course Operator** | `limitedWebAccess` or `webAccess` | Run Line 1 as the shop floor does: read all plant data; open any screen, so MES Core's control panels load with their widgets and dialogs; run the flows those screens call; record production, scrap, defects, states and andon calls; and watch live machine data. The only records operators can delete are their own andon calls (to clear them) and their machine sign-in (to sign out). They can't change data outside the shop floor modules, and they can't run the ERP, order download, OEE rollup, work order release, Line Setup or work order reset flows (an explicit deny policy). The access type keeps them out of the designers. |
| **MES Course Supervisor** | `limitedWebAccess` or `webAccess` | Everything the operator can do, without the deny policy, plus manage work orders and production data: release (Screen 01), dispatch and reset orders, correct and delete production records, answer andon calls, set up new lines on the Line Setup page (browse a gateway device's tags and wire them to equipment), and open the course's Work Orders, OEE, Work Units and Line Setup screens and MES Core's work order, workunit, scrap, defect and production history screens. |

The Operator and Supervisor roles carry their own menus (Line 1, and Supervisor for supervisors, which includes **Course Data**) and open on the course's Production Home (with the separate Starter package, which doesn't include that screen, on MES Core's Production Homepage). The Developer role opens on **Course Data**. Operators are denied the sample history flow. Learners test their own screens and flows by signing in as an operator or supervisor (a second user, or a second browser profile) and checking that the floor sees what it should and nothing more. The operator and supervisor policies name the course's reference flow and screen ids (`mesDevCourseScreenReleaseOrders`, `lineBoard`, `andonBoard` and so on), so keep those ids when you build them in the labs, or add your own ids to the policies.

Each operator and supervisor group also carries **MES Course: load the web app**, a copy of the platform's Web Frontend Access policy: without it a user can sign in but the menu, screens and settings don't load.

How the pieces fit: a user gets roles, a role gets policy groups, and a policy group gets policies. A policy lists `allow` (or `deny`, which always wins) statements of actions on resources: `graphql:query` on `graphql:<module group>:<module>:*`, `orchestration:executeFlow` on `orchestration:dataFlow:<flow id>`, `screen:*` on `screen:<screen id>`, and `websocket:*` on live data. The source is [starter/access.json](starter/access.json). To change a role, edit its policy in **Access Control Policies** (`/system/accessControl/accessControlPolicies`) or change the file and rebuild the package.

The Edge gateway needs no role: pairing it creates its own `gatewayAccess` key. Its user does need one policy, for the course's Edge flows.

### Give the gateway access

Do this in Lab 5, once your `mesDevCourse` module and the `mes.standardSignal` topic exist. The Edge flows read and update the course's records and publish signals as the gateway's user, which starts with access to neither.

1. In the **API Explorer** (`/system/businessIntelligence/graphiQL`), find the id of the user you picked when you paired the gateway:

   ```graphql
   { user(where: { email: { _contains: "gateway" } }, first: 5) { edges { node { id email } } } }
   ```

2. Create the policy and link it to that user, with the id in place of `GATEWAY_USER_ID`. Resource names are case-sensitive:

   ```graphql
   mutation {
     createAccessControlPolicy(payload: [{ create: {
       id: "mesDevCourseGateway"
       name: "MES Course: Edge gateway"
       description: "Lets the course's Edge flows read and update course records and publish signals."
       policy: { statements: [
         { effect: "allow", actions: ["graphql:query", "graphql:update", "graphql:mutate"],
           resources: ["graphql:mesDevCourse:mesDevCourse:*"], rules: [] }
         { effect: "allow", actions: ["graphql:query", "graphql:mutate"],
           resources: ["graphql:system:orchestration:publishMessages:*", "graphql:system:orchestration:publishMessagesResult:*"], rules: [] }
       ] }
     } }]) { id }
     createUserAccessControlPolicy(payload: [{ create: {
       id: "mesDevCourseGateway", userId: "GATEWAY_USER_ID", accessControlPolicyId: "mesDevCourseGateway"
     } }]) { id }
   }
   ```

You need administrator access to the application for this. The policy covers publishing to any topic in the application.

The gateway can go on logging `not authorized` errors for a few minutes after you add the policy. Wait until they stop, then restart the gateway: a machine sends its state only when it changes, so a state sent while access was missing is lost until the gateway reads every tag again at its start.

## Remove the course package

You need this only to take the course out of an application you want to keep using for something else.

1. Clear the control panel of M1 to M4. The course package points these machines at its own control panel, and Fuuz doesn't delete a screen that a machine still uses. MES Core's Workunit Management won't save a machine without a control panel, so open the API Explorer (`/system/businessIntelligence/graphiQL`) and run:

   ```graphql
   mutation {
     updateWorkunit(payload: [
       { where: { id: "M1" }, update: { controlPanelScreenId: null } }
       { where: { id: "M2" }, update: { controlPanelScreenId: null } }
       { where: { id: "M3" }, update: { controlPanelScreenId: null } }
       { where: { id: "M4" }, update: { controlPanelScreenId: null } }
     ]) { id controlPanelScreenId }
   }
   ```

2. In the **Installed Packages** list, tick the row of **MES Developer Course** and press the red **Uninstall** at the top. (On the package's own page, **Uninstall** stays off.) Search in **Package Installation Logs** until the uninstall ends without an error.

If you skip step 1, the uninstall stops with "The Screen document cannot be deleted. It is referenced by one or more documents of type Workunit." By then Fuuz has already removed the `PLANT1` shift group, which every machine needs, so put it back in the same run: add this line above `updateWorkunit` in step 1, run it and uninstall again. Delete the `PLANT1` schedule group afterward.

```graphql
createScheduleGroup(payload: [{ create: { id: "PLANT1", code: "PLANT1", name: "Plant 1 shifts" } }]) { id }
```

## Remove Kojo after the course

Keep Kojo until you finish the workshop, because the labs use it. Removing it doesn't change anything in your Fuuz application.

1. In Kojo, open each simulator and choose **Remove with its data**.
2. Press **Quit** at the top of Kojo's page. It stops every simulator it started.
3. In a terminal, in the folder that holds the Kojo file, remove the app shortcut:
   - Windows: `.\fuuz-sim-win-x64.exe uninstall-shortcuts`
   - macOS: `./fuuz-sim-darwin-arm64 uninstall-shortcuts` (`x64` on an Intel Mac)
   - Linux: `./fuuz-sim-linux-x64 uninstall-shortcuts`
4. Delete the Kojo file and its data folder. The data folder also holds any plants you built yourself, so copy those first.
   - Windows: `%LOCALAPPDATA%\FuuzSim`
   - macOS: `~/Library/Application Support/FuuzSim`
   - Linux: `~/.local/share/fuuz-sim`
5. Remove the ControlLogix's addresses, once for `198.18.0.31` and once for `198.18.0.32`:
   - Windows (PowerShell as administrator): `Remove-NetIPAddress -IPAddress 198.18.0.31 -Confirm:$false`
   - macOS: `sudo ifconfig lo0 -alias 198.18.0.31`, or restart your Mac
   - Linux: `sudo ip addr del 198.18.0.31/32 dev lo`, or restart the computer
6. To remove the gateway too, run `docker compose -p fuuz-sims-gateway down -v` in the folder with its `docker-compose.yml`. This deletes its pairing, so you would have to pair it again to use it.

The simulators also leave a small folder of OPC UA certificates, named `node-opcua-default-nodejs`, in `~/Library/Preferences` on a Mac or `~/.config` on Linux. Other OPC UA software can share that folder, so delete it only if you have none.

## Where things are

| You want | Go to |
| --- | --- |
| The course outline and what's in this repository | [README.md](README.md) |
| The packages and how they are built | [packages/](packages/) and [tools/package.py](tools/package.py) |
| The labs | [docs/labs/](docs/labs/) |
| The line integration standard | [standard/line-integration-standard.md](standard/line-integration-standard.md) |
| The simulators | Kojo at `http://localhost:4880`, its [releases](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases), and the table at the end of [the line standard](standard/line-integration-standard.md) |
| The workshop schedule | [delivery/schedule.md](delivery/schedule.md) |
