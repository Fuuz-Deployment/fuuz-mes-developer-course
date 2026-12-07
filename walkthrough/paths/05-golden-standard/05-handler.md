---
title: Build Edge 03, the signal handler
minutes: 20
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/05-golden-standard/05-handler.png
shot:
  show: Flow designer for Edge 03 - Standard Signal Handler, from the topic through the lock, the query, the decide transform and the two Execute Flow calls into Core.
  highlight: The Mutex Lock on the edge path and the Execute Flow to productionFunctions.
check: l05.handler
---
The handler is the only flow that writes MES records from the line, and it never asks which machine sent a signal.

## Steps

1. Create the flow in **Name it exactly**, triggered by topic `mes.standardSignal`.
2. **Mutex Lock** on the signal's `edgePath`. Two counter events from one machine must not read the same last value,
   or they double count.
3. **Query** the `EdgeMachine` row with that `edgePath`, its workunit, and the order loaded on it.
4. **Transform** (JSONata) to decide:
   - `Count/Good` or `Count/Reject`: delta = new value minus `edgeState`'s last value. If the new value is smaller,
     the counter rolled over at 2^31: add 2^31 instead of going negative.
   - `State` or `Fault/Code`: the Core state to set, from the standard state and the fault code (looked up on the
     state list's `plcCode`).
5. **Execute Flow** Core's `productionFunctions` with `PRODUCE` for a count on a workunit with an order loaded. With
   no order loaded, add the delta to `unloadedGoodCount` or `unloadedRejectCount` instead.
6. **Execute Flow** Core's `workunitFunctions` with `{ ACTION: "STATE_CHANGE", REQUEST: { DATA: { workunitId,
   modeId, stateId } } }` for a state change.
7. **Mutate** `edgeState` with the last values. Release the lock.
8. Add comment nodes. Save and deploy.
9. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `Edge 03 - Standard Signal Handler` |
| Data flow | Type | `Edge` |

## You should see

**Passed**: "Edge 03 is deployed and has written state history for M1 and M2."

## If it does not work

- **STATE_CHANGE refused**: the state is not on the workunit's state list for its current mode.
- **No production**: nothing is loaded on M2. Counts go to `unloadedGoodCount` until an order is loaded.
