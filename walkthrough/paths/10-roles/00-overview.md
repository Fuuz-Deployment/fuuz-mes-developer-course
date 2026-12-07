---
lab: "10"
number: 10
labTitle: Roles and access
session: 5
day: 5
labMinutes: 45
summary: Give operators, supervisors and engineers exactly what their job needs, on top of MES Core's roles, and prove the API refuses the rest.
sims: []
packages: [MES Core]
prereqs: [l04.all]
checkpoint: An operator test user can run the control panel but cannot open work order management or change a state list, and a refused mutation proves it.
title: What you will build
minutes: 2
check: self.read
---
An operator sees the control panel and nothing else. A supervisor runs orders, downtime, OEE and the andon board. An
engineer changes the setup. Permissions sit on the API, not just the menu, so another tool cannot do what the screen
hides.
