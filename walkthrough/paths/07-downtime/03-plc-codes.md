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
   mutation { updateStateListState(payload: [{ where: { id: "LINE1-PRODUCTION-JAM" }, update: { plcCode: "1" } }]) { id plcCode } }
   ```

   Each code may appear only once.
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
| `MEETING` | Planned Downtime | none |

## You should see

**Passed**: "Every fault state on LINE1-PRODUCTION has a unique PLC code."
