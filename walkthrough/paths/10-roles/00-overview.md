---
lab: "10"
number: 10
labTitle: Roles and access
session: 5
day: 5
labMinutes: 45
summary: Read the operator and supervisor roles the Starter package installed, add an engineer role, and prove the API refuses what each role should not do.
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
