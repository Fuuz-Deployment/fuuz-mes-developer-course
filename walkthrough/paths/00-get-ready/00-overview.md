---
lab: "0"
number: 0
labTitle: Get your application ready
session: 0
day: 0
labMinutes: 75
summary: Set your application's time zone, install the course package (MES Core and Line 1), start the plant simulators, pair your Edge Gateway, create your module, choose your sample data, and take a short tour of the places you will use in every lab.
sims: [line-sim, simsLogix, checkweigher-sim]
packages: [MES Developer Course, Plant Sim ControlLogix EtherNet-IP]
prereqs: []
checkpoint: The time zone is set, the course package is installed, the gateway is online, M1 to M3 report live values, and you know where the designers, settings and logs are.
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
| 3 | Edge Gateway, started by one double-click file and paired with your application | The machines reach Fuuz only through it |
| 4 | Plant simulators and the **Plant Sim ControlLogix** package | M3 and its device `simsLogixL83e` |
| 5 | The Line 1 simulators, started by the same file | M1, M2 and M4 on the lab MQTT broker and OPC UA |
| 6 | Your module, `mesDevCourse` | Where everything you build goes |
| 7 | Sample data on **Course Data** | Screens have history to show before your own line runs |
| 8 | A short tour: designers, API Explorer, settings and configurations, logs, packages | The places you use in every lab |

Nothing here needs a script or an API key: every Fuuz step happens in the application, and the simulators start
from their installers.

## How the walkthrough checks your work

Most steps end with **Check my work**. It reads your application (models, flows, devices, records) and tells you
what passes and what does not yet. A step that Fuuz cannot see, such as a program running on your PC, asks you to
confirm it yourself.
