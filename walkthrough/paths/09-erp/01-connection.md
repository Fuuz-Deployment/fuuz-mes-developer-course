---
title: Connect to SAP S/4HANA
minutes: 10
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
check: l09.connection
---
> **Demonstrated in Session 5, then on your own.** Watch the device and the pull's mapping in the session, then build this step and the next two before Session 6.

The SAP S/4HANA simulator runs in Kojo on your computer, next to your gateway, so the gateway calls it for your
application: no public address and no tunnel. Its Fuuz package brings the connection ready made, so your job here is to
know what it contains and prove it answers before you build on it.

## Steps

1. In Kojo (`http://localhost:4880`), start the SAP S/4HANA simulator if it isn't running. Copy the install URL from its
   **Fuuz package** tab.
2. In Fuuz, open **Installed Packages**, go to the **Manual Installation** tab, paste the URL under **Install From URL**, click **Standalone** (the install button stays disabled until you do; if the box then shows a check, click it again to clear it) and install **Plant Sim SAP S-4HANA**. Then restart the gateway: `docker compose -p fuuz-sims-gateway restart gateway`.
3. Click **Open Devices** and open `simsSapS4`. Find its driver, base URL and headers, and the gateway it runs on. Write
   down why the base URL says `host.docker.internal` and not `localhost`.
4. Open the package's flow `simsSapS4OrderList` in **Data Flows** and run it with `{ "plant": "1000" }`. It answers with
   the plant's production orders. Note three order numbers and their statuses: your pull must agree with them.
5. On the simulator's page (`http://localhost:7123`), find your call in the **Request Log**.
6. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Package | Name | `Plant Sim SAP S-4HANA` |
| Device | Id | `simsSapS4` (HTTP Client, `http://host.docker.internal:8123`, from the package) |

## You should see

**Passed**: "Device simsSapS4 is on sims-gateway." (Your gateway's name may differ.) The pull in the next step uses the same device.

## If it does not work

- **The flow answers `ok: false` with a connection error**: check that the simulator says **Running** in Kojo, and that
  you restarted the gateway after the install.
- **HTTP 401**: someone changed the device's `Authorization` header. It is `Basic` and the Base64 of
  `RFC_FUUZ:Fuuz-Sim-1`, the simulator's training logon.

> **At your plant.** You'd create this device yourself: an **HTTP Client** on your gateway with your SAP system's address
> and a service account. The flows you build next wouldn't change.
