---
title: Connect to SAP S/4HANA
minutes: 10
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
check: l09.connection
---
> **Demonstrated in Session 5, then on your own.** Watch the device and the pull's mapping in the session, then build this step and the next two before Session 6.

The SAP S/4HANA simulator runs next to your gateway on the plant floor network, so the gateway calls it for your
application: no public address and no tunnel.

## Steps

1. Start the SAP S/4HANA simulator from the suite's launch panel if it isn't running.
2. Click **Open Devices**, then **New**: an **HTTP Client** device on `sims-gateway` with **Name it exactly**, base URL
   `http://sap-s4hana:8000`, and two headers: `Accept: application/json`, and `Authorization` set to `Basic `
   followed by the Base64 of `RFC_FUUZ:Fuuz-Sim-1`, the simulator's training logon. If the simulator's Connect to Fuuz
   page offers a package, install it instead: it creates the same device.
3. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device | Id | `simsSapS4` (HTTP Client, `http://sap-s4hana:8000`) |

## You should see

**Passed**: "Device simsSapS4 is on sims-gateway." (Your gateway's name may differ.) The pull in the next step proves it answers.
