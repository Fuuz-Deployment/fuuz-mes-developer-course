# Lab 9: ERP integration

**Session 5 · 60 min: demonstrated live, built on your own · Integration, Data Mapping**

## The situation

Orders start in ERP and completions have to get back to it. If this link breaks, planners and finance stop trusting the MES.

**What you'll build:** Orders come from the ERP; completions go back.

> **From your world.** It's the same job as a gateway timer script calling an ERP web service, built as a flow with a mapping, logs and checks you can see.

## Start by hand

Write the field mapping from ERP order to MES Core's `WorkOrder` yourself.

## Build it

1. Start the SAP S/4HANA simulator in Kojo and install its Fuuz package, **Plant Sim SAP S-4HANA**, from the simulator's **Fuuz package** tab, then restart the gateway (`docker compose -p fuuz-sims-gateway restart gateway`). Plant 1000 has released production orders. Your gateway reaches the simulator on your computer, with no tunnel and no public address.
2. Open the `simsSapS4` device the package created on `sims-gateway`: an HTTP Client with base URL `http://host.docker.internal:8123` and two headers, `Accept: application/json` and `Authorization: Basic` followed by the Base64 of the simulator's training logon. At your plant you'd create this device yourself, with your SAP system's address and a service account. Prove it answers before you build on it: run the package's `simsSapS4OrderList` flow with `{ "plant": "1000" }`, and note three orders and their statuses to check your pull against. Your own flows call the device with `$executeDeviceFunction` and its `HTTPRequest` function.
3. Build `Integration 01 - ERP Work Order Pull` on a 5 minute schedule. A flow doesn't bring a schedule: add one in **Data Flow Schedules**, with a frequency of type Cron, `*/5 * * * *`. (The reference build's package installs one turned off: set both the schedule and its frequency to **Active**.) It reads `A_ProductionOrder_2` for plant 1000 with each order's status, keeps the released ones (status REL, not TECO or DLV), and maps each SAP material to a course product. New orders arrive Planned, with the SAP order number in `externalId`.
4. Build `Integration 02 - ERP Completion Post` with two triggers, `WorkOrder` updates and `ProductionSetupOutput` deletes: when an ERP order is Complete in Core and no machine has it loaded, total its production history and post a final confirmation of the order's last operation to `ProdnOrdConf2` in `API_PROD_ORDER_CONFIRMATION_2_SRV`. SAP wants a CSRF token on every change, so fetch one first with `x-csrf-token: Fetch`. Core sets an order Complete by itself when its quantity is reached, often while the machine still runs it, so a post on that update alone leaves out every unit made after it. Ending the run deletes the machine's `ProductionSetupOutput`, and that is when the count is final. Lock the order while you post, so SAP never gets two confirmations. An order finished short stays In Process, because **Order Finished** on the control panel completes only its dispatch: set the order to Complete in Core to post it.

## Check your work

**Checkpoint.** CP9: the released SAP orders appear as Planned; completing one in Core posts its good and scrap back to SAP as a confirmation you can see on the simulator's page.

Before you move on, confirm:

- Running the pull twice doesn't create duplicates.
- A failed post doesn't mark the order synced, and SAP's error message lands in the log.

## Reflect

- What should happen to an order that changes in ERP after it's released to the floor?
- How would you find out that the completion post had been failing for a day?

## Stuck?

Compare your work with the reference build:

- `solution/flows/integration/*.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseIntErpPostCompletion.json` for `Integration 02 - ERP Completion Post`
- `solution/import/flows/mesDevCourseIntErpPullOrders.json` for `Integration 01 - ERP Work Order Pull`

The AI prompt for this lab is in [`prompts/lab-09.md`](../../prompts/lab-09.md).
