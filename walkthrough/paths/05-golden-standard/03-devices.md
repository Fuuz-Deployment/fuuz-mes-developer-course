---
title: Add the line devices and subscriptions
minutes: 12
page: devices
deepLink: /system/internetOfThings/devices
routeConfirmed: true
screenshot: shots/05-golden-standard/03-devices.png
shot:
  show: The Line 1 OPC UA device's Subscriptions tab with the M1 and M2 standard subscriptions.
  highlight: A subscription id that is the tag's standard path.
check: l05.devices
---
A subscription turns a tag change into an event an Edge flow reacts to. The event carries only the subscription's
id and the value, as a string, so the id is the tag's standard path.

## Steps

1. Click **Open Devices** (menu: Development, Edge Gateway, Connections). Add an **OPCUA Client** device for the Line 1 simulator (`line-sim`) on your gateway, with **Name it exactly**.
2. On its **Subscriptions** tab, add one subscription per standard tag for M1 and M2: `State`, `Mode`, `Count.Good`,
   `Count.Reject` and `Fault.Code`. Give each the id of its standard path with dots, such as
   `demo.plant1.line1.m2.Count.Good`.
3. Add an **MQTT Client** device on the lab broker, with one subscription to `demo/plant1/line1/m2/Count/Reject` (the
   vision station's rejects), payload encoding json.
4. Restart the gateway, so it picks up the new subscriptions.
5. Link the machines to their device in Core: on **Work Unit Device Map** (Resource Management,
   `/resourceManagement/workunits/workunitDevices`), press the **+** (Create) for each of `M1` and `M2`: tick **Primary**,
   pick **Device** `line1Opcua` and the **Workunit**, then save with the orange **+**. The order download and the andon light find a machine's device this way.
6. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Device | Id | `line1Opcua` (OPC UA, `opc.tcp://line-sim:4840/fuuz-course/`) |
| Device | Id | `labMqttBroker` (MQTT client, the lab broker) |
| Subscriptions | Ids | `demo.plant1.line1.m1.State`, `...m1.Mode`, `...m1.Count.Good`, `...m1.Count.Reject`, `...m1.Fault.Code`, and the same for `m2` |
| Workunit device | `M1`, `M2` | `line1Opcua`, primary |

## You should see

**Passed**: "line1Opcua has 10 standard subscriptions and is the primary device of M1 and M2, and labMqttBroker has
the M2 reject topic."

## If it does not work

- **No events later**: a running gateway does not see new subscriptions until it restarts.
- **Two subscriptions match one MQTT topic**: only the first one gets the message. Keep one subscription per topic.
