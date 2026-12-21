# Course 1: MES Developer Foundations

**Free · Self-paced · About 9 to 11 hours · Complete before the workshop**

You already know how a plant runs, and you've probably built screens, scripts or MES functions on platforms such as Ignition, Sepasoft, FactoryTalk or Opcenter. This course builds on that. It gives you the ideas and the Fuuz skills you need so that the first workshop session starts with building, not setup.

## By the end you'll be able to

- Explain where an MES fits in the industrial stack and why it belongs on its own platform.
- Explain how Fuuz connects MES data across domains and across sites.
- Find your way around a Fuuz application and map what you know from other platforms onto it.
- Build a data model, query it with GraphQL, write JSONata and run a simple data flow.
- Connect live machine data through the Fuuz Edge Gateway.

## How to work through it

Take the modules in order. Each one starts with a problem from the plant floor, connects it to what you already know, and ends with a short check. Keep your Fuuz application open alongside the hands-on modules (P4 to P8); you learn these skills by doing them. If you already know a topic well, skim the module and go straight to its check.

## Modules

### Why MES, and why Fuuz

| Module | Title | Time | You'll be able to | Evidence |
| --- | --- | --- | --- | --- |
| P0 | [Welcome and readiness check](p0-welcome-and-readiness.md) | 30 min | Plan your path through the certification and confirm your JavaScript, JSONata, OPC UA and MQTT basics, with refreshers if you need them | Readiness quiz, 80% to pass |
| P0b | [MES and the industrial stack](p0b-mes-and-the-industrial-stack.md) | 45 min | Place SCADA, historian, MES and ERP in ISA-95, tell them apart by time, and explain why MES and SCADA work best on separate platforms | Check your understanding |
| P0c | [Connected data, from one line to the enterprise](p0c-context-needs-connected-data.md) | 45 min | Explain how Fuuz makes MongoDB relational behind one GraphQL API, and how one Fuuz enterprise runs an MES across many sites | Check your understanding |

### Get set up

| Module | Title | Time | You'll be able to | Evidence |
| --- | --- | --- | --- | --- |
| P1 | [Get your Fuuz environment](p1-get-your-fuuz-environment.md) | 60 to 90 min | Sign in to your cloud training environment (30 days of access with the bootcamp), or install the Fuuz In-House trial locally (Docker, x86, 32 GB RAM; see fuuz.com/trial) | Screenshot of your signed-in application |
| P2 | [Platform tour](p2-platform-tour.md) | 60 min | Find your way around the enterprise and its applications, modules, menus, users and roles, and the Build, QA and Production environments | Short quiz |
| P3 | [Fuuz for MES developers](p3-fuuz-for-mes-developers.md) | 45 min | Map what you know from Ignition, Sepasoft, Kepware, FactoryTalk and Opcenter (tags, UDTs, views, gateway scripts, MES objects) onto Fuuz | Short quiz |

### Build the core skills

| Module | Title | Time | You'll be able to | Evidence |
| --- | --- | --- | --- | --- |
| P4 | [Data models and GraphQL basics](p4-data-models-and-graphql.md) | 90 min | Create a model with fields and a relation, then query and change it in the GraphQL explorer | Mini-lab, reviewed in Session 1 |
| P5 | [JSONata and scripts in Fuuz](p5-jsonata-and-scripts.md) | 60 min | Write expressions where Fuuz runs them, using `$`, `$$` and `$state`, and use JavaScript Script nodes in backend flows when JSONata isn't enough | Mini-lab |
| P6 | [Your first data flow](p6-your-first-data-flow.md) | 60 min | Build a scheduled flow that queries, transforms and saves data, and read its logs when it doesn't | Mini-lab |
| P7 | [Lab environment setup](p7-lab-environment-setup.md) | 60 to 90 min | Install Fuuz Kojo with the four simulators the course uses (the Food plant for M1, M2 and M4, ControlLogix for M3, SAP S/4HANA and Siemens S7), start and pair the Edge Gateway, see live OPC UA and EtherNet/IP values, and read the line integration standard you'll build to | Screenshot of live tag values in Fuuz |

### Ready for the workshop

| Module | Title | Time | You'll be able to | Evidence |
| --- | --- | --- | --- | --- |
| P8 | [Pre-workshop checkpoint](p8-pre-workshop-checkpoint.md) | 30 min | Load the starter data, confirm your environment is ready, and pass the knowledge exam | Checklist submitted and exam passed |
