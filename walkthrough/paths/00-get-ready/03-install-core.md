---
title: Install the course package
minutes: 10
page: installedPackages
deepLink: /system/configuration/installedPackages
routeConfirmed: true
screenshot: shots/00-get-ready/03-install-core.png
shot:
  show: Installed Packages with the course package listed as installed.
  highlight: The package row and its version.
check: setup.core
---
One package, **MES Developer Course**, sets up everything the labs build on: **MES Core 1.0.12**, Fuuz's MES
accelerator (plant model, products, work orders, state and production history, and Core's flows and screens), Line 1's
plant data on Core, the training roles and badge-in employees, the **Course Data** screen with a week of sample
history, and the **Machine Control Panel** operators run orders from. It holds none of the models, flows or screens
you build. Nothing in this setup needs a script or an API key.

## Steps

1. Click **Open Installed Packages** and go to the **Manual Installation** tab.
2. Paste the package URL from **Name it exactly** under **Install From URL**, click **Standalone** (the install
   button stays disabled until you do; if the box then shows a check, click it again to clear it), install, and confirm
   the upload.
3. Open the installation from Installed Packages, then **Package Installation Logs**. Search again until the newest line
   is `[INSTALL END]`, which takes a few minutes. The stage can say **completed** before that.
4. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Package | URL | `https://raw.githubusercontent.com/Fuuz-Deployment/fuuz-mes-developer-course/main/packages/dist/MES%20Developer%20Course%401.22.0.fuuz` |
| Package | Name, version | `MES Developer Course`, `1.22.0` |

## You should see

**Passed**: "MES Developer Course 1.22.0 is installed, with MES Core 1.0.12 inside it."

## If it does not work

- **A data model id already exists**: the application already has MES Core, the course's separate packages, or models
  named like Core's (`Workcenter`, `Area`, `Product`, `WorkOrder`). Install the course package into a new, empty
  application.
