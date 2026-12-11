---
title: Install the plant simulators
minutes: 20
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
screenshot: shots/00-get-ready/04-simulators.png
shot:
  show: Devices list with simsFoodPlantOpcua, simsLogixL83e and simsS7Opcua, all healthy.
  highlight: The devices' status.
check: setup.sims
---
The line runs on the Fuuz plant simulation suite. M1, M2 and M4 are the filler, capper and checkweigher of the Food
plant simulator's filling line. M3, the case packer, is a real ControlLogix program. The ERP is the SAP S/4HANA
simulator.

## Steps

1. Open the suite's latest release at
   [github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest).
   On Windows, download `Install-MesDeveloperBundle.cmd` and double-click it. On a Mac, download
   `Install-MesDeveloperBundle-macOS.zip`, double-click it, then double-click the `.command` inside. On Linux, unzip
   `Install-MesDeveloperBundle-Linux.zip` and double-click the `.sh` inside.
2. Let it finish. It installs the Food plant, ControlLogix, Siemens S7 and SAP S/4HANA simulators and the shared
   gateway `sims-gateway`, and opens the launch panel at `http://localhost:7990`.
3. From each simulator's **Connect to Fuuz** page, pair the gateway (the first time only) and install its package:
   **Plant Sim OPC UA Food Plant**, **Plant Sim ControlLogix EtherNet-IP** and **Plant Sim Siemens S7 (OPC UA)**.
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device | Id | `simsFoodPlantOpcua` (from the Food plant package) |
| Device | Id | `simsLogixL83e` (from the ControlLogix package) |
| Device | Id | `simsS7Opcua` (from the Siemens S7 package) |

## You should see

**Passed**: "simsFoodPlantOpcua and simsLogixL83e report values through your gateway."

## If it does not work

- **macOS can't verify the file**: click **Done**, open System Settings, **Privacy & Security**, and click **Open
  Anyway** (on macOS 14 and earlier, right-click the file and choose **Open**). It asks only the first time.
- **Linux opens the file as text**: right-click it and choose **Run as a Program**.

- **The Food plant has no `Mes` folder**: it was installed before the course. Press **Update** for it on the launch
  panel, then **Reset to preset** on its Tags page.
- **A device has no gateway**: open the device and choose `sims-gateway`.
- **One bad tag stops the scan**: the EtherNet/IP driver stops reading a device when one tag fails. Remove any tag you
  added by hand that the PLC does not have.
