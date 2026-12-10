---
title: "Tour: settings and app configurations"
minutes: 5
page: appConfigurations
deepLink: /system/configuration/applicationConfigurations
routeConfirmed: true
screenshot: shots/00-get-ready/10-tour-config.png
shot:
  show: App Configurations with MES Core's workOrderPrintDocDesign and wmsAreaMap.
  highlight: The workOrderPrintDocDesign row.
check: setup.tourConfig
---
Two places hold the switches an MES developer reaches for most. **Settings** are the platform's own (time zone,
locale, date formats, theme), with a default for the application that a role or a user can override.
**App Configurations** are JSON documents a module keeps its own options in: MES Core keeps the document design it
prints work orders with there, and your own modules can keep theirs.

## Steps

1. Click **Open App Configurations** (App Admin, App Management, Configurations) and open
   `workOrderPrintDocDesign`. Read its JSON; change nothing.
2. Open **Settings** again (`/system/configuration/settings`) and open **Always Display Time Zones**. Set its
   **Default Value** to `true` and save. Every timestamp now shows its zone, which saves arguments about shift
   boundaries.
3. Click **Check my work**.

## You should see

**Passed**: "Every timestamp now shows its time zone."
