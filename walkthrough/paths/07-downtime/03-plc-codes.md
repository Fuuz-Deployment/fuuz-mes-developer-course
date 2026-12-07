---
title: Give each state its PLC code
minutes: 15
page: coreWorkunitManagement
deepLink: /mesCore/workunitManagement
routeConfirmed: false
screenshot: shots/07-downtime/03-plc-codes.png
shot:
  show: The LINE1-PRODUCTION state list with each fault state and its PLC code.
  highlight: The plcCode column.
check: l07.plcCodes
---
## Steps

1. Open the `LINE1-PRODUCTION` state list.
2. Set the **PLC code** on each fault state from the plant's fault table in **Name it exactly**.
3. Click **Check my work**.

## Name it exactly

| State | Category | PLC code |
|---|---|---|
| `JAM` | Unplanned Downtime | `120` |
| `ESTOP` | Unplanned Downtime | `1` |
| `GUARD` | Unplanned Downtime | `2` |
| `MOTOR` | Unplanned Downtime | `101` |
| `SENSOR` | Unplanned Downtime | `204` |
| `LOWAIR` | Unplanned Downtime | `210` |
| `PLCFAULT` | Unplanned Downtime | `420` |
| `CHANGEOVER` | Planned Downtime | none |

## You should see

**Passed**: "Every fault state on LINE1-PRODUCTION has a unique PLC code."
