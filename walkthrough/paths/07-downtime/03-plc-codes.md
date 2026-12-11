---
title: Map fault codes to states
minutes: 15
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
screenshot: shots/07-downtime/03-plc-codes.png
shot:
  show: The API Explorer with the LINE1-PRODUCTION states and their PLC codes in the answer.
  highlight: The plcCode values.
check: l07.plcCodes
---
Each fault state on the state list carries the plant's fault code, the number every machine publishes on
`Fault/Code` (G5 in the line standard). The handler looks a code up here, so a new fault is a row in this list, not a
change to a flow. The OEM numbers of M3 and M4 never reach this list: their mappers translate them first.

## Steps

1. Click **Open API Explorer**. Core's Workunit Management screen shows a machine's state lists but not the codes on
   them, so read them here:

   ```graphql
   query mesDevCoursePlcCodes { stateListState(where: { stateListId: { _eq: "LINE1-PRODUCTION" } }, first: 50) { edges { node { id stateId plcCode } } } }
   ```

2. Compare each fault state's `plcCode` with the plant's fault table in **Name it exactly**. Set any that are missing
   or differ, one mutation per state, for example:

   ```graphql
   mutation { updateStateListState(payload: [{ where: { id: "LINE1-PRODUCTION-JAM" }, update: { plcCode: "101" } }]) { id plcCode } }
   ```

   Each code may appear only once.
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
