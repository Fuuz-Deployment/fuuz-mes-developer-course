---
title: Map fault codes to states
minutes: 15
page: coreWorkunitManagement
deepLink: /resourceManagement/workunits/workunitManagement
routeConfirmed: true
screenshot: shots/07-downtime/03-plc-codes.png
shot:
  show: The LINE1-PRODUCTION state list with each fault state and its PLC code.
  highlight: The plcCode column.
check: l07.plcCodes
---
Each fault state on the state list carries the plant's fault code, the number every machine publishes on
`Fault/Code` (G5 in the line standard). The handler looks a code up here, so a new fault is a row in this list, not a
change to a flow. The OEM numbers of M3 and M4 never reach this list: their mappers translate them first.

## Steps

1. Open the `LINE1-PRODUCTION` state list.
2. Compare each fault state's **PLC code** with the plant's fault table in **Name it exactly**. Fill in any that are
   missing and correct any that differ. Each code may appear only once.
3. Click **Check my work**.

## Name it exactly

| State | Category | PLC code |
|---|---|---|
| `JAM` | Unplanned Downtime | `1` |
| `LOWAIR` | Unplanned Downtime | `2` |
| `CAPFEED` | Unplanned Downtime | `3` |
| `ESTOP` | Unplanned Downtime | `4` |
| `SENSOR` | Unplanned Downtime | `5` |
| `MOTOR` | Unplanned Downtime | `7` |
| `GUARD` | Unplanned Downtime | `8` |
| `PLCFAULT` | Unplanned Downtime | `9` |
| `CHANGEOVER` | Planned Downtime | none |

## You should see

**Passed**: "Every fault state on LINE1-PRODUCTION has a unique PLC code."
