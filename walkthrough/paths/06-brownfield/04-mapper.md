---
title: Build Edge 02, the brownfield mapper
minutes: 25
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/06-brownfield/04-mapper.png
shot:
  show: Flow designer for Edge 02 - Brownfield Mapper with the subscription, lock, query, map transform, save and publish, each with a comment node.
  highlight: The Map To Standard transform's state table.
check: l06.mapper
---
## Steps

1. Create the flow in **Name it exactly**.
2. **Device Subscription**: add one node per `simsLogixL83e` subscription the mapper uses: `Line_State`, `AlarmCode`,
   `Line_FaultCode`, `HMI_Mode`, `Line_GoodCount` and `Line_RejectCount`. Leave out `Line_Speed` and the text tags: they
   change every second, and in the queue for the lock they crowd out the states and alarms. The node's list searches by name, and the
   names have the PLC's dots: look for `Line.State`, not `Line_State`.
3. **Mutex Lock** on `demo/plant1/line1/m3`: tags arrive in bursts, and the raw image must stay consistent. Use two
   lock nodes on that id: 2 retries for the good count, which repeats every second, and 20 for everything else, which
   the PLC sends only when it changes. Keep the time the tag came in too, and send counts on with that time, so the
   handler can tell an old count.
4. **Query** M3's `EdgeMachine` row and its `mapperState`.
5. **JSONata** (Scripts), *Map To Standard*:
   - Merge the new tag into the raw image.
   - `Line.State` 0 to 5 to `STOPPED`, `EXECUTE`, `IDLE`, `SUSPENDED`, `SUSPENDED`, `HELD`.
   - Precedence: an e-stop alarm (`AlarmCode` 1) gives `ABORTED`, and any other alarm that stops the line and has a
     plant fault code gives `HELD`, whatever `Line.State` says: this PLC reports a jam (120) as 4 Blocked, and a
     controller major fault (420) leaves it at 1. A warning such as 220 label low changes nothing.
   - OEM alarm number to the plant's fault code, from a table in the transform.
   - Counters pass through as they are: System 02 already handles a rollover, and a reset shows as a smaller value.
   - Until `Line_State` has reported once, publish no state at all.
6. **Mutate** `mapperState` with the new image, release the lock.
7. **Mutate**: publish the signals to `mes.standardSignal` with the `publishMessages` mutation, one message each.
8. Add comment nodes. Save and deploy, then assign the flow to your gateway: in **Device Gateways** (`/system/internetOfThings/deviceGateways`), open `sims-gateway` and add the flow on its **Device Gateway Data Flows** tab.
9. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `Edge 02 - Brownfield Mapper` |
| Data flow | Type | `Edge` |

## You should see

**Passed**: "Edge 02 is deployed and M3 has state history in Core."
