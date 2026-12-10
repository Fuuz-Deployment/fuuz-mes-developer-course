---
title: Pair your Edge Gateway
minutes: 10
page: deviceGateways
deepLink: /system/internetOfThings/deviceGateways
routeConfirmed: true
screenshot: shots/00-get-ready/04-gateway.png
shot:
  show: Device Gateways list with one gateway online.
  highlight: The gateway's status.
check: setup.gateway
---
The Fuuz Edge Gateway runs near the machines, on the plant-floor network. It dials out to your application, so no
inbound firewall rule is needed, and it carries every machine signal in this course.

## Steps

1. Start the gateway container from the plant simulators' installer (remote cohorts) or use the gateway already
   running on your HQ lab workstation.
2. Click **Open Device Gateways**, then the **+** button (Create), and pair the gateway with the code it shows on its console page.
3. Wait until its status shows online.
4. Click **Check my work**.

## You should see

**Passed**: "Gateway sandbox-gw is online." (Your gateway's name may differ.)

## If it does not work

- **Never comes online**: the gateway cannot reach the internet. Check the container's log for proxy or DNS errors.
- **Paired, then offline**: the container stopped. Start it again; the pairing is kept.
