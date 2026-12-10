---
title: Install MES Core
minutes: 10
page: installedPackages
deepLink: /system/configuration/installedPackages
routeConfirmed: true
screenshot: shots/00-get-ready/03-install-core.png
shot:
  show: Installed Packages with MES Core 1.0.12 listed as installed.
  highlight: The MES Core row and its version.
check: setup.core
---
MES Core is Fuuz's MES accelerator: the plant model (area, workcenter, workunit), products, work orders, state and
production history, and the control panel operators run orders from. The labs build on it from the first hour, so it
goes in before anything else.

## Steps

1. Click **Open Installed Packages**.
2. On **Available Packages**, find **MES Accelerator Package** (that is MES Core) and install version **1.0.12**.
   Once installed it is listed as **Accelerator Package**.
3. Wait for the install to finish. It adds Core's module group, modules, models, flows and screens.
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Package | Name | `MES Core` |
| Package | Version | `1.0.12` |

## You should see

**Passed**: "MES Core 1.0.12 is installed."

## If it does not work

- **A data model id already exists**: something named like a Core model (`Workcenter`, `Area`, `Product`,
  `WorkOrder`) is already in the application. Core must go into an application that has none of them.
- **Another version is installed**: the labs are written for 1.0.12. Ask your instructor before you upgrade or
  downgrade.
