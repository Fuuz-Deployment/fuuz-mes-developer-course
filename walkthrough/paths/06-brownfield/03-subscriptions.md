---
title: Subscribe to the tags M3 has
minutes: 10
page: devices
deepLink: /system/internetOfThings/devices/simsLogixL83e?component=DeviceSubscriptionNestedTable
routeConfirmed: true
check: l06.subscriptions
---
The package gave `simsLogixL83e` six subscriptions. The mapper needs three more.

## Steps

1. Open the API Explorer (`/system/businessIntelligence/graphiQL`) and add the three subscriptions. Each id ends like the
   package's own, because the mapper reads the tag from the end of the event's topic. The PLC's tag names have a dot
   where the ids have an underscore. The device's own form would make a different id.

   ```graphql
   mutation {
     createDeviceSubscription(payload: [
       { create: { id: "sims.simsLogixL83e.Line_RejectCount", name: "Line.RejectCount",
         deviceGatewayDeviceId: "sims-gateway.simsLogixL83e", deviceSubscriptionTypeId: "tagValues", updateFrequencySeconds: 5,
         configuration: { tag: "Line.RejectCount", type: "DINT", storeAndForward: false, continuousValues: false } } }
       { create: { id: "sims.simsLogixL83e.Line_FaultCode", name: "Line.FaultCode",
         deviceGatewayDeviceId: "sims-gateway.simsLogixL83e", deviceSubscriptionTypeId: "tagValues", updateFrequencySeconds: 1,
         configuration: { tag: "Line.FaultCode", type: "DINT", storeAndForward: false, continuousValues: false } } }
       { create: { id: "sims.simsLogixL83e.HMI_Mode", name: "HMI_Mode",
         deviceGatewayDeviceId: "sims-gateway.simsLogixL83e", deviceSubscriptionTypeId: "tagValues", updateFrequencySeconds: 1,
         configuration: { tag: "HMI_Mode", type: "SINT", storeAndForward: false, continuousValues: false } } }
     ]) { id fullyQualifiedTopicName }
   }
   ```

2. Click **Open Devices** and check that the device has nine.
3. Restart the gateway.
4. On **Work Unit Device Map** (Resource Management, `/resourceManagement/workunits/workunitDevices`), press **Add
   mapping**, pick the **Equipment** `M3` and the **Device** *sims: ControlLogix 1756-L83E* (its id is `simsLogixL83e`;
   not the *slow scan* one), leave **Primary** unticked and save. Primary stays off because the andon light in Lab 12
   drives a workunit's primary device, and the ControlLogix has no light.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Subscription | Id, tag, type | `sims.simsLogixL83e.Line_RejectCount`, `Line.RejectCount`, DINT |
| Subscription | Id, tag, type | `sims.simsLogixL83e.Line_FaultCode`, `Line.FaultCode`, DINT |
| Subscription | Id, tag, type | `sims.simsLogixL83e.HMI_Mode`, `HMI_Mode`, SINT |
| Workunit device | `M3` | `simsLogixL83e`, not primary |

## You should see

**Passed**: "simsLogixL83e has the nine subscriptions the mapper reads and is linked to M3."

## If it does not work

- **The whole device stops reading**: the EtherNet/IP driver stops the scan when one tag fails. Check for
  `Line_RejectCount` typed as the tag instead of `Line.RejectCount`. Do not subscribe to
  the `Alarm` BOOL array; read `AlarmCode` instead.
