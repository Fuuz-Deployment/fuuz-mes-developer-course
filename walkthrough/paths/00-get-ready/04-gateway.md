---
title: Install Kojo and pair your Edge Gateway
minutes: 40
page: deviceGateways
deepLink: /system/internetOfThings/deviceGateways
routeConfirmed: true
screenshot: shots/00-get-ready/04-gateway.png
shot:
  show: Device Gateways list with sims-gateway online.
  highlight: The gateway's id and status.
check: setup.gateway
---
The course line runs in **Fuuz Kojo**, an app that runs simulated factory equipment on your computer: M1, M2 and M4 are
the filler, capper and checkweigher of the Food plant simulator's filling line, M3 is a real ControlLogix program, and
the ERP is the SAP S/4HANA simulator. The Fuuz Edge Gateway, `sims-gateway`, runs beside them in Docker and carries every
machine signal in this course. It dials out to your application, so Fuuz needs no inbound firewall rule. Every simulator
package expects it under one exact id: `sims-gateway`.

## Steps

At Fuuz HQ, your lab workstation already runs all of this: go to step 7.

1. Open Kojo's latest release at
   [github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest](https://github.com/Fuuz-Deployment/factory-simulation-suite/releases/latest),
   download the file for your computer, move it to a folder where it can stay, and start it:
   - **Windows**: double-click `fuuz-sim-win-x64.exe`. If Windows Firewall asks, click **Allow**. If you
     can't, click **Cancel**: with Docker Desktop, Kojo doesn't need the rule.
   - **Mac**: in Terminal, in that folder, run `chmod +x fuuz-sim-darwin-arm64`, then `./fuuz-sim-darwin-arm64`
     (`fuuz-sim-darwin-x64` on an Intel Mac).
   - **Linux**: in that folder, run `chmod +x fuuz-sim-linux-x64`, then `./fuuz-sim-linux-x64`.
2. Kojo opens `http://localhost:4880`. Under **All simulators**, **Install and update**, install the Food plant,
   ControlLogix, Siemens S7 and SAP S/4HANA simulators.
3. Give the ControlLogix its two addresses, with administrator rights. Run your computer's command from **Name it
   exactly** twice: once with `198.18.0.31` and once with `198.18.0.32`.
4. Under **All simulators**, start all four. Each should say **Running**.
5. Install Docker if you don't have it, and start it. On Windows, use Docker Desktop, not a Docker you installed inside
   WSL yourself: Windows Firewall stops a gateway inside WSL from reaching the simulators. If you can't use Docker Desktop,
   `GETTING-STARTED.md` (Windows without Docker Desktop) shows how to install the gateway on Windows itself. Open Kojo's **Setup wizard**, add your application (Kojo calls it a *tenant*), and download
   `docker-compose.yml` in the gateway step. In a terminal, in the folder you saved it to, run the two gateway commands
   from **Name it exactly**.
6. On the same computer, open the gateway's own page at `http://localhost:5990`. Enter your Fuuz email, password and
   domain, click **Continue**, pick your application, keep the suggested gateway user and click **Create/Log in user**. It pairs as `sims-gateway`: don't add a gateway by hand in **Device Gateways**,
   and don't rename it.
7. Click **Open Device Gateways** and wait until `sims-gateway` shows online.
8. Click **Check my work**.

## Name it exactly

| What | Value |
|---|---|
| Device gateway, Id | `sims-gateway` |
| PLC address, Windows (PowerShell as administrator) | `New-NetIPAddress -InterfaceAlias 'Loopback Pseudo-Interface 1' -IPAddress 198.18.0.31 -PrefixLength 32 -SkipAsSource $true` |
| PLC address, Mac | `sudo ifconfig lo0 alias 198.18.0.31/32` |
| PLC address, Linux | `sudo ip addr add 198.18.0.31/32 dev lo` |
| Gateway network, once per computer | `docker network create --subnet 172.30.0.0/24 plant-floor` |
| Start the gateway | `docker compose -p fuuz-sims-gateway -f docker-compose.yml up -d` |

## You should see

**Passed**: "Gateway sims-gateway is online."

## If it does not work

- **Windows says it protected your PC**: click **More info**, then **Run anyway**.
- **macOS can't verify the file**: click **Done**, open System Settings, **Privacy & Security**, click **Open Anyway**,
  and run it again. It asks only the first time.
- **The ControlLogix won't start**: its log says `198.18.0.31 is not an address of this computer`. Do step 3 again, with
  both addresses. A Mac or Linux computer loses them at every restart.
- **The Siemens S7 won't start on Linux** (`listen EACCES`): run
  `sudo sysctl -w net.ipv4.ip_unprivileged_port_start=102`, then start it again.
- **A port is in use**: look at **All simulators**, **Ports**. If this computer still has the earlier Docker version of
  the simulators, stop those containers.
- **The gateway never comes online**: it cannot reach the internet. Run
  `docker compose -p fuuz-sims-gateway logs --tail 100 gateway` and look for proxy or DNS errors.
- **Signed in to the wrong application**: on the gateway's page, click **Sign out** once and wait about five minutes,
  because the page can keep looking signed in. Then reload it and sign in to the right one.
- **Paired, then offline**: the gateway stopped. Start Docker, then run the start command again. The pairing is kept.
