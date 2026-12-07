---
title: Install the course module and plant model
minutes: 7
page: dataModels
deepLink: /system/development/dataModels
routeConfirmed: false
check: setup.course
---
The course installer adds your module `mesDevCourse` and loads the plant on Core: area PACK, workcenter LINE1 and
workunits M1 to M4, the shift schedules, states and state lists, products, scrap and andon reasons, and the link from
each workunit to its Edge device.

## Steps

1. In a terminal, from the course repo, run `python tools/install.py --seed` with your application's API URL and an
   API key (the command prints what it needs).
2. Read its summary: every line should say created or already there.
3. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Module | Id | `mesDevCourse` |
| Area | Code | `PACK` |
| Workcenter | Code | `LINE1` |
| Workunits | Codes | `M1`, `M2`, `M3`, `M4` |
| Schedule group | Code | `PLANT1` (schedules `DAY`, `AFTERNOON`, `NIGHT`) |

## You should see

**Passed**: "The plant model is loaded: 1 area, 1 workcenter, 4 workunits, 3 schedules."
