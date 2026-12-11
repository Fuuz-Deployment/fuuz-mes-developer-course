---
title: Install the simulator packages
minutes: 20
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
screenshot: shots/00-get-ready/05-simulators.png
shot:
  show: Devices list with simsFoodPlantOpcua, simsLogixL83e and simsS7Opcua, all healthy.
  highlight: The devices' status.
check: setup.sims
---
Each simulator's package creates its device and tag subscriptions on `sims-gateway`, so you add no device by hand
here.

## Steps

1. If the launch panel (`http://localhost:7990`) isn't open, open it. Every simulator should show as running.
2. From each simulator's **Connect to Fuuz** page, install its package: **Plant Sim OPC UA Food Plant**,
   **Plant Sim ControlLogix EtherNet-IP** and **Plant Sim Siemens S7 (OPC UA)**.
3. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device | Id | `simsFoodPlantOpcua` (from the Food plant package) |
| Device | Id | `simsLogixL83e` (from the ControlLogix package) |
| Device | Id | `simsS7Opcua` (from the Siemens S7 package) |

## You should see

**Passed**: "simsFoodPlantOpcua and simsLogixL83e report values through your gateway."

## If it does not work

- **The Food plant has no `Mes` folder**: it was installed before the course. Press **Update** for it on the launch
  panel, then **Reset to preset** on its Tags page.
- **A device has no gateway**: open the device and choose `sims-gateway`.
- **One bad tag stops the scan**: the EtherNet/IP driver stops reading a device when one tag fails. Remove any tag you
  added by hand that the PLC does not have.
