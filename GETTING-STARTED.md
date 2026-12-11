# Getting started

This page takes you from nothing to a Fuuz application that is ready for Lab 1 of the MES Developer course. Plan on about an hour and a half. Do the steps in order: each one needs the one before it.

| Step | What you do | About |
| --- | --- | --- |
| 1 | Get a Fuuz application | 10 min |
| 2 | Install the course package | 10 min |
| 3 | Start the simulators | 20 min |
| 4 | Pair your gateway | 10 min |
| 5 | Check that everything is talking | 10 min |
| 6 | Sign up for the course in Fuuz Academy | 5 min |

Instructors who want the finished course in an application, for demos or to compare against a learner's work, add step 7. A test or demo application adds step 8, the test data.

Nothing in this guide needs a script or an API key: every Fuuz step happens in the application, and the simulators start from one file you double-click.

## 1. Get a Fuuz application

You need a Fuuz application of your own, where your user has a developer or administrator role.

- **Workshop learners:** Fuuz gives you a cloud-hosted training application for 30 days. The link is in your welcome email. Sign in and check the environment name at the top of the page: build everything in **Build**.
- **Everyone else:** start a free trial at [fuuz.com/trial](https://www.fuuz.com/trial). Follow the trial's own setup to get into your application.

Open the menu and confirm you can see **Data Models**, **Data Flows** and **Screens**. If you can't, ask your administrator or instructor for a developer role.

## 2. Install the course package

One package, **MES Developer Course**, sets up everything the labs build on:

- **Fuuz MES Core 1.0.12**, the MES accelerator the course builds on from the first hour: the plant model, products, work orders, state and production history, and Core's flows and screens.
- **Line 1's plant data on MES Core:** the Plant 1 shift schedules, Line 1's machine states and state lists, area `PACK`, line `LINE1`, machines `M1` to `M4`, products, the `Default` process, and the scrap and andon reasons.
- **People and access:** the course's training roles (see [Training users and roles](#training-users-and-roles)) and three badge-in employees (`course-operator-1` with badge 1001, `course-operator-2` with 1002 and `course-supervisor-1` with 2001).
- **The Course Data screen** with Line 1's sample history (see below).
- **The Machine Control Panel**, the course's operator screen on MES Core's flows: a status band, the order card and five big buttons that change with the machine's state, sized for desktops, tablets and phones. Line 1's machines and MES Core's own control panel links open it.

It has none of the models, flows or screens the labs build.

1. In your application, open **Installed Packages** (`/system/configuration/installedPackages`) and choose **Install From URL** with
   `https://raw.githubusercontent.com/Fuuz-Deployment/fuuz-mes-developer-course/main/packages/dist/MES%20Developer%20Course%401.0.0.fuuz`
   or download [`MES Developer Course@1.0.0.fuuz`](packages/dist/) and use **Install From File**.
2. Wait for the installation to reach **Completed**. Open it from Installed Packages to follow its stages; it takes a few minutes.
3. Open MES Core's **Workunit Management** (`/resourceManagement/workunits/workunitManagement`) and find M1 to M4 under Line 1, then open `/mesDevCourse/controlPanel/M2` and check M2's control panel loads.

Install it into a new, empty application. An application that already has MES Core or the course's separate packages shouldn't install it: the same records would come from two packages.

### Sample history and the Course Data screen

So every screen has something to show before your own line runs, the package loads a week of sample history for Line 1 within five minutes of the install: machine states (running, starved, blocked, jams and other stops, a team meeting at the start of most day shifts), good counts and scrap with reasons, and each machine's current state. The flow that loads it, **Course Data 02 - First Load**, runs once and then turns its own schedule off.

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

## 3. Start the simulators

The course line runs on your computer, in Docker: Machine 3 is a real ControlLogix program in the Fuuz plant simulator, Machines 1 and 2 follow the course's line integration standard, and Machine 4 is a vendor checkweigher. One starter file starts them all, with the MQTT broker they publish to and a shared Fuuz Edge Gateway named `sims-gateway`, on a Docker network called `plant-floor`. Every machine reaches your application through that one gateway.

1. Download the starter for your computer from the course repository's [simulators](simulators/) folder:
   - **Windows:** `Start-Course-Simulators.cmd`. Double-click it.
   - **macOS:** `Start-Course-Simulators-macOS.zip`. Double-click the zip, then right-click `Start-Course-Simulators.command`, choose **Open**, and confirm (macOS asks the first time because the file comes from the internet).
   - **Linux:** `Start-Course-Simulators.command`. Open it with your terminal app.
2. Let it run. If the computer has no Docker yet, it installs Docker Desktop first (and may ask you to restart and double-click the starter again). The first run downloads about 1 GB. When it finishes, it lists the running simulators and leaves the window open.

It starts these. Your gateway reaches them by name:

| Name on `plant-floor` | What it is | Address for your gateway |
| --- | --- | --- |
| `logix-l83e` | M3, the ControlLogix simulator, with its own page at `http://localhost:7031` | added for you by the Plant Sim package (step 4) |
| `line-sim` | M1 and M2 over OPC UA, M2's vision rejects over MQTT | `opc.tcp://line-sim:4840/fuuz-course/` |
| `mqtt-broker` | Mosquitto, anonymous | `mqtt://mqtt-broker:1883` |
| `checkweigher-sim` | M4, for the optional Lab 6b | (publishes to `mqtt-broker`) |
| `mock-erp` and `erp-tunnel` | Lab 9's mock ERP, with a public `https://...trycloudflare.com` address the starter prints at the end | the printed address |
| `sims-gateway` | the Fuuz Edge Gateway, its page at `http://localhost:5990` | |

Double-click the starter again any time to update and restart them. Docker Desktop's **Containers** list shows each one's output and lets you stop it. If Docker can't run on your laptop, see [simulators/README.md](simulators/README.md) for the alternatives.

At Fuuz HQ, your lab workstation already runs the simulators and a paired gateway: confirm with your instructor that `simsLogixL83e` shows values, then go on to step 5.

## 4. Pair your gateway

The starter opens the simulator's **Connect to Fuuz** page (`http://localhost:7031/#connect`). Follow it to:

1. Pair the gateway with your application: in Fuuz, open **Device Gateways** and add a gateway named `sims-gateway`, as the simulator expects, then enter the pairing code that the gateway's page at `http://localhost:5990` shows.
2. Install the **Plant Sim ControlLogix EtherNet-IP** package, which adds the device `simsLogixL83e` and its tag subscriptions.
3. In Fuuz, open **Device Gateways** and confirm your gateway shows online. Open **Devices**, open `simsLogixL83e`, and make sure its gateway is yours.

## 5. Check that everything is talking

1. In **Devices**, add an OPC UA client device named `line1Opcua` on your gateway, with endpoint `opc.tcp://line-sim:4840/fuuz-course/` and anonymous access.
2. Subscribe to `demo.plant1.line1.m1.State`, `demo.plant1.line1.m1.Count.Good` and `demo.plant1.line1.m1.Health.Heartbeat` (node ids `ns=2;s=` followed by the path), giving each subscription that path as its id. Restart the gateway so it picks up the new subscriptions (in Docker Desktop's **Containers** list, restart `sims-gateway`; or wait, since it picks them up at its next sync within 15 minutes), and watch the values change in Fuuz. The heartbeat ticks at least every five seconds.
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
| `MES Developer Course Solution@1.0.0.fuuz` | The `MES Developer Course` module group and modules, the `mes.standardSignal` topic, the `EdgeMachine` and `OeeShiftResult` models and the Lab 12c lot models, every course flow (Edge 01 to 03, System 01 and 02, Document 01, Integration 01 and 02, Screen 01 and 02), the work order, Line Board and OEE screens with their menu routes, the hourly OEE rollup schedule, Line 1's `EdgeMachine` rows and the Lab 12c traced order |
| `MES Developer Course Andon Add-on@1.0.0.fuuz` | The Lab 12 andon call add-on and the Lab 12b scrap Pareto: the `AndonCall` model and `andonCallNumber` sequence, Core Ext 01 to 03, the Andon Call button, the Andon board and Scrap Pareto screens. It reads `EdgeMachine`, so it needs the solution package (or your own Lab 1 model) |

Two things the packages can't carry, because they depend on your own gateway:

- **Edge flows.** An Edge flow's Device Subscription node listens to one subscription on one gateway, and the flow runs only once it is assigned to that gateway. In the flow designer, open each of Edge 01 to 03, pick your gateway's subscription in its Device Subscription node, save and deploy, then assign the flow to your gateway in **Device Gateways**.
- **The ERP pull.** Integration 01's five-minute schedule is installed turned off. Point the `MockERP` connection at the mock ERP address the simulator starter prints, and turn the schedule on when you reach Lab 9.

Learners never install these two packages: they build the same things in the labs. `solution/` holds the same artifacts as readable files, one per model, flow and screen.

## 8. For test and demo applications: test data

A test or demo application should show data on every screen from the first minute, without anyone running the line by hand. The **Test Data** package does that. Install it last, after the course package and the solution and andon packages, the same way (**Install From File** or **Install From URL** with `packages/dist/MES Developer Course Test Data@1.1.2.fuuz`). It fills in what learners build in the labs, so it goes beyond the starter's sample history.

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

The Operator and Supervisor roles carry their own menus (Line 1, and Supervisor for supervisors, which includes **Course Data**) and open on MES Core's Production Homepage (the Starter installs without the course's own Production Home, which comes with the Solution). The Developer role opens on **Course Data**. Operators are denied the sample history flow. Learners test their own screens and flows by signing in as an operator or supervisor (a second user, or a second browser profile) and checking that the floor sees what it should and nothing more. The operator and supervisor policies name the course's reference flow and screen ids (`mesDevCourseScreenReleaseOrders`, `lineBoard`, `andonBoard` and so on), so keep those ids when you build them in the labs, or add your own ids to the policies.

Each operator and supervisor group also carries **MES Course: load the web app**, a copy of the platform's Web Frontend Access policy: without it a user can sign in but the menu, screens and settings don't load.

How the pieces fit: a user gets roles, a role gets policy groups, and a policy group gets policies. A policy lists `allow` (or `deny`, which always wins) statements of actions on resources: `graphql:query` on `graphql:<module group>:<module>:*`, `orchestration:executeFlow` on `orchestration:dataFlow:<flow id>`, `screen:*` on `screen:<screen id>`, and `websocket:*` on live data. The source is [starter/access.json](starter/access.json). To change a role, edit its policy in **Access Control Policies** (`/system/accessControl/accessControlPolicies`) or change the file and rebuild the package.

The Edge gateway needs no role: pairing it creates its own `gatewayAccess` key.

## Where things are

| You want | Go to |
| --- | --- |
| The course outline and what's in this repository | [README.md](README.md) |
| The packages and how they are built | [packages/](packages/) and [tools/package.py](tools/package.py) |
| The labs | [docs/labs/](docs/labs/) |
| The line integration standard | [standard/line-integration-standard.md](standard/line-integration-standard.md) |
| The simulators | [simulators/README.md](simulators/README.md) |
| The workshop schedule | [delivery/schedule.md](delivery/schedule.md) |
