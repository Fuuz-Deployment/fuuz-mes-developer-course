# Lab 9: ERP integration

**Session 5 · 60 min: demonstrated live, built on your own · Integration, Data Mapping**

## The situation

Orders start in ERP and completions have to get back to it. If this link breaks, planners and finance stop trusting the MES.

**What you'll build:** Orders come from the ERP; completions go back.

> **From your world.** It's the same job as a gateway timer script calling an ERP web service, built as a flow with a mapping, logs and checks you can see.

## Start by hand

Write the field mapping from ERP order to MES Core's `WorkOrder` yourself.

## Build it

1. Get a mock ERP your application can reach. Your application runs in the cloud, so it can't call `localhost` on your laptop. In a workshop, use the URL your instructor gives you for your own mock ERP. On your own, the simulator starter from setup already runs one with a public address: it prints "Your mock ERP for Lab 9: https://...trycloudflare.com" when it finishes, and Docker Desktop shows the same line in the `erp-tunnel` container's logs. The address changes whenever the tunnel restarts. Each learner needs their own mock ERP: completions change its orders.
2. Create an HTTP connection named `MockERP` with that address as its base URL. `GET /workorders?status=RELEASED` returns the ERP's open orders.
3. Build `Integration 01 - ERP Work Order Pull` on a 5 minute schedule. New orders arrive Planned, with the ERP order number in `externalId`.
4. Build `Integration 02 - ERP Completion Post` on `WorkOrder` updates: when an ERP order is completed in Core, total its production history and post it to `/workorders/<order number>/completion`.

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
