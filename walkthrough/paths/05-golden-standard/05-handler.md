---
title: Build System 02, the signal handler
minutes: 20
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/05-golden-standard/05-handler.png
shot:
  show: Flow designer for System 02 - Standard Signal Handler, from the topic through the lock, the query, the decide transform and the two Execute Flow calls into Core.
  highlight: The Mutex Lock on the edge path and the Execute Flow to productionFunctions.
check: l05.handler
---
The handler is the only flow that writes MES records from the line, and it never asks which machine sent a signal.
It is a System flow: the Edge flows publish standard signals at the gateway, and the handler picks them up in the
cloud, next to MES Core.

## Steps

1. Create the flow in **Name it exactly**, triggered by topic `mes.standardSignal`. A topic event is
   `{ headers, topic, value }`: the standard signal is `value`, so keep it on the context first.
2. **Mutex Lock** on the signal's `edgePath`. Two counter events from one machine must not read the same last value,
   or they double count. Give good counts 2 retries: a dropped one costs nothing, because the next one, a second
   later, carries the total. Send `Count/Reject`, `State`, `Mode` and `Fault/Code` through a second lock node on the
   same `edgePath` with 100 retries, about half a minute. The next reject can be minutes away, and a machine sends each
   state, mode and fault once, so a dropped one is lost.
3. **Query** the `EdgeMachine` row with that `edgePath`, its workunit, and the order loaded on it.
4. **JSONata** (Scripts) to decide:
   - `Count/Good` or `Count/Reject`: delta = new value minus `edgeState`'s last value. If the new value is smaller,
     the counter rolled over at 2^31, or someone reset it: never let the delta go negative. Keep the time of the last
     count too, and ignore a count sent before it. An old count that lands just after a reset would add thousands.
   - `State` or `Fault/Code`: the Core state to set, from the standard state and the fault code (looked up on the
     state list's `plcCode`). Keep the time of the last state in `edgeState` and ignore a state sent before it: two
     states sent within the same second can arrive in either order.
5. **Execute Flow** Core's `productionFunctions` with `PRODUCE` for a count on a workunit with an order loaded. With
   no order loaded, add the delta to `unloadedGoodCount` or `unloadedRejectCount` instead.
6. **Execute Flow** Core's `workunitFunctions` with `{ ACTION: "STATE_CHANGE", REQUEST: { DATA: { workunitId,
   modeId, stateId } } }` for a state change.
7. If Core refuses (`SUCCESS` is false), log its `MESSAGE` and do not save the edge state, so the next count retries.
   Otherwise **Mutate** `edgeState` with the last values. Release the lock on every path, the error path included.
8. Add comment nodes. Save and deploy.
9. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `System 02 - Standard Signal Handler` |
| Data flow | Type | `System` |

## You should see

**Passed**: "System 02 is deployed and has written state history for M1 and M2."

## If it does not work

- **STATE_CHANGE refused**: the state is not on the workunit's state list for its current mode.
- **No production**: nothing is loaded on M2. Counts go to `unloadedGoodCount` until an order is loaded.
