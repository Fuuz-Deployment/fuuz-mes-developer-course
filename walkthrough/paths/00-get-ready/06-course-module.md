---
title: Install the course starter package
minutes: 7
page: dataModels
deepLink: /system/dataModeling/dataModels
routeConfirmed: true
check: setup.course
---
Everything you build goes in your own module, `mesDevCourse`, so MES Core stays untouched. The course starter package
then loads Line 1's plant on Core: area PACK, workcenter LINE1 and workunits M1 to M4, the shift schedules, states and
state lists, products, scrap and andon reasons, the training roles, and the **Course Data** screen with a week of sample
history. Everything else, the models, flows and screens, is yours to build.

## Steps

1. Create the module group, then the module in it, as in **Name it exactly** (Development, Module Groups and
   Modules).
2. Open **Installed Packages** (`/system/configuration/installedPackages`), choose **Install From URL**, and paste
   the **MES Developer Course Starter** link from the course repo's `GETTING-STARTED.md` (step 4). Wait for
   **Completed**.
3. Install the Machine Control Panel: in a terminal, from the course repo, set `FUUZ_API_URL` to your application's
   API URL and `FUUZ_API_TOKEN` to a developer's API key, then run `python tools/install.py --control-panel`.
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
