---
title: Start the plant simulators
minutes: 10
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
screenshot: shots/00-get-ready/04-simulators.png
shot:
  show: Devices list with simsLogixL83e and the lab MQTT device, both healthy.
  highlight: The two devices' status.
check: setup.sims
---
The line has four machines. M3, the case packer, is a real ControlLogix program running in Fuuz's plant simulator.
M1, M2 and M4 are the course's Python simulators on the lab MQTT broker.

## Steps

1. Install the ControlLogix simulator `logix-l83e` (the installer link is in `simulators/README.md`). It joins the
   `plant-floor` Docker network with your gateway.
2. Install the **Plant Sim ControlLogix EtherNet-IP** package. It creates the device `simsLogixL83e` and its tag
   subscriptions on your gateway.
3. In the course repository's `simulators` folder, run `docker compose up -d --build`. It starts `line-sim` (M1 and
   M2), the MQTT broker `mqtt-broker` and `checkweigher-sim` (M4) on the same network.
4. Restart the gateway, so it picks up the new devices and subscriptions.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device | Id | `simsLogixL83e` (from the package) |

## You should see

**Passed**: "simsLogixL83e reports values through your gateway." **Confirm** that the `line-sim` and
`checkweigher-sim` containers are running: Fuuz cannot see your PC, so you mark this one yourself.

## If it does not work

- **simsLogixL83e has no gateway**: the package ties the device to the gateway it was built for. Open the device and
  choose your own gateway.
- **One bad tag stops the scan**: the EtherNet/IP driver stops reading a device when one tag fails. Remove any tag you
  added by hand that the PLC does not have.
