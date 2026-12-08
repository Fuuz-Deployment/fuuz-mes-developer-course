# Lab 9: ERP integration

**Session 5 · 60 min: demonstrated live, built on your own · Integration, Data Mapping**

## The situation

Orders start in ERP and completions have to get back to it. If this link breaks, planners and finance stop trusting the MES.

**What you'll build:** Orders come from the ERP; completions go back.

> **From your world.** It's the same job as a gateway timer script calling an ERP web service, built as a flow with a mapping, logs and checks you can see.

## Start by hand

Write the field mapping from ERP order to MES Core's `WorkOrder` yourself.

## Build it

1. Run `mock-erp/server.py` and create an HTTP connection named `MockERP`.
2. Build `Integration 01 - ERP Work Order Pull` on a 5 minute schedule. New orders arrive Planned, with the ERP order number in `externalId`.
3. Build `Integration 02 - ERP Completion Post` on `WorkOrder` updates: when an ERP order is completed in Core, total its production history and post it.

## Check your work

**Checkpoint.** CP9: three ERP orders appear as Planned; completing one in Core posts its good and scrap back to the mock ERP.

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
