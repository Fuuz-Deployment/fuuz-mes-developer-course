# Lab 10: Roles and access control

**Session 5 · 45 min, live · Access Control, Roles**

## The situation

Operators, supervisors and engineers need different things, and the MES should make the right thing easy and the wrong thing impossible.

**What you'll build:** Operators, supervisors and engineers each see and do only their part.

> **From your world.** It's similar to user roles and security levels in your SCADA platform, applied to screens, data models and the changes each role can make.

## Start by hand

The Starter package already gave your application three roles: **MES Course Developer**, **MES Course Operator** and **MES Course Supervisor**. Open each in **Roles**, follow it to its policy group and policies in **Access Control Policies**, and write down what each one allows and denies. `GETTING-STARTED.md` (Training users and roles) explains the policy grammar, and `starter/access.json` is the source.

## Build it

1. Check the operator and supervisor policies against what you built: every flow and screen id they name should be one of yours. Add any id that differs from the reference, such as a screen you named your own way.
2. Create an **MES Course Engineer** role (id `mesCourseEngineer`) for the people who maintain the line's setup: everything the supervisor can do, plus create and update on the plant model and state lists (`Area`, `Workcenter`, `Workunit`, `State`, `StateList`, `StateListState`, `ScrapReason`, `AndonReason`), with no access to the designers.
3. Add a second user (or use a second browser profile), give it the operator role as its default, and sign in as it. Then do the same for the supervisor and engineer roles, and check the menus, the screens that open, and the mutations that are refused.

## Check your work

**Checkpoint.** CP10: signed in as an operator, the menu has no work order list, and releasing an order or editing a state list is refused; a supervisor can release an order; an engineer can add a state to a state list but can't open the flow designer.

Before you move on, confirm:

- Every screen and model you built has a role that can use it.
- Deny statements are used only where an allow would be too broad, since a deny always wins.

## Reflect

- Which permission would your quality team want that nobody here has?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `starter/access.json` holds the reference roles, policy groups and policies the Starter package installed.

The AI prompt for this lab is in [`prompts/lab-10.md`](../../prompts/lab-10.md).
