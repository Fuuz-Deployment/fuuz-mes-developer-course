---
title: Read the starter roles, add the engineer
minutes: 20
page: roles
deepLink: /system/configuration/roles
routeConfirmed: true
check: l10.roles
---
The Starter package already gave your application three roles: **MES Course Developer**, **MES Course Operator** and
**MES Course Supervisor**. You read what they allow, then add the one it leaves out.

## Steps

1. Click **Open Roles**. Open each course role, follow it to its policy group and policies, and write down what each
   one allows and denies. `starter/access.json` in the course repo is the source.
2. Check the operator and supervisor policies against what you built: every flow and screen id they name should be
   one of yours. Add any id you named your own way.
3. Create the engineer role in **Name it exactly**: everything the supervisor can do, plus create and update on the
   plant model and state lists (`Area`, `Workcenter`, `Workunit`, `State`, `StateList`, `StateListState`,
   `ScrapReason`, `AndonReason`), and no access to the designers.
4. Click **Check my work**.

## Name it exactly

| Role | Id | Name |
|---|---|---|
| Operator (from the Starter package) | `mesCourseOperator` | MES Course Operator |
| Supervisor (from the Starter package) | `mesCourseSupervisor` | MES Course Supervisor |
| Engineer (yours) | `mesCourseEngineer` | MES Course Engineer |

## You should see

**Passed**: "All three roles are there."
