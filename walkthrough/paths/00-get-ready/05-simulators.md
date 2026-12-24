---
title: Install the simulator packages
minutes: 20
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
screenshot: shots/00-get-ready/05-simulators.png
shot:
  show: sims-gateway's Device Gateway Devices tab with the simulator devices. SAP S/4HANA's joins them in Lab 9.
  highlight: The devices' Status Ok column.
check: setup.sims
---
Each simulator's package creates its device and tag subscriptions on `sims-gateway`, so you add no device by hand
here.

## Steps

1. Open Kojo (`http://localhost:4880`). The Food plant, ControlLogix and Siemens S7 simulators should say **Running**.
   After Kojo was closed or the computer restarted, start them again: they don't start by themselves.
2. Open each of the three, go to its **Fuuz package** tab and copy the install URL.
3. In Fuuz, open **Installed Packages** (`/system/configuration/installedPackages`), go to the **Manual Installation** tab, paste the URL under **Install From
   URL**, click **Standalone** (the install button stays disabled until you do; if the box then shows a check, click it again to clear it) and install: **Plant Sim OPC UA Food Plant**, **Plant Sim ControlLogix
   EtherNet-IP** and **Plant Sim Siemens S7 (OPC UA)**. SAP S/4HANA's package comes in Lab 9.
4. Restart the gateway so it loads the new devices: `docker compose -p fuuz-sims-gateway restart gateway`.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device | Id | `simsFoodPlantOpcua` (from the Food plant package) |
| Device | Id | `simsLogixL83e` (from the ControlLogix package) |
| Device | Id | `simsS7Opcua` (from the Siemens S7 package) |

## You should see

**Passed**: "simsFoodPlantOpcua and simsLogixL83e report values through your gateway."

## If it does not work

- **The devices are there but get no values**: restart the gateway. On Windows, check that you use Docker
  Desktop: if Docker runs inside WSL, Windows Firewall blocks its gateway. `GETTING-STARTED.md` (If a simulator doesn't
  reach Fuuz) says how to change it.
- **The gateway's page says `Driver unavailable` for a device**: on that page (`http://localhost:5990`), open **Device
  Drivers** and install `opcuaClient`, `ethernetIpPlc` and `HTTPClient`. The devices then connect without a restart.
- **A device has no gateway**: open the device and choose `sims-gateway`.
- **The simulator devices show no gateway**: the gateway is paired under another id, or a simulator package is an
  older version. Pair through `http://localhost:5990` so the id is `sims-gateway`, and install each package from its
  simulator's **Fuuz package** tab in Kojo: Food Plant 1.3.6, ControlLogix 1.3.4 and Siemens S7 1.1.5 or later.
- **One bad tag stops the scan**: the EtherNet/IP driver stops reading a device when one tag fails. Remove any tag you
  added by hand that the PLC does not have.
