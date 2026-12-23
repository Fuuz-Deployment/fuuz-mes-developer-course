---
title: "Tour: settings and app configurations"
minutes: 5
page: appConfigurations
deepLink: /system/configuration/applicationConfigurations
routeConfirmed: true
screenshot: shots/00-get-ready/10-tour-config.png
shot:
  show: App Configurations with MES Core's Work Order Print Doc Design and WMS Area Map.
  highlight: The Work Order Print Doc Design row.
check: setup.tourConfig
---
Two places hold the switches an MES developer reaches for most. **Settings** are the platform's own (time zone,
locale, date formats, theme), with a default for the application that a role or a user can override.
**App Configurations** are JSON documents a module keeps its own options in: MES Core keeps the document design it
prints work orders with there, and your own modules can keep theirs.

## Steps

1. Click **Open App Configurations** (App Admin, App Management) and double-click **Work Order Print Doc Design** to open it. Its
   **Config JSON Data** names the document design MES Core prints work orders with. Change nothing. The **Data
   Changes** tab shows who changed it and when.
2. Open **Always Display Time Zones** in Settings (`/system/configuration/settings/AlwaysDisplayTimeZones`), click
   its **Default Value** box until it shows a check (it starts as a dash) and save. Every timestamp now shows its zone (for example `7:42 AM EST`), which saves
   arguments about shift boundaries.
3. Click **Check my work**.

## You should see

**Passed**: "Every timestamp now shows its time zone."
