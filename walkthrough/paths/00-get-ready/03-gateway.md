---
title: Pair your Edge Gateway
minutes: 10
page: deviceGateways
deepLink: /system/internetOfThings/deviceGateways
routeConfirmed: true
screenshot: shots/00-get-ready/03-gateway.png
shot:
  show: Device Gateways list with sims-gateway online.
  highlight: The gateway's id and status.
check: setup.gateway
---
The Fuuz Edge Gateway runs near the machines, on the plant-floor network. It dials out to your application, so no
inbound firewall rule is needed, and it carries every machine signal in this course. The simulation suite installs it
for you, and every simulator package expects it under one exact id: `sims-gateway`.

## Steps

1. Install the simulators first (the next step's installer starts the gateway too), or use the gateway already
   running on your HQ lab workstation.
2. Open the gateway's own page at `http://localhost:5990`, sign in with your Fuuz account, pick your application and
   keep the suggested gateway user. It pairs as `sims-gateway`: don't add a gateway by hand in **Device Gateways**,
   and don't rename it.
3. Click **Open Device Gateways** and wait until `sims-gateway` shows online.
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device gateway | Id | `sims-gateway` |

## You should see

**Passed**: "Gateway sims-gateway is online."

## If it does not work

- **Never comes online**: the gateway cannot reach the internet. Check its log in Docker Desktop for proxy or DNS
  errors.
- **Paired, then offline**: the container stopped. Start it again from the launch panel; the pairing is kept.
- **The simulator devices show no gateway**: the gateway is paired under another id, or a simulator package is an
  older version built for another gateway. Pair through `http://localhost:5990` so the id is `sims-gateway`, and
  install each package from its simulator's **Connect to Fuuz** page: Food Plant 1.3.2, ControlLogix 1.3.1 and
  Siemens S7 1.1.2 or later.
