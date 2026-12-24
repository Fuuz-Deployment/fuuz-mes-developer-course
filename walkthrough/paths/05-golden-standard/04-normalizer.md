---
title: Build Edge 01, the normalizer
minutes: 15
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/05-golden-standard/04-normalizer.png
shot:
  show: Flow designer for Edge 01 - Standard Signal Normalizer with its Device Subscription nodes, Transform, Mutate and their comment nodes.
  highlight: The Device Subscription nodes, one per M1 and M2 subscription.
check: l05.normalizer
---
## Steps

1. Give the gateway's user access to the `mesDevCourse` module and to publishing: follow **Give the gateway access** in
   `GETTING-STARTED.md`. Without it nothing reaches the topic.
2. Create the flow in **Name it exactly**.
3. Add one **Device Subscription** node per M1 and M2 subscription from the last step, all wired to the same next
   node. On the gateway a node listens to exactly one subscription, and a node with none selected never fires.
4. **JSONata** (Scripts) node: read the standard path from the end of the event's `topic`, the value from `value`,
   and return a standard signal:

   ```
   { "edgePath": "demo/plant1/line1/m2", "signal": "Count/Good", "value": 1842, "sourceTime": "..." }
   ```

   Return `null` for anything that is not a standard signal, so nothing is published.
5. **Mutate** node: publish the signal to topic `mes.standardSignal` with the `publishMessages` mutation. On the
   gateway, the Topic Publish node can't find application topics.
6. Add a comment node over each node. Save and **Deploy**, then assign the flow to your gateway: in **Device Gateways** (`/system/internetOfThings/deviceGateways`), open `sims-gateway` and add the flow on its **Device Gateway Data Flows** tab. An unassigned Edge flow never runs.
7. Click **Check my work**.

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

- **Access errors in the gateway's log, and nothing on the topic**: the gateway's user has no policy yet (step 1). After
  you add it, the errors can go on for a few minutes. When they stop, restart the gateway so it sends every machine's
  current state again.
- **Values are strings**: they always are on a device event. Convert counters with `$number()`.
