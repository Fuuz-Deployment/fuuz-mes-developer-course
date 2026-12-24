---
title: Build Edge 03
minutes: 25
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l06b.mapper
---
## Steps

1. Create `Edge 03 - Checkweigher Mapper (Machine 4)` (Edge) with one Device Subscription node per `cw01.*`
   subscription, all wired to one transform.
2. In that JSONata transform, stamp `$now()`, and map `AcceptCount` and `RejectCount` to `GOOD_COUNT` and
   `REJECT_COUNT` with `rolloverAt` 4294967296: they are 32-bit unsigned counters.
3. Turn `BeltSpeed` into the state: above zero is `EXECUTE`, zero is `STOPPED`. Return null for anything else.
4. Publish to `mes.standardSignal` with `edgePath` `demo/plant1/line1/m4`. Add comment nodes, save, deploy and
   assign the flow to your gateway, on its **Device Gateway Data Flows** tab in **Device Gateways**.
5. On the simulator's Tags page, write 0 to `CW01/AcceptCount`. M4's counts in Core must keep adding up.
6. Click **Check my work**.

## You should see

**Passed**: "M4 has state history and production, and no negative count after a reset."
