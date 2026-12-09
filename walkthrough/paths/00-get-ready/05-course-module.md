---
title: Install the course module and plant model
minutes: 7
page: dataModels
deepLink: /system/dataModeling/dataModels
routeConfirmed: true
check: setup.course
---
Everything you build goes in your own module, `mesDevCourse`, so MES Core stays untouched. The course's Starter
package then loads the plant on Core: area PACK, workcenter LINE1 and workunits M1 to M4, the shift schedules, states and state
lists, products, scrap and andon reasons, and the training roles. It loads data only: the models, flows and screens
are yours to build.

## Steps

1. Create the module group, then the module in it, as in **Name it exactly** (Development, Module Groups and
   Modules).
2. Open **Installed Packages**, choose **Install From URL** and paste the Starter package's URL from
   `GETTING-STARTED.md` (step 4), or download `MES Developer Course Starter@1.0.0.fuuz` and use **Install From File**.
3. Wait for the installation to reach **Completed**. (From a terminal, `python tools/install.py --plant-only` loads
   the same plant records, without the roles.)
4. Click **Check my work**.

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
