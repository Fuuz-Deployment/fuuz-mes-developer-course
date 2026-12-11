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
| `ESTOP` | Unplanned Downtime | `1` |
| `GUARD` | Unplanned Downtime | `2` |
| `JAM` | Unplanned Downtime | `101` |
| `LOWBOWL` | Unplanned Downtime | `104` |
| `MOTOR` | Unplanned Downtime | `110` |
| `CAPFEED` | Unplanned Downtime | `201` |
| `SENSOR` | Unplanned Downtime | `204` |
| `LOWAIR` | Unplanned Downtime | `210` |
| `PLCFAULT` | Unplanned Downtime | `420` |
| `CIP` | Planned Downtime | `10` |
| `MEETING` | Planned Downtime | none |

The Food plant's filler and capper report these numbers as their stop reason: `FIL-101` is 101, `CAP-201` is 201,
and 10 means the line is in clean in place. Edge 02 translates M3's own alarm numbers to the same table.

## You should see

**Passed**: "Every fault state on LINE1-PRODUCTION has a unique PLC code."
