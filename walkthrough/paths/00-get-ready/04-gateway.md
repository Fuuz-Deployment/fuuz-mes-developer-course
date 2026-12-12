---
title: Pair your Edge Gateway
minutes: 10
page: deviceGateways
deepLink: /system/internetOfThings/deviceGateways
routeConfirmed: true
screenshot: shots/00-get-ready/04-gateway.png
shot:
  show: Device Gateways list with sims-gateway online.
  highlight: The gateway's id and status.
check: setup.gateway
---
The course line runs on the Fuuz plant simulation suite: M1, M2 and M4 are the filler, capper and checkweigher of the
Food plant simulator's filling line, M3 is a real ControlLogix program, and the ERP is the SAP S/4HANA simulator. The
suite's installer also starts the Fuuz Edge Gateway, `sims-gateway`, which runs beside the simulators on the
plant-floor network. It dials out to your application, so no inbound firewall rule is needed, and it carries every
machine signal in this course. Every simulator package expects it under one exact id: `sims-gateway`.

## Steps

1. Remote cohorts: open the suite's latest release at
   [github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest).
   On Windows, download `Install-MesDeveloperBundle.cmd` and double-click it. On a Mac, download
   `Install-MesDeveloperBundle-macOS.zip`, double-click it, then double-click the `.command` inside. On Linux, unzip
   `Install-MesDeveloperBundle-Linux.zip` and double-click the `.sh` inside. It installs Docker Desktop if needed, the
   Food plant, ControlLogix, Siemens S7 and SAP S/4HANA simulators and `sims-gateway`, and opens the launch panel at
   `http://localhost:7990`. At Fuuz HQ, your lab workstation already runs all of it.
2. Open the gateway's own page at `http://localhost:5990`, sign in with your Fuuz account, pick your application and
   keep the suggested gateway user. It pairs as `sims-gateway`: don't add a gateway by hand in **Device Gateways**,
   and don't rename it.
3. Click **Open Device Gateways**.
4. Wait until `sims-gateway` shows online.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device gateway | Id | `sims-gateway` |

## You should see

**Passed**: "Gateway sims-gateway is online."

## If it does not work

- **Never comes online**: the gateway cannot reach the internet. Check its log on the launch panel for proxy or DNS
  errors.
- **The installer stops with an error**: make sure Docker Desktop is running (its whale icon says "Engine running"),
  then run the installer again.
- **macOS can't verify the file**: click **Done**, open System Settings, **Privacy & Security**, and click **Open
  Anyway** (on macOS 14 and earlier, right-click the file and choose **Open**). It asks only the first time.
- **Linux opens the file as text**: right-click it and choose **Run as a Program**.
- **Paired, then offline**: the gateway stopped. Start it again from the launch panel; the pairing is kept.
