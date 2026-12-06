# Lab 9: ERP integration

**Day 3 · 60 min · Integration, Data Mapping**

## The situation

Orders start in ERP and completions have to get back to it. If this link breaks, planners and finance stop trusting the MES.

**What you'll build:** Orders come from the ERP; completions go back.

> **From your world.** It's the same job as a gateway timer script calling an ERP web service, built as a flow with a mapping, logs and checks you can see.

## Start by hand

Write the field mapping from ERP order to `WorkOrder` yourself.

## Build it

1. Run `mock-erp/server.py` and create an HTTP connection named `MockERP`.
2. Build `Integration 01 - ERP Work Order Pull` on a 5 minute schedule.
3. Build `Integration 02 - ERP Completion Post` on `WorkOrder` updates.

## Check your work

**Checkpoint.** CP9: three ERP orders appear as RELEASED; completing one posts back to the mock ERP.

Before you move on, confirm:

- Running the pull twice doesn't create duplicates.
- A failed post doesn't mark the order synced.

## Reflect

- What should happen to an order that changes in ERP after it's released to the floor?
- How would you find out that the completion post had been failing for a day?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/flows/integration/*.json`
- `mock-erp/`

The AI prompt for this lab is in [`prompts/lab-09.md`](../../prompts/lab-09.md).
