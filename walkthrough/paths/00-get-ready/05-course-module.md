---
title: Install the course module and plant model
minutes: 7
page: dataModels
deepLink: /system/dataModeling/dataModels
routeConfirmed: true
check: setup.course
---
Everything you build goes in your own module, `mesDevCourse`, so MES Core stays untouched. The course package
installs MES Core and loads the plant on it: area PACK, workcenter LINE1 and workunits M1 to M4, the shift schedules,
states and state lists, products, scrap and andon reasons, and the training roles. It also installs the Machine Control
Panel, the operator screen on MES Core's flows that orders run from. Everything else, the models, flows and screens, is
yours to build.

## Steps

1. Open **Installed Packages**, choose **Install From URL** and paste the course package's URL from
   `GETTING-STARTED.md` (step 2), or download `MES Developer Course@1.0.0.fuuz` and use **Install From File**.
2. Wait for the installation to reach **Completed**. It also creates the `mesDevCourse` module group and module your
   work goes in: check both under **Module Groups** and **Modules**, as in **Name it exactly**.
3. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Module group | Id, name | `mesDevCourse`, `MES Developer Course` |
| Module | Id, name | `mesDevCourse`, `MES Developer Course` (in group `mesDevCourse`) |
| Area | Code | `PACK` |
| Workcenter | Code | `LINE1` |
| Workunits | Codes | `M1`, `M2`, `M3`, `M4` |
| Schedule group | Code | `PLANT1` (schedules `DAY`, `AFTERNOON`, `NIGHT`) |

## You should see

**Passed**: "The plant model is loaded: 1 area, 1 workcenter, 4 workunits, 3 schedules."
