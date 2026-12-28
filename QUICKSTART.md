# Quick start

In about two and a half hours you go from nothing to a Fuuz application that is ready for Lab 1: MES Core installed, Line 1's plant data and a week of sample history loaded, and four pieces of simulated equipment sending live values through your own Edge Gateway. Do the steps in order, because each one needs the one before it. [GETTING-STARTED.md](GETTING-STARTED.md) has the detail behind each step.

**Prefer to print it?** [QUICKSTART.pdf](QUICKSTART.pdf) is this guide with marked-up screenshots of every step and boxes to tick as you go.

## Before you start

Have these ready:

- Your Fuuz welcome email, with the link to your training application (30 days of access).
- A laptop where you can install software (administrator rights on Windows, your password on a Mac, `sudo` on Linux).
- Docker Desktop (Windows, macOS) or Docker Engine with the compose plugin (Linux), installed and running. The Edge Gateway runs in it. On Windows, don't use a Docker installed inside WSL: Windows Firewall blocks it. If you can't use Docker Desktop, see step 4 of [GETTING-STARTED.md](GETTING-STARTED.md).
- No coding. Most steps are clicks in Fuuz or in Kojo, the app that runs the simulated equipment. Step 4 has a few commands to copy and paste.
- In [Fuuz Academy](https://lms.fuuz.com), the MES Developer Path's Parts 1 to 3 and Bootcamp 301 Parts 1 and 2 done. They explain the platform, the Edge Gateway, drivers and subscriptions that this setup puts to work.

**At Fuuz HQ?** Your lab workstation already runs Kojo, the simulators and a paired gateway. Do steps 1 to 3 and 5 to 7, and ask your instructor to confirm M1 and M3 show values.

**No training application?** Start a free trial at [fuuz.com/trial](https://www.fuuz.com/trial) and follow its setup. Every step below works the same on the trial.

## Setup steps

| Step | What you do | About |
| --- | --- | --- |
| 1 | Sign in to your application | 5 min |
| 2 | Set the application's time zone | 3 min |
| 3 | Install the MES Developer Course package | 15 min |
| 4 | Install Kojo and pair your gateway | 50 min |
| 5 | Check the sample data | 3 min |
| 6 | Set up your users and roles | 10 min |
| 7 | See live values from M1 | 15 min |

### 1. Sign in to your application

- [ ] Open the link in your welcome email and sign in with the email you registered with.
- [ ] Check the environment name in the status bar at the bottom of the page. Build everything in **Build**.
- [ ] Open the menu (☰) and find **Data Models**, **Data Flows** and **Screens** under **Development** (inside Schema & GraphQL, Flows & Scripts and Screens & Documents). If they're missing, your user needs a developer role: tell your instructor now.
- [ ] Write down the date your 30 days end.

### 2. Set the application's time zone

A new application has no time zone, so shifts, OEE periods and timestamps drift by hours. It's the setting learners miss most often.

- [ ] Open **Settings** at `/system/configuration/settings/TimeZone` (App Admin, App Management, Settings).
- [ ] Set **Default Value** to `America/Detroit`, the zone Line 1 runs on, and save with the disk icon.
- [ ] Open `/system/configuration/settings/AlwaysDisplayTimeZones`, click **Default Value** until it shows a check (it starts as a dash) and save, so every timestamp shows its zone.

### 3. Install the MES Developer Course package

One package holds everything the course starts from: MES Core 1.0.12 (plant model, products, work orders, state and production history, and its flows), Line 1 on Core (area `PACK`, line `LINE1`, equipment `M1` to `M4`, the Plant 1 shifts, equipment states and reasons, three products), the training roles, three badge-in employees, the **Course Data** screen and the course control panel. It has none of the models, flows or screens you build in the labs.

- [ ] Open **Installed Packages** at `/system/configuration/installedPackages`. It isn't in the menu, so bookmark it.
- [ ] On the **Manual Installation** tab, paste `https://raw.githubusercontent.com/Fuuz-Deployment/fuuz-mes-developer-course/main/packages/dist/MES%20Developer%20Course%401.16.0.fuuz` under **Install From URL**, click **Standalone** (the install button stays disabled until you do; if the box then shows a check, click it again to clear it), press the install button and confirm the upload. Or download `MES Developer Course@1.16.0.fuuz` from [packages/dist](packages/dist/) and use **Install From File**.
- [ ] Wait for the install to finish, then press search on the **Installed Packages** tab: **MES Developer Course** 1.16.0 is listed. Open its **Current Installation** link, then **Package Installation Logs**, and search again until the newest line is `[INSTALL END]`. The stage can say **completed** before that.
- [ ] Open MES Core's **Workunit Management** (`/resourceManagement/workunits/workunitManagement`), press search, and find M1 to M4 under Line 1.
- [ ] Open `/mesDevCourse/controlPanel/M2` and check that M2's control panel loads. Sign in with badge `1001`.

If the install stops because a model already exists, your application already has a model named like one of Core's (`Area`, `Workcenter`, `Product`, `WorkOrder`). Ask your instructor for a clean application.

### 4. Install Kojo and pair your gateway

The course line runs in **Fuuz Kojo**, an app that runs simulated factory equipment on your computer. You install four of its simulators: the Food plant, whose filling line gives you M1 (filler), M2 (capper) and M4 (checkweigher); the ControlLogix for M3 (case packer); Siemens S7 for the Line Setup page; and SAP S/4HANA for Lab 9. The Fuuz Edge Gateway that reads them, `sims-gateway`, runs in Docker.

- [ ] Download Kojo from its [latest release](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest), move it to a folder where it can stay, and start it. It opens `http://localhost:4880`.
  - Windows: double-click `fuuz-sim-win-x64.exe`. If Windows says it protected your PC, click **More info**, **Run anyway**. If Windows Firewall asks, click **Allow**. If you can't, click **Cancel**: with Docker Desktop, Kojo doesn't need the rule.
  - macOS: in Terminal, in that folder, run `chmod +x fuuz-sim-darwin-arm64`, then `./fuuz-sim-darwin-arm64` (`x64` on an Intel Mac). If macOS can't verify it, click **Done**, then **Open Anyway** in System Settings, **Privacy & Security**, and run it again.
  - Linux: in that folder, run `chmod +x fuuz-sim-linux-x64`, then `./fuuz-sim-linux-x64`.
- [ ] In Kojo, open **All simulators**, **Install and update**, and install **Food plant (OPC UA)**, **Allen-Bradley ControlLogix (EtherNet/IP)**, **Siemens S7 PLCs (S7comm + OPC UA)** and **SAP S/4HANA**.
- [ ] Give the ControlLogix its two addresses, with administrator rights. Run the command for your computer once with `198.18.0.31` and once with `198.18.0.32`:
  - Windows (PowerShell as administrator): `New-NetIPAddress -InterfaceAlias 'Loopback Pseudo-Interface 1' -IPAddress 198.18.0.31 -PrefixLength 32 -SkipAsSource $true`
  - macOS: `sudo ifconfig lo0 alias 198.18.0.31/32`
  - Linux: `sudo ip addr add 198.18.0.31/32 dev lo`
- [ ] On **All simulators**, start all four. Each says **Running**. If Kojo was closed or the computer restarted, start the simulators again on this page: they don't start by themselves.
- [ ] Open Kojo's **Setup wizard** (under **Help**), add your application, and download `docker-compose.yml` in its gateway step. In a terminal in that folder, run `docker network create --subnet 172.30.0.0/24 plant-floor`, then `docker compose -p fuuz-sims-gateway -f docker-compose.yml up -d`.
- [ ] Pair the gateway: open `http://localhost:5990`, enter your Fuuz email, password and domain, click **Continue**, pick your application and click **Create/Log in user**. Its id is always `sims-gateway`: don't add or rename a gateway in Fuuz.
- [ ] Install three packages. Copy each install URL from the simulator's **Fuuz package** tab in Kojo and paste it in **Installed Packages** as in step 3: **Plant Sim OPC UA Food Plant** (1.3.6 or later), **Plant Sim ControlLogix EtherNet-IP** (1.3.4 or later) and **Plant Sim Siemens S7 (OPC UA)** (1.1.5 or later). SAP's package comes in Lab 9.
- [ ] Restart the gateway so it loads the new devices: `docker compose -p fuuz-sims-gateway restart gateway`.
- [ ] In Fuuz, confirm the gateway shows online in **Device Gateways** (`/system/internetOfThings/deviceGateways`), then open **Devices** (`/system/internetOfThings/devices`) and check that `simsFoodPlantOpcua`, `simsLogixL83e` and `simsS7Opcua` are on `sims-gateway`. Devices are listed by name, such as *sims: OPC UA food plant* for `simsFoodPlantOpcua`.

On macOS and Linux, the ControlLogix addresses are gone after a restart: add them again before you start that simulator. Windows keeps them.

The gateway dials out to your application, so Fuuz needs no opening in your company's firewall. If your company network blocks it, ask IT to allow outbound HTTPS to your application's address, or use another network. If something else doesn't work, see step 4 of [GETTING-STARTED.md](GETTING-STARTED.md).

### 5. Check the sample data

Within about ten minutes of the package's install, it loads a week of sample history for Line 1: states, good counts and scrap on M1 to M4, every record with an id starting `TEST-`. Screens then have something to show before your own line counts, and the labs' checks ignore it.

- [ ] Open **Course Data** at `/mesCourseData/courseData` and check that it shows sample states and counts.
- [ ] If it shows none, press **Generate** and confirm. **Remove** deletes it all if you'd rather start with an empty line.

MES Core's **Production Run Functions** flow logs one error for each sample count, because no order is loaded for it. Those errors are expected and change nothing.

### 6. Set up your users and roles

The package adds three roles. Lab 10 builds on them, and you test your screens as the shop floor sees them.

| Role | Give it to |
| --- | --- |
| **MES Course Developer** | You, to build everything (or keep an administrator role) |
| **MES Course Operator** | A test user who runs Line 1 from the control panel |
| **MES Course Supervisor** | A test user who releases orders and answers andon calls |

- [ ] Open **App Users** (`/system/accessControl/users`), press search, open your own user, and check its **Roles** tab has MES Course Developer or administrator.
- [ ] Add a test user for the operator role and one for the supervisor role, and make that role each user's **default**, so its menu loads at sign-in. Operators and supervisors open on MES Core's Production Homepage. A second browser profile lets you stay signed in as yourself.
- [ ] Note the badge-in employees for the control panel: `course-operator-1` (badge `1001`), `course-operator-2` (`1002`) and `course-supervisor-1` (`2001`).

### 7. See live values from M1

- [ ] Copy everything in [setup-m1.graphql](https://github.com/Fuuz-Deployment/fuuz-mes-developer-course/blob/main/starter/subscriptions/setup-m1.graphql), paste it in the API Explorer at `/system/businessIntelligence/graphiQL` and run it. It adds three subscriptions for M1, the filler, to `simsFoodPlantOpcua`:
  - `demo.plant1.line1.m1.State`, its PackML state
  - `demo.plant1.line1.m1.Count.Good`, its good count
  - `demo.plant1.line1.m1.Health.Heartbeat`, its heartbeat
- [ ] Open `simsFoodPlantOpcua` in **Devices** and find the three on its **Subscriptions** tab. Don't add subscriptions in that form: it gives them ids that the labs' flows don't recognize.
- [ ] Restart the gateway so it picks up the new subscriptions: run `docker compose -p fuuz-sims-gateway restart gateway`.
- [ ] Watch the values change in **System**, **Orchestration**, **Event Explorer**, **Device Subscriptions**. The heartbeat ticks every second, and M1's state appears the next time it changes.
- [ ] Take a screenshot of the live M1 values. It's your evidence for the P7 module in Fuuz Academy.

## Readiness check

You're ready for Session 1 when every line below is true. If one isn't, go back to its step, and tell your instructor before the workshop if it still won't pass.

- [ ] You're signed in with build access, and you know your 30-day end date (step 1).
- [ ] The time zone is `America/Detroit` and timestamps show their zone (step 2).
- [ ] **Installed Packages** lists the MES Developer Course package, and its log ends with `[INSTALL END]` (step 3).
- [ ] M1 to M4 show under Line 1 in **Workunit Management**, and M2's control panel accepts badge `1001` (step 3).
- [ ] `sims-gateway` shows online in **Device Gateways** (step 4).
- [ ] `simsFoodPlantOpcua`, `simsLogixL83e` and `simsS7Opcua` are on your gateway, and `simsLogixL83e` receives values for M3 (step 4).
- [ ] **Course Data** shows sample history, or you chose an empty line (step 5).
- [ ] You have the developer role and a test operator and supervisor (step 6).
- [ ] M1's heartbeat ticks in Fuuz, and you saved the screenshot (step 7).

If your instructor installed the in-app walkthrough, its **Get your application ready** path runs most of these checks for you with **Check my work**. Then pass the P8 knowledge exam in Fuuz Academy, skim Lab 1, and leave Kojo and its simulators installed for Session 3.
