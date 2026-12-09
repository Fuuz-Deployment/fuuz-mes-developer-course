---
title: Install the course module and plant model
minutes: 7
page: dataModels
deepLink: /system/dataModeling/dataModels
routeConfirmed: true
check: setup.course
---
Everything you build goes in your own module, `mesDevCourse`, so MES Core stays untouched. The course installer then
loads the plant on Core: area PACK, workcenter LINE1 and workunits M1 to M4, the shift schedules, states and state
lists, products, and scrap and andon reasons. It also installs the Machine Control Panel, a restyled copy of MES
Core's workunit control panel that operators run orders from. Everything else, the models, flows and screens, is yours
to build.

## Steps

1. Create the module group, then the module in it, as in **Name it exactly** (Development, Module Groups and
   Modules).
2. In a terminal, from the course repo, set `FUUZ_API_URL` to your application's API URL and `FUUZ_API_TOKEN` to an
   API key of a developer, then run `python tools/install.py --plant-only`.
3. Read its summary: every line should say created or already there.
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
