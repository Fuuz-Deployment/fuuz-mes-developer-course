# Quick start

In about two hours you go from nothing to a Fuuz application that is ready for Lab 1: MES Core installed, Line 1's plant data and a week of sample history loaded, and four pieces of simulated equipment sending live values through your own Edge Gateway. Do the steps in order, because each one needs the one before it. [GETTING-STARTED.md](GETTING-STARTED.md) has the detail behind each step.

## Before you start

Have these ready:

- Your Fuuz welcome email, with the link to your training application (30 days of access).
- A laptop where you can install software (administrator rights on Windows, your password on a Mac, `sudo` on Linux).
- Docker Desktop (Windows, macOS) or Docker Engine (Linux). The simulator installer in step 4 offers to install it if it's missing.
- No coding or scripts. Every step is a click in Fuuz, a download or Docker Desktop, except one pasted command in step 5 (and in step 4 on macOS or Linux).
- In [Fuuz Academy](https://lms.fuuz.com), the MES Developer Path's Parts 1 to 3 and Bootcamp 301 Parts 1 and 2 done. They explain the platform, the Edge Gateway, drivers and subscriptions that this setup puts to work.

**At Fuuz HQ?** Your lab workstation already runs Docker, the simulators and a paired gateway. Do steps 1 to 3 and 6 to 8, and ask your instructor to confirm M3 shows values.

**No training application?** Start a free trial at [fuuz.com/trial](https://www.fuuz.com/trial) and follow its setup. Every step below works the same on the trial.

## Setup steps

| Step | What you do | About |
| --- | --- | --- |
| 1 | Sign in to your application | 5 min |
| 2 | Set the application's time zone | 3 min |
| 3 | Install the MES Developer Course package | 15 min |
| 4 | Install the plant simulator and pair your gateway | 30 min |
| 5 | Start the Line 1 simulators | 10 min |
| 6 | Check the sample data | 3 min |
| 7 | Set up your users and roles | 10 min |
| 8 | See live values from M1 | 15 min |

### 1. Sign in to your application

- [ ] Open the link in your welcome email and sign in with the email you registered with.
- [ ] Check the environment name in the status bar at the bottom of the page. Build everything in **Build**.
- [ ] Open the menu (☰) and find **Data Models**, **Data Flows** and **Screens** under **Development**. If they're missing, your user needs a developer role: tell your instructor now.
- [ ] Write down the date your 30 days end.

### 2. Set the application's time zone

A new application has no time zone, so shifts, OEE periods and timestamps drift by hours. It's the setting learners miss most often.

- [ ] Open **Settings** at `/system/configuration/settings/TimeZone` (App Admin, App Management, Settings).
- [ ] Set **Default Value** to `America/Detroit`, the zone Line 1 runs on, and save with the disk icon.
- [ ] Open `/system/configuration/settings/AlwaysDisplayTimeZones`, tick **Default Value** and save, so every timestamp shows its zone.

### 3. Install the MES Developer Course package

One package holds everything the course starts from: MES Core 1.0.12 (plant model, products, work orders, state and production history, and its flows), Line 1 on Core (area `PACK`, line `LINE1`, equipment `M1` to `M4`, the Plant 1 shifts, equipment states and reasons, three products), the training roles, three badge-in employees, the **Course Data** screen and the course control panel. It has none of the models, flows or screens you build in the labs.

- [ ] Open **Installed Packages** at `/system/configuration/installedPackages`. It isn't in the menu, so bookmark it.
- [ ] Choose **Install From URL** and paste `https://raw.githubusercontent.com/Fuuz-Deployment/fuuz-mes-developer-course/main/packages/dist/MES%20Developer%20Course%401.0.0.fuuz`. Or download `MES Developer Course@1.0.0.fuuz` from [packages/dist](packages/dist/) and use **Install From File**.
- [ ] Wait until the installation shows **Completed**.
- [ ] Open MES Core's **Workunit Management** (`/resourceManagement/workunits/workunitManagement`), press search, and find M1 to M4 under Line 1.
- [ ] Open `/mesDevCourse/controlPanel/M2` and check that M2's control panel loads. Sign in with badge `1001`.

If the install stops because a model already exists, your application already has a model named like one of Core's (`Area`, `Workcenter`, `Product`, `WorkOrder`). Ask your instructor for a clean application.

### 4. Install the plant simulator and pair your gateway

M3, the case packer, is a real ControlLogix program (`logix-l83e`) running in Fuuz's plant simulator. Its installer also starts a Fuuz Edge Gateway, `sims-gateway`, in Docker. Both join a Docker network called `plant-floor`, which the Line 1 simulators join in step 5.

- [ ] Install the ControlLogix simulator from the [Fuuz simulators releases](https://github.com/Fuuz-Deployment/fuuz-simulators/releases/latest):
  - Windows: download and run `Install-ControlLogix.cmd`.
  - macOS or Linux: `curl -fsSL https://github.com/Fuuz-Deployment/fuuz-simulators/releases/latest/download/install.sh | bash -s -- enip-logix`
- [ ] When the installer opens the simulator's **Connect to Fuuz** page, follow it. In Fuuz, open **Device Gateways** (`/system/internetOfThings/deviceGateways`), press **+**, name the gateway `sims-gateway`, and pair it with the code the page shows.
- [ ] On the same page, install the **Plant Sim ControlLogix EtherNet-IP** package. It adds the device `simsLogixL83e` and its tag subscriptions.
- [ ] In Fuuz, confirm the gateway shows online, then open **Devices** (`/system/internetOfThings/devices`), open `simsLogixL83e`, and check that its gateway is yours.

The gateway dials out to your application, so it needs no inbound firewall rule. If your company network blocks it, ask IT to allow outbound HTTPS to your application's address, or use another network.

### 5. Start the Line 1 simulators

M1 (filler) and M2 (capper) follow the course's line integration standard over OPC UA, and M4 is a vendor checkweigher for the optional Lab 6b. They run in Docker next to the plant simulator, with the lab's MQTT broker.

- [ ] Download the course repository: on [its GitHub page](https://github.com/Fuuz-Deployment/fuuz-mes-developer-course), choose **Code**, then **Download ZIP**, and unzip it.
- [ ] Open a terminal in its `simulators` folder and paste `docker compose up -d --build`. It starts `mqtt-broker` (Mosquitto on port 1883), `line-sim` (M1 and M2 on `opc.tcp://line-sim:4840/fuuz-course/`) and `checkweigher-sim` (M4).
- [ ] In Docker Desktop's **Containers** view, check that all three are running.

If another Fuuz simulator already started a broker called `mqtt-broker`, run `docker compose up -d --build line-sim checkweigher-sim` instead.

### 6. Check the sample data

Within five minutes of the package's install, it loads a week of sample history for Line 1: states, good counts and scrap on M1 to M4, every record with an id starting `TEST-`. Screens then have something to show before your own line counts, and the labs' checks ignore it.

- [ ] Open **Course Data** at `/mesCourseData/courseData` and check that it shows sample states and counts.
- [ ] If it shows none, press **Generate** and confirm. **Remove** deletes it all if you'd rather start with an empty line.

MES Core's **Production Run Functions** flow logs one error for each sample count, because no order is loaded for it. Those errors are expected and change nothing.

### 7. Set up your users and roles

The package adds three roles. Lab 10 builds on them, and you test your screens as the shop floor sees them.

| Role | Give it to |
| --- | --- |
| **MES Course Developer** | You, to build everything (or keep an administrator role) |
| **MES Course Operator** | A test user who runs Line 1 from the control panel |
| **MES Course Supervisor** | A test user who releases orders and answers andon calls |

- [ ] Open **App Users** (`/system/accessControl/users`), press search, open your own user, and check its **Roles** tab has MES Course Developer or administrator.
- [ ] Add a test user for the operator role and one for the supervisor role, and make that role each user's **default**, so its menu loads at sign-in. Operators and supervisors open on MES Core's Production Homepage. A second browser profile lets you stay signed in as yourself.
- [ ] Note the badge-in employees for the control panel: `course-operator-1` (badge `1001`), `course-operator-2` (`1002`) and `course-supervisor-1` (`2001`).

### 8. See live values from M1

- [ ] In **Devices**, add an OPC UA device on your gateway pointing at `opc.tcp://line-sim:4840/fuuz-course/`, with anonymous access.
- [ ] Subscribe to `demo.plant1.line1.m1.State`, `Count.Good` and `Health.Heartbeat`.
- [ ] Restart the gateway so it picks up the new subscriptions: in Docker Desktop's **Containers** view, press restart on `fuuz-sims-gateway`. Or wait: it picks them up at its next sync, within 15 minutes.
- [ ] Watch the values change in Fuuz. The heartbeat ticks at least every five seconds.
- [ ] Take a screenshot of the live M1 values. It's your evidence for the P7 module in Fuuz Academy.

## Readiness check

You're ready for Session 1 when every line below is true. If one isn't, go back to its step, and tell your instructor before the workshop if it still won't pass.

- [ ] You're signed in with build access, and you know your 30-day end date (step 1).
- [ ] The time zone is `America/Detroit` and timestamps show their zone (step 2).
- [ ] **Installed Packages** lists the MES Developer Course package as completed (step 3).
- [ ] M1 to M4 show under Line 1 in **Workunit Management**, and M2's control panel accepts badge `1001` (step 3).
- [ ] `sims-gateway` shows online in **Device Gateways** (step 4).
- [ ] `simsLogixL83e` receives values for M3 (step 4).
- [ ] `mqtt-broker`, `line-sim` and `checkweigher-sim` are running in Docker (step 5).
- [ ] **Course Data** shows sample history, or you chose an empty line (step 6).
- [ ] You have the developer role and a test operator and supervisor (step 7).
- [ ] M1's heartbeat ticks in Fuuz, and you saved the screenshot (step 8).

If your instructor installed the in-app walkthrough, its **Get your application ready** path runs most of these checks for you with **Check my work**. Then pass the P8 knowledge exam in Fuuz Academy, skim Lab 1, and leave the simulators installed for Session 3.
