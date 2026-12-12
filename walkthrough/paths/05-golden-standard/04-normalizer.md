---
title: Build Edge 01, the normalizer
minutes: 15
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/05-golden-standard/04-normalizer.png
shot:
  show: Flow designer for Edge 01 - Standard Signal Normalizer with Device Subscription, Transform, Publish and their comment nodes.
  highlight: The Device Subscription node with the M1 and M2 subscriptions selected.
check: l05.normalizer
---
## Steps

1. Create the flow in **Name it exactly**.
2. **Device Subscription** node: select every M1 and M2 subscription from the last step. A node with no
   subscription selected never fires.
3. **JSONata** (Scripts) node: read the standard path from the end of the event's `topic`, the value from `value`,
   and return a standard signal:

   ```
   { "edgePath": "demo/plant1/line1/m2", "signal": "Count/Good", "value": 1842, "sourceTime": "..." }
   ```

   Return `null` for anything that is not a standard signal, so nothing is published.
4. **Topic Publish** to topic `mes.standardSignal`.
5. Add a comment node over each node. Save and **Deploy** to your gateway.
6. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `Edge 01 - Standard Signal Normalizer` |
| Data flow | Type | `Edge` |
| Topic | Name | `mes.standardSignal` |

## You should see

**Passed**: "Edge 01 is deployed and has published standard signals." Open the **Event Explorer** and filter on
`mes.standardSignal` to watch them arrive.

## If it does not work

- **Values are strings**: they always are on a device event. Convert counters with `$number()`.
