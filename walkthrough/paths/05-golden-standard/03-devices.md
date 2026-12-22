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
2. On its **Subscriptions** tab, add one subscription per standard tag for M1 and M2, using your tag template from
   the start of the lab. Give each the id of its standard path with dots, such as `demo.plant1.line1.m2.Count.Good`,
   and the node from the table below. Its name must be unique in the whole application. Set **Update Frequency** to 5 seconds on the two `Count` subscriptions: the
   filler and capper count about five bottles a second, and one message per bottle swamps the handler.
3. Restart the gateway, so it picks up the new subscriptions: `docker compose -p fuuz-sims-gateway restart gateway`.
4. Link the machines to their device in Core: on **Work Unit Device Map** (Resource Management,
   `/resourceManagement/workunits/workunitDevices`), press the **+** (Create) for each of `M1` and `M2`: tick
   **Primary**, pick **Device** `simsFoodPlantOpcua` and the **Workunit**, then save with the orange **+**. The order
   download and the andon light find a machine's device this way.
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

- **No events later**: a running gateway does not see new subscriptions until it restarts.
- **The `Mes` folder is missing**: update the Food plant simulator in Kojo (**All simulators**, **Install and
  update**), then press **Reset to preset**
  on its Tags page. The reset restarts the plant's counters from 0, so do it before you load an order, and if your
  handler already stores counts, set its stored totals to the new values.
