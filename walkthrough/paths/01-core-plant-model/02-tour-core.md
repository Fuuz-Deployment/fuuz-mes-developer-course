---
title: Find Line 1 in MES Core
minutes: 12
page: coreWorkunitManagement
deepLink: /resourceManagement/workunits/workunitManagement
routeConfirmed: true
screenshot: shots/01-core-plant-model/02-tour-core.png
shot:
  show: Core's workunit management screen with LINE1 expanded to M1 to M4, M2 selected and its state list visible.
  highlight: The hierarchy PACK > LINE1 > M2 and the state list field.
check: self.tour
---
MES Core keeps the plant as a hierarchy: an **area** holds **workcenters** (lines), and a workcenter holds
**workunits** (machines and stations). Everything an MES records later hangs off a workunit.

## Steps

1. Click **Open Workunit Management**.
2. Expand `PACK`, then `LINE1`. Open `M2`.
3. Note three things on M2: its **schedule group** (`PLANT1`), its **state list** for production
   (`LINE1-PRODUCTION`), and that it is the line's **constraint**.
4. Open the state list and find `JAM`. Its **PLC code** is the fault number the machine sends; Lab 7 uses it to name
   a stop without asking the operator.
5. Click **Check my work** and confirm.

## You should see

**Done**, once you confirm: you found M2, its schedule group, its state list and a state's PLC code.
