---
title: Set your application's time zone
minutes: 3
page: settings
deepLink: /system/configuration/settings/TimeZone
routeConfirmed: true
screenshot: shots/00-get-ready/02-time-zone.png
shot:
  show: Settings, the Time Zone record, with its Default Value field.
  highlight: The Default Value field.
check: setup.timeZone
---
Shifts, OEE windows and every timestamp a supervisor reads depend on the application's time zone. A new application
has none, so each user sees times in their own browser's zone and the shift reports drift by hours. It is the setting
most often forgotten, so set it before anything else.

## Steps

1. Click **Open Settings**. It opens the **Time Zone** setting (menu: App Admin, App Management, Settings).
2. In **Default Value**, type the plant's zone and pick it from the list. Line 1 runs on `America/Detroit`; use your
   own plant's zone if you are following along with it. Save with the disk icon at the top left of the form.
   Timestamps everywhere now use this zone. The default applies to every user; a role or user value on the other tabs
   overrides it.
3. Click **Check my work**.

## Name it exactly

| Setting | Value |
|---|---|
| Time Zone, Default Value | `America/Detroit` |

## You should see

**Passed**: "The application runs on America/Detroit."

## If it does not work

- **Times still look wrong**: a role or your own user may have a Time Zone value of its own. Look at the Time Zone
  setting's **Role Setting Values** and **User Setting Values** tabs, and remove any you did not mean to set.
