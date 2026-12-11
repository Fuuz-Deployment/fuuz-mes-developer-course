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

1. Remote cohorts: from the course repo's
   [`simulators` folder](https://github.com/Fuuz-Deployment/fuuz-mes-developer-course/tree/main/simulators), download
   **Start-Course-Simulators.cmd** (Windows) or **Start-Course-Simulators-macOS.zip** (macOS) and double-click it.
   It installs Docker Desktop if needed, then starts the gateway (`sims-gateway`), the ControlLogix simulator and the
   Line 1 simulators, and opens the gateway's **Connect to Fuuz** page with a pairing code. At Fuuz HQ, your lab
   workstation already runs all of it.
2. Click **Open Device Gateways**, then the **+** button (Create), and pair the gateway with the code the
   **Connect to Fuuz** page shows.
3. Wait until its status shows online.
4. Click **Check my work**.

## You should see

**Passed**: "Gateway sandbox-gw is online." (Your gateway's name may differ.)

## If it does not work

- **Never comes online**: the gateway cannot reach the internet. Check the container's log for proxy or DNS errors.
- **The start file stops with an error**: make sure Docker Desktop is running (its whale icon says "Engine
  running"), then double-click the file again. Running it again any time restarts everything.
- **Paired, then offline**: the container stopped. Start it again; the pairing is kept.
