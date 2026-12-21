---
lab: "0"
number: 0
labTitle: Get your application ready
session: 0
day: 0
labMinutes: 105
summary: Set your application's time zone, install the course package (MES Core and Line 1), install Fuuz Kojo and its simulators, start and pair the Edge Gateway, create your module, choose your sample data, and take a short tour of the places you will use in every lab.
sims: [opcua-food-plant, enip-logix, s7-siemens, sap-s4hana]
packages: [MES Developer Course, Plant Sim OPC UA Food Plant, Plant Sim ControlLogix EtherNet-IP, Plant Sim Siemens S7 (OPC UA)]
prereqs: []
checkpoint: The time zone is set, the course package is installed, the gateway is online, M1 to M4 report live values, and you know where the designers, settings and logs are.
title: What you will set up
minutes: 3
check: self.read
---
Every lab builds on the same application: **MES Core** as the foundation, your own module beside it, and a line of
four simulated machines feeding it through a Fuuz Edge Gateway. This short path gets all of that in place, in the
order the pieces depend on each other.

| Order | What | Why it comes here |
|---|---|---|
| 1 | Your application's time zone | Shifts, OEE and every timestamp depend on it, and it is the setting most often missed |
| 2 | The **MES Developer Course** package: MES Core 1.0.12, Line 1's plant, roles, the control panel | Every course record hangs off Core's plant model |
| 3 | Fuuz Kojo with four simulators, and the Edge Gateway, paired with your application | Kojo runs the machines, and they reach Fuuz only through the gateway |
| 4 | The simulator packages: Food plant, ControlLogix and Siemens S7 | M1, M2 and M4 on the Food plant simulator (`simsFoodPlantOpcua`), M3 on the ControlLogix simulator (`simsLogixL83e`) |
| 5 | Your module, `mesDevCourse` | Where everything you build goes |
| 6 | Sample data on **Course Data** | Screens have history to show before your own line runs |
| 7 | A short tour: designers, API Explorer, settings and configurations, logs, packages | The places you use in every lab |

Nothing here needs coding or an API key. Every Fuuz step happens in the application, the simulators run in Kojo on your
computer, and you copy and paste a few commands to start the gateway and give the simulated PLC its address.

## How the walkthrough checks your work

Most steps end with **Check my work**. It reads your application (models, flows, devices, records) and tells you
what passes and what does not yet. A step that Fuuz cannot see, such as a program running on your PC, asks you to
confirm it yourself.
