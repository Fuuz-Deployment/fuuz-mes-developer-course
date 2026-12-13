---
title: Subscribe to the checkweigher
minutes: 8
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
check: l06b.subscription
---
## Steps

1. On `simsFoodPlantOpcua`, add three subscriptions with these ids and nodes:
   - `cw01.AcceptCount` on `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/AcceptCount`
   - `cw01.RejectCount` on `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/RejectCount`
   - `cw01.BeltSpeed` on `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/BeltSpeed`
   Set **Update Frequency** to 5 seconds on the two counters; `BeltSpeed` stays at 1.
2. Restart the gateway.
3. Click **Check my work**.

## You should see

**Passed**: "simsFoodPlantOpcua subscribes to the checkweigher's counters and belt speed."
