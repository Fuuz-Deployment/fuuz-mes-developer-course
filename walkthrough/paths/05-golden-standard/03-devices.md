---
title: Add the line subscriptions
minutes: 12
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
screenshot: shots/05-golden-standard/03-devices.png
shot:
  show: simsFoodPlantOpcua's Subscriptions tab with the M1 and M2 standard subscriptions.
  highlight: A subscription id that is the tag's standard path.
check: l05.devices
---
A subscription turns a tag change into an event an Edge flow reacts to. The event carries only the subscription's
id and the value, as a string, so the id is the tag's standard path, whatever the machine calls the tag.

## Steps

1. Click **Open Devices** and open `simsFoodPlantOpcua`, the Food plant simulator's device. M1 is its `FILLER01` and
   M2 its `CAPPER01`, on `LINE-FILL1`.
2. Compare your tag template from the start of the lab with the table below. Then open the API Explorer
   (`/system/businessIntelligence/graphiQL`) and add M1's first three tags. If you added them during setup, skip this command.

   ```graphql
   mutation {
     createDeviceSubscription(payload: [
       { create: { id: "demo.plant1.line1.m1.State", name: "demo.plant1.line1.m1.State",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mirror/StateCurrentText"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m1.Count.Good", name: "demo.plant1.line1.m1.Count.Good",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 5,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mes/GoodCount"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m1.Health.Heartbeat", name: "demo.plant1.line1.m1.Health.Heartbeat",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mes/Heartbeat"], storeAndForward: false, continuousValues: false } } }
     ]) { id fullyQualifiedTopicName }
   }
   ```

   Add the other ten the same way:

   ```graphql
   mutation {
     createDeviceSubscription(payload: [
       { create: { id: "demo.plant1.line1.m1.Mode", name: "demo.plant1.line1.m1.Mode",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mirror/UnitModeCurrent"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m1.Count.Reject", name: "demo.plant1.line1.m1.Count.Reject",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 5,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mirror/ProdDefectiveCount"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m1.Fault.Code", name: "demo.plant1.line1.m1.Fault.Code",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/FILLER01/Mirror/StopReasonId"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m2.State", name: "demo.plant1.line1.m2.State",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mirror/StateCurrentText"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m2.Mode", name: "demo.plant1.line1.m2.Mode",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mirror/UnitModeCurrent"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m2.Count.Good", name: "demo.plant1.line1.m2.Count.Good",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 5,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mes/GoodCount"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m2.Count.Reject", name: "demo.plant1.line1.m2.Count.Reject",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 5,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mirror/ProdDefectiveCount"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m2.Fault.Code", name: "demo.plant1.line1.m2.Fault.Code",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mirror/StopReasonId"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m2.Health.Heartbeat", name: "demo.plant1.line1.m2.Health.Heartbeat",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mes/Heartbeat"], storeAndForward: false, continuousValues: false } } }
       { create: { id: "demo.plant1.line1.m2.Mes.OrderAck", name: "demo.plant1.line1.m2.Mes.OrderAck",
         deviceGatewayDeviceId: "sims-gateway.simsFoodPlantOpcua", deviceSubscriptionTypeId: "nodeValues", updateFrequencySeconds: 1,
         configuration: { nodes: ["ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/CAPPER01/Mes/OrderAck"], storeAndForward: false, continuousValues: false } } }
     ]) { id fullyQualifiedTopicName }
   }
   ```

   Each count is read every 5 seconds: the filler and capper count about five bottles a second, and one message per
   bottle swamps the handler. Don't add them in the device's **Subscriptions** form: it makes an id of its own (`demoPlant1Line1M1State`), and the labs' flows look for the id with dots. If you already did, delete those first, because each name can be used only once.
3. Restart the gateway, so it picks up the new subscriptions: `docker compose -p fuuz-sims-gateway restart gateway`.
4. Link the machines to their device in Core: on **Work Unit Device Map** (Resource Management,
   `/resourceManagement/workunits/workunitDevices`), press **Add mapping** for each of `M1` and `M2`: pick the
   **Equipment**, pick the **Device** *sims: OPC UA food plant* (the list shows names; its id is `simsFoodPlantOpcua`),
   tick **Primary** and save. The order download and the andon light find a machine's device this way.
5. Click **Check my work**.

## Name it exactly

Every node id starts with `ns=1;s=ENT-ACME/SITE-DETROIT/AREA-PACKAGING/LINE-FILL1/`, then `FILLER01/` for M1 or `CAPPER01/` for M2.

| Subscription id (for `m1` and `m2`) | Node, after the machine folder |
|---|---|
| `demo.plant1.line1.m2.State` | `Mirror/StateCurrentText` |
| `demo.plant1.line1.m2.Mode` | `Mirror/UnitModeCurrent` |
| `demo.plant1.line1.m2.Count.Good` | `Mes/GoodCount` |
| `demo.plant1.line1.m2.Count.Reject` | `Mirror/ProdDefectiveCount` |
| `demo.plant1.line1.m2.Fault.Code` | `Mirror/StopReasonId` |
| `demo.plant1.line1.m2.Health.Heartbeat` | `Mes/Heartbeat` |
| `demo.plant1.line1.m2.Mes.OrderAck` | `Mes/OrderAck` (M2 only) |
| Workunit device for `M1`, `M2` | `simsFoodPlantOpcua`, primary |

## You should see

**Passed**: "simsFoodPlantOpcua has the M1 and M2 standard subscriptions and is the primary device of M1 and M2."

## If it does not work

- **A record already exists in the DeviceSubscription model**: one of the command's subscriptions is already there, so
  none of them were added. If the existing one's id has no dots, delete it on the device's **Subscriptions** tab.
  Otherwise take it out of the command. Then run it again.
- **No events later**: a running gateway does not see new subscriptions until it restarts.
- **The `Mes` folder is missing**: update the Food plant simulator in Kojo (**All simulators**, **Install and
  update**), then press **Reset to preset**
  on its Tags page. The reset restarts the plant's counters from 0, so do it before you load an order, and if your
  handler already stores counts, set its stored totals to the new values.
