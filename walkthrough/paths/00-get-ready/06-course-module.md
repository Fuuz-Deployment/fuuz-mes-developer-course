---
title: Find your module and Line 1
minutes: 7
page: dataModels
deepLink: /system/dataModeling/dataModels
routeConfirmed: true
check: setup.course
---
Everything you build goes in your own module, `mesDevCourse`, so MES Core stays untouched. The course package created
that module for you (it already holds the Machine Control Panel) and loaded Line 1's plant on Core: area PACK,
workcenter LINE1 and workunits M1 to M4, the shift schedules, states and state lists, products, and scrap and andon
reasons.

## Steps

1. Under Development, open **Module Groups** and **Modules**, and find `mesDevCourse` in both. From Lab 1 on, you
   pick this module for every model, flow and screen you create.
2. Click **Check my work**: it confirms the module and the plant are there.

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
