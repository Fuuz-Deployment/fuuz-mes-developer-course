---
title: Subscribe to the checkweigher
minutes: 8
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
check: l06b.subscription
---
## Steps

1. Open the API Explorer (`/system/businessIntelligence/graphiQL`) and add the checkweigher's two counters, read every 5
   seconds, and its belt speed. The device's own form would make ids the mapper doesn't recognize.

   ```graphql
   mutation {
     createDeviceSubscription(payload: [
       { create: { id: "cw01.AcceptCount", name: "cw01.AcceptCount",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 5,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/AcceptCount"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "cw01.RejectCount", name: "cw01.RejectCount",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 5,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/RejectCount"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "cw01.BeltSpeed", name: "cw01.BeltSpeed",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CW01/BeltSpeed"], storeAndForward: false, continuousValues: false } } }
     ]) { id fullyQualifiedTopicName }
   }
   ```

2. Restart the gateway.
3. Click **Check my work**.

## You should see

**Passed**: "simsFoodPlantOpcua subscribes to the checkweigher's counters and belt speed."
