---
lab: "0"
number: 0
labTitle: Get your application ready
session: 0
day: 0
labMinutes: 45
summary: Install MES Core, the plant simulators and the course module in your application, pair your Edge Gateway, and confirm every machine reports before Lab 1.
sims: [opcua-food-plant, enip-logix, s7-siemens, sap-s4hana]
packages: [MES Core, Plant Sim ControlLogix EtherNet-IP]
prereqs: []
checkpoint: MES Core and the course module are installed, the gateway is online, and M1 to M3 report live values.
title: What you will set up
minutes: 3
check: self.read
---
Every lab builds on the same application: **MES Core** as the foundation, your own module beside it, and a line of
four simulated machines feeding it through a Fuuz Edge Gateway. This short path gets all of that in place, in the
order the pieces depend on each other.

| Order | What | Why it comes here |
|---|---|---|
| 1 | MES Core 1.0.12 (package) | Every course record hangs off Core's plant model |
| 2 | Edge Gateway, paired with your application | The machines reach Fuuz only through it |
| 3 | Plant simulators and the **Plant Sim ControlLogix** package | M3 and its device `simsLogixL83e` |
| 4 | The Fuuz simulation suite's MES developer course bundle | M1, M2 and M4 on the Food plant simulator, M3 on the ControlLogix simulator, the SAP S/4HANA ERP |
| 5 | Your module and the plant model (the Starter package) | The plant you build on from Lab 1 |

## How the walkthrough checks your work

Most steps end with **Check my work**. It reads your application (models, flows, devices, records) and tells you
what passes and what does not yet. A step that Fuuz cannot see, such as a program running on your PC, asks you to
confirm it yourself.
