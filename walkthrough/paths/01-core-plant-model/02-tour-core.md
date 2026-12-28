---
title: Find Line 1 in MES Core
minutes: 12
page: coreWorkunitManagement
deepLink: /resourceManagement/workunits/workunitManagement
routeConfirmed: true
screenshot: shots/01-core-plant-model/02-tour-core.png
shot:
  show: Core's Workunit Management with M2's details open (Work Center, Schedule Group and its state lists).
  highlight: Schedule Group PLANT1 and the Production state list.
check: self.tour
---
MES Core keeps the plant as a hierarchy: an **area** holds **workcenters** (lines), and a workcenter holds
**workunits** (machines and stations). Everything an MES records later hangs off a workunit.

## Steps

1. Click **Open Workunit Management** and press search (the magnifier). Every machine is listed with its
   production line.
2. Expand `M2` and press **Edit Details**.
3. Note three things on M2: its **Work Center** (`LINE1`, Line 1), its **Schedule Group** (`PLANT1`), and its
   **Production** state list (Line 1 production, id `LINE1-PRODUCTION`). Close with **Discard** if it asks about
   unsaved changes; you changed nothing.
4. Two things this screen does not show, which the next step reads from the API: that M2 is the line's
   **constraint**, and each state's **PLC code**, the fault number a machine sends (`JAM` is `101`). Lab 7 uses the
   code to name a stop without asking the operator.
5. Click **Check my work** and confirm.

## You should see

**Done**, once you confirm: you found M2, its line, its schedule group and its production state list.

## If it does not work

- **The details panel is blank white**: on the dark theme its labels draw white on white. Switch to light with **Theme Mode** in the menu
  under your initials (top right), and open it again.
