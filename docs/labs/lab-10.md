# Lab 10: Roles and access control

**Session 5 · 45 min, live · Access Control, Roles**

## The situation

Operators, supervisors and engineers need different things, and the MES should make the right thing easy and the wrong thing impossible.

**What you'll build:** Operators, supervisors and engineers each see and do only their part.

> **From your world.** It's similar to user roles and security levels in your SCADA platform, applied to screens, data models and the changes each role can make.

## Start by hand

All of it: this lab is configuration, not code.

## Build it

1. Create Operator, Supervisor and Engineer roles.
2. Operator: MES Core's control panel, including its andon call button. Supervisor: work orders, the line board, OEE and the andon board. Engineer: everything plus setup models.
3. Sign in as each role and check menus and mutations.

## Check your work

**Checkpoint.** CP10: an operator can't open the work order list or edit state lists.

Before you move on, confirm:

- Every screen and model has an owning role.

## Reflect

- Which permission would your quality team want that nobody here has?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- This lab is configuration only, so there's no reference file.

The AI prompt for this lab is in [`prompts/lab-10.md`](../../prompts/lab-10.md).
