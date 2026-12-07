---
title: Build Edge 04
minutes: 25
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
check: l06b.mapper
---
## Steps

1. Create `Edge 04 - Vendor Checkweigher Mapper` (Edge) and select the `vendor/cw01/#` subscription.
2. In one JSONata transform: stamp `$now()`, map `cnt_ok` and `cnt_rej` to `Count/Good` and `Count/Reject`, and `st`
   to the state.
3. Decode `aw` in priority order: bit 3 skid e-stop, bit 1 load cell fault, bit 0 belt jam, bit 2 reject flap air.
   JSONata has no bitwise operators: bit `b` of `aw` is `$floor(aw / $power(2, b)) % 2`.
4. Publish to `mes.standardSignal` with `edgePath` `demo/plant1/line1/m4`. Add comment nodes, save and deploy.
5. Stop and restart the simulator. Its counters start from zero; M4's counts in Core must keep adding up.
6. Click **Check my work**.

## You should see

**Passed**: "M4 has state history and production, and no negative count after a restart."
