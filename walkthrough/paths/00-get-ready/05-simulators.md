---
title: Start the plant simulators
minutes: 10
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
screenshot: shots/00-get-ready/05-simulators.png
shot:
  show: Devices list with simsLogixL83e and the lab MQTT device, both healthy.
  highlight: The two devices' status.
check: setup.sims
---
The line has four machines. M3, the case packer, is a real ControlLogix program running in Fuuz's plant simulator.
M1, M2 and M4 are the course's own simulators on the lab MQTT broker. All of them run in Docker on your computer.

## Steps

1. The start file from the last step already runs every simulator: its window ends with **Running now** and the list
   (`line-sim` for M1 and M2, `checkweigher-sim` for M4, the MQTT broker, and the ControlLogix simulator for M3).
2. On the **Connect to Fuuz** page, install the **Plant Sim ControlLogix EtherNet-IP** package. It creates the device
   `simsLogixL83e` and its tag subscriptions on your gateway.
3. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device | Id | `simsLogixL83e` (from the package) |

## You should see

**Passed**: "simsLogixL83e reports values through your gateway." **Confirm** that the start file's window
listed `line-sim` and `checkweigher-sim` as running: Fuuz cannot see your PC, so you mark this one yourself.

## If it does not work

- **simsLogixL83e has no gateway**: the package ties the device to the gateway it was built for. Open the device and
  choose your own gateway.
- **One bad tag stops the scan**: the EtherNet/IP driver stops reading a device when one tag fails. Remove any tag you
  added by hand that the PLC does not have.
