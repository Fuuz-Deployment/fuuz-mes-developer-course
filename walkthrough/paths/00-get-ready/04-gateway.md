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
The course line runs on the Fuuz plant simulation suite: M1, M2 and M4 are the filler, capper and checkweigher of the
Food plant simulator's filling line, M3 is a real ControlLogix program, and the ERP is the SAP S/4HANA simulator. The
suite's installer also starts the Fuuz Edge Gateway, `sims-gateway`, which runs beside the simulators on the
plant-floor network. It dials out to your application, so no inbound firewall rule is needed, and it carries every
machine signal in this course.

## Steps

1. Remote cohorts: open the suite's latest release at
   [github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest).
   On Windows, download `Install-MesDeveloperBundle.cmd` and double-click it. On macOS or Linux, copy the release
   page's one-line installer into Terminal with `--bundle mes-developer` at its end. It installs Docker Desktop if
   needed, the Food plant, ControlLogix, Siemens S7 and SAP S/4HANA simulators and `sims-gateway`, and opens the
   launch panel at `http://localhost:7990`. At Fuuz HQ, your lab workstation already runs all of it.
2. On the launch panel, open any simulator's **Connect to Fuuz** page for the gateway's pairing code.
3. Click **Open Device Gateways**, then the **+** button (Create), and pair the gateway with that code.
4. Wait until its status shows online.
5. Click **Check my work**.

## You should see

**Passed**: "Gateway sims-gateway is online." (Your gateway's name may differ.)

## If it does not work

- **Never comes online**: the gateway cannot reach the internet. Check its log on the launch panel for proxy or DNS
  errors.
- **The installer stops with an error**: make sure Docker Desktop is running (its whale icon says "Engine running"),
  then run the installer again.
- **Paired, then offline**: the gateway stopped. Start it again from the launch panel; the pairing is kept.
