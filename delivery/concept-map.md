# From Your Platform to Fuuz: A Concept Map

Keep this guide open during the workshop. When a lab names a Fuuz building block, find the thing you already use and see where it lives now.

You already know how to run a line, model a plant and get counts out of a PLC. Ignition, Sepasoft, FactoryTalk and Opcenter are mature, well-engineered platforms, and the habits they taught you are good ones. Most of those habits carry straight over. What changes is where each piece lives, and a few places where Fuuz asks you to think in a different shape.

P3 in Course 1 gave you a one-page map. This guide goes further, platform by platform, and points each concept to the lab where you build it.

## Five shifts that matter most

These are the ideas that experienced engineers say took the longest to settle. Everything else is a change of name.

| You're used to | In Fuuz | Where you'll feel it |
| --- | --- | --- |
| A tag database the MES reads from, by polling or on change | The Edge Gateway sends each signal change as an event, and a flow reacts to it | Labs 5 and 6 |
| Tables, foreign keys and a data access layer you write | Data models with real relations; saving a model generates its GraphQL API | Labs 1 and 2 |
| Scripts attached to tags, timers, sessions and buttons | Data flows, one type per trigger: Edge, Document, System, Integration and Screen | Labs 4 to 9 |
| UDTs or templates per machine type | One line standard for every machine, with the edge mapping the machines that don't follow it | Labs 5 and 6 |
| One MES server per site, joined up later | One platform and one data model across every site, with each site's data in context | Course 1, P0c |

## The building blocks at a glance

| Fuuz building block | What it does | Lab |
| --- | --- | --- |
| Application and environments | Your own space to build in, with Build, QA and Production environments | P1, Lab 12 |
| Module | A named group of your models, flows and screens, kept apart from an accelerator's | Lab 12 |
| Data model | A record type with fields, relations, indices, sequences and triggers | Lab 1 |
| GraphQL API | Generated from the models: queries, mutations, filters, pagination and aggregates | Lab 2 |
| Screen | A page built in the screen designer, bound to the API and to Screen flows | Labs 3 and 4 |
| Screen Widget | Embeds one screen inside another and passes it parameters | Lab 12 |
| Edge Gateway | Connects to machines over OPC UA, MQTT and EtherNet/IP, subscribes to signals and calls device functions | Labs 5 and 6 |
| Edge flow | Runs on the gateway's events: normalize, map and publish signals | Labs 5 and 6 |
| Topic | A named channel that flows publish to and subscribe to | Lab 5 |
| Document flow | Runs when a record is created, updated or deleted | Labs 5, 7 and 12 |
| System flow | Runs on a schedule | Lab 8 |
| Integration flow | Talks to other systems through a connection | Lab 9 |
| Screen flow | Runs when a user acts on a screen, and returns a result to it | Labs 3, 4 and 12 |
| JSONata and JavaScript | JSONata in screens and every flow, including Edge flows; JavaScript Script nodes for heavier logic in backend flows | Labs 4 to 7 |
| Roles | Who can open which screens and change which models | Lab 10 |
| Application Substitute | Your own copy of a screen or flow that came in a package; Fuuz opens it wherever the original is used, and the original stays as it came | P3, Lab 12 |
| Package | Carries a module from Build to QA to Production | Lab 12 |
| Industry accelerator | A ready-built application, such as MES Core, that you adopt and extend | Lab 12 |

## Coming from Ignition

Ignition engineers usually find Fuuz familiar fastest. You're used to one platform that connects, stores and shows, and to building most of the application yourself. Two things move: device connectivity sits in the Edge Gateway, close to the machines, and MES data sits in data models rather than in a SQL database you manage.

| In Ignition | In Fuuz | What's different | Lab |
| --- | --- | --- | --- |
| Gateway | The Fuuz platform hosting your application, plus a Fuuz Edge Gateway near the machines | The gateway at the plant handles devices only; the application runs in the platform | P7 |
| Designer project | Application, with your work organized in modules | Several modules live side by side, so an accelerator and your extension never mix | Lab 12 |
| OPC UA connections and device connections | Devices and drivers on the Edge Gateway | The gateway dials out to the application, so no inbound firewall rule | P7, Lab 5 |
| Tags and tag providers | Device subscriptions | Signals arrive as events; there's no tag database for the MES to read | Lab 5 |
| UDTs | The line standard, G1 to G10 | One standard for the whole line, carried over OPC UA and MQTT alike | Lab 5 |
| Expression tags, derived tags | JSONata in an Edge flow | The mapping lives in one place, in front of the MES | Lab 6 |
| Tag change scripts | Edge flows | Visual, and every run is logged with its input and output | Labs 5 and 6 |
| Gateway timer scripts | System flows on a schedule | Reruns are safe when the flow upserts by a deterministic id | Lab 8 |
| Transaction groups | Edge flow with a Mutate node, or a signal handler flow | Logic and locking are explicit, so concurrent events can't double count | Lab 5 |
| Database tables and named queries | Data models and the generated GraphQL API | You don't write the data access layer or migrate tables by hand | Labs 1 and 2 |
| Perspective views | Screens | Components bind to the API directly; no named query in between | Labs 3 and 4 |
| Embedded views and view parameters | Screen Widget with `screenParams`, read through `$metadata.urlParameters` | Same idea, same reason: reuse a piece in many places. In Lab 12 one Screen Widget puts your andon tiles in a substitute for the control panel, and the original stays as it came | Lab 12 |
| Component and session scripts, message handlers | Screen flows | The logic runs on the server, and the screen gets a result back | Lab 4 |
| Alarm pipelines | Fault signals, reason codes and Notification nodes in a Document flow | Alarms stay in SCADA; the MES records why the line stopped and who to call | Labs 7 and 12 |
| Security zones and roles | Roles on screens and models | Permissions apply to the API too, not only to the screen | Lab 10 |
| Project export, gateway backup | Packages | A package carries a whole feature from Build to QA | Lab 12 |
| Gateway Network, Enterprise Administration | One Fuuz enterprise with an application per purpose and every site's data in one model | Cross-site reporting is a query, not a sync job | P0c |

> **Keep Ignition where it shines.** Many plants run Ignition as their SCADA and HMI and connect it to an MES in Fuuz. Lab 6's lesson applies there too: map signals once, at the edge, and let the MES read only the standard.

### If you also use Kepware

| In Kepware | In Fuuz | Lab |
| --- | --- | --- |
| Channels and drivers | Edge Gateway drivers | P7 |
| Devices and tag groups | Edge Gateway devices and their subscriptions | Lab 5 |
| Advanced tags (derived, average, link) | A JSONata transform in an Edge flow | Lab 6 |
| IoT Gateway MQTT agent | MQTT device on the Edge Gateway, or an MQTT topic the gateway subscribes to | Bootcamp 301 |

## Coming from Sepasoft

Sepasoft users already think in ISA-95, and that is the biggest head start in the room. In Sepasoft you configure a well-designed MES object model inside Ignition. In Fuuz you start from MES Core, Fuuz's own MES accelerator, whose plant model will look familiar, and you extend it from your own module. By Lab 12 you'll know Core well enough to decide where your plant would adopt it, extend it or build its own.

| In Sepasoft | In Fuuz | What's different | Lab |
| --- | --- | --- | --- |
| Production model (enterprise, site, area, line, cell) | MES Core's `Area`, `Workcenter` (a line) and `Workunit` (a machine or station), with your own models related to them | Fields your plant needs go in your own model, such as the course's `EdgeMachine`, so Core stays upgradeable | Lab 1 |
| OEE Downtime module | MES Core's `State` lists and `WorkunitStateHistory`, driven by the edge through Core's flows, and `OeeShiftResult` from a System flow | You see every rule: which fault code picks which state, how shifts are clipped, how planned stops are treated | Labs 7 and 8 |
| Work orders and schedules | `WorkOrder` with a sequence and triggers, released from a screen or pulled from ERP | Status changes are mutations, and triggers stamp actual start and end | Labs 3 and 9 |
| Material lots and Track and Trace | `MaterialLot`, `MaterialConsumption` and `ProductionLot` with one-to-many relations, related to MES Core's work orders, quality reports and workunits | A whole lot genealogy is one GraphQL query that follows relations | Lab 12c |
| Settings and Changeover | Order and product context written to the machine, with a request and acknowledge handshake | Part of the line standard (G7 and G8), so every machine handles it the same way | Lab 5 |
| SPC | MES Core's `QualitySpecification`, `QualityReport` and `QualityCheck`, with charts built as screens | Specifications and checks are records you query like any other | Lab 12c |
| Business Connector, Interface for SAP ERP, Web Services | Integration flows and HTTP connections | Mapping is JSONata in the flow, next to the logic that uses it | Lab 9 |
| MES Enterprise | One platform across every site | Sites share one data model from the start | P0c |
| MES object editor and analysis selectors | The data model designer and GraphQL aggregates | Analysis is a query you can save, reuse in a screen or hand to an AI assistant | Labs 2 and 8 |

> **A useful question to bring.** For each Sepasoft module you rely on, ask: which part of it is configuration I'd want again, and which part did I spend time working around? Lab 12's fit-gap worksheet asks the same question about MES Core.

## Coming from Rockwell Automation

Rockwell engineers bring the deepest controller knowledge in the room. You'll recognize Machine 3 straight away: it's a ControlLogix with UDTs and program-scoped tags, programmed for an HMI and never for an MES. Your experience with Logix tag structures, AOIs and PackML is exactly what Lab 6 rewards.

| In the Rockwell world | In Fuuz | What's different | Lab |
| --- | --- | --- | --- |
| Studio 5000 UDTs and AOIs for machine state | The line standard's state, mode and counter topics (G3 and G4) | The standard is PackML-based, so a PackML-ready machine already fits | Lab 5 |
| Controller and program tags | EtherNet/IP device and subscriptions on the Edge Gateway | You read Logix tags directly; no separate OPC server needed | Lab 6 |
| FactoryTalk Linx (RSLinx) | Edge Gateway EtherNet/IP driver | The gateway also runs the mapping flow next to the driver | Lab 6 |
| FactoryTalk View SE, FactoryTalk Optix | Screens, for the MES side: the operator station, work orders and dashboards | Machine HMI stays where it is; the MES adds the order, count and downtime views | Labs 3 and 4 |
| FactoryTalk Metrics, Vantagepoint dashboards | System flow OEE rollup and an OEE dashboard screen | Every OEE rule is visible and changeable, following ISO 22400 | Lab 8 |
| FactoryTalk ProductionCentre, PharmaSuite | An MES you build as a Fuuz application, or MES Core as a starting point | You own and extend every model; there's no customization layer to work around | Labs 1 to 12 |
| Plex MES | A multi-site MES on one cloud platform | Closest in shape: one platform for every plant. In Fuuz you can also build and extend the data model yourself | P0c, Lab 12 |
| Logix program download and tag renames | Change control on the line's tag map (G10) | A renamed tag needs a matching change in the edge mapping, and only there | Lab 6 |

> **What changes at the controller.** Nothing has to. The point of Lab 6 is that you can deliver an MES on a line nobody will reprogram. The line standard tells you what to ask for when a machine is next modified or bought new.

## Coming from Siemens

Siemens engineers often bring the most formal MES background in the room, with ISA-95 and ISA-88 thinking built into Opcenter and its predecessors. The Opcenter Execution Foundation ideas map closely onto Fuuz: an entity becomes a data model, a command becomes a flow, and an event becomes a Document flow or a topic.

| In the Siemens world | In Fuuz | What's different | Lab |
| --- | --- | --- | --- |
| TIA Portal PLC data types | The line standard's topics, G1 to G10 | One standard per line, whatever the controller | Lab 5 |
| S7-1500 OPC UA server | OPC UA device on the Edge Gateway | Same protocol you already use; the gateway subscribes and calls device functions | Lab 5 |
| WinCC, WinCC Unified | Screens, for the MES side | SCADA and HMI stay where they are; the MES adds order, count and downtime views | Labs 3 and 4 |
| Opcenter Execution Discrete or Process | An MES you build as a Fuuz application, or MES Core as a starting point | You extend it with your own models in your own module, related to Core's, so Core stays upgradable | Labs 1 to 12 |
| Opcenter Execution Foundation entities | Data models | Saving a model generates its GraphQL API | Labs 1 and 2 |
| Commands and command handlers | Screen flows, or Document flows for logic that follows a data change | Visual flows, logged run by run | Labs 4 and 7 |
| Events and event handlers | Document flows, and topics between flows | A flow can publish to a topic and any number of flows can subscribe | Labs 5 and 7 |
| Extension apps | Your own module, packaged and promoted | The vendor's objects stay untouched, which keeps upgrades safe. Data the add-on needs lives in its own model (`AndonCall`), related to Core's `Workunit` and `AndonReason`; Core's `WorkunitDevice` already says which device drives each machine's stack light | Lab 12 |
| Opcenter Execution Foundation OEE, Opcenter Intelligence | System flow OEE rollup and dashboard screens | You see and own the calculation | Lab 8 |
| ERP integration through SAP connectors and B2MML messages | Integration flows and HTTP connections | The mapping is JSONata in the flow | Lab 9 |
| Opcenter X | A cloud MES you assemble from modules | Similar intent; in Fuuz the modules and the data model are yours to read and change | Lab 12 |

> **ISA-95 still applies.** Everything you know about the equipment hierarchy, production operations and the level 3 and level 4 boundary holds. The course's plant model and line standard are built on it.

## Habits to keep, habits to retune

| Keep doing this | Retune this |
| --- | --- |
| Model the plant from ISA-95 before you build anything | Stop designing tables first; design the model with its relations, and let the API follow |
| Insist on a clean, documented tag interface from every machine | Stop handling each OEM's quirks in MES logic; map them once, at the edge |
| Treat counters as monotonic and compute deltas | Expect events to arrive in bursts and out of order; lock per work center and make every write idempotent |
| Keep ERP the system of record for orders | Pull and post through an Integration flow that you can rerun without creating duplicates |
| Promote changes through test before production | Promote packages, and keep your extension in its own module so the accelerator can still be upgraded |
| Ask the operator only what the machine can't tell you | Let the MES fill in what it knows, and ask for a reason only when it can't |

## Your own map

Before Session 1, fill in the table below for the platform you use most. Bring it to Lab 12, where you'll decide where your plant would adopt, extend or build on MES Core.

| A feature I've built or configured | What I built it with | The Fuuz building block it becomes | Lab where I'll practice it |
| --- | --- | --- | --- |
| | | | |
| | | | |
| | | | |

Product names belong to their owners and appear here only to help you find your way.
