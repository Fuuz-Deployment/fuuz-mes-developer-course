# Line 1 through Ignition (optional)

Connects Line 1 to the course's MES through an Ignition gateway that has the Fuuz module for Ignition. The MES doesn't change: these flows use the same topic, signals and rules as the course's own.

| Flow | Type | In place of | What it does |
| --- | --- | --- | --- |
| Ignition 01 - Standard Signals From Ignition | Edge | Edge 01, 02 and 03 | Turns tag values into standard signals on `mes.standardSignal` |
| Ignition 02 - Order Download Through Ignition | Document | Document 01 | Writes a loaded order to the machine's tags |
| Ignition 03 - Andon Light Through Ignition | Document | Core Ext 02 | Sets the machine's stack light |
| Ignition 04 - Live Line 1 Values | Screen | | Sends each tag change to the open Line 1 screens |
| Ignition 05 - Read Line 1 Once | System | | Reads every value once when a Line 1 screen opens |
| Ignition 06 - Send To A Machine Screen | System | | Writes a speed target and a message to `FromFuuz` tags |
| Ignition 07 - Shift So Far | System | | Works out the current shift for the Shift screen |

| Screen | What it shows |
|---|---|
| **Line 1 Overview** | All four machines, and the active alarms |
| **Line 1 Machine** | One machine in detail, and a form that sends a speed target and a message to its operator |
| **Line 1 Alarms** | What needs attention now, and why each machine last stopped |
| **Line 1 Shift** | The current shift so far, from the MES |
| **Line 1 Work Orders** | What runs, what comes next, and the order each machine received |
| **Line 1 Call For Help** | Calls for help, with the stack lights |
| **Ignition Connection** | Whether values arrive, and what Ignition and the MES each know |

Ignition 02 and 03 act only on a machine that has an Ignition device link and no primary device link. Document 01 and Core Ext 02 keep writing to every machine with a primary one, so each machine has one writer.

## Before you start

- MES Core and the course's starter, solution and andon packages.
- An Ignition gateway with the Fuuz module, connected to your Edge Gateway and added in Fuuz as a device.
- Line 1's tags in Ignition's `default` tag provider, under `demo/plant1/line1/m1` to `m4`:

| Tags | Machines | Values |
| --- | --- | --- |
| `State` | All | PackML state, such as `EXECUTE` |
| `Mode`, `Fault/Code`, `Report/Heartbeat` | M1, M2, M3 | Mode name, fault number, a number that keeps changing |
| `Report/Good`, `Report/Reject` | All | Running totals |
| `Report/Snapshot` | All | `state\|mode\|fault\|heartbeat\|rejects\|good`, updated every 10 seconds, or `LOST\|<clock>` while Ignition has no data from the machine |
| `Order/Number`, `Order/Product`, `Order/IdealCycleTime`, `Mes/OrderReq`, `Mes/OrderAck` | M1, M2 | The order handshake. The ideal cycle time is in seconds |
| `Mes/AndonLight` | M1, M2 | Light color, with `_FLASH` once a call is acknowledged, or `OFF` |
| `FromFuuz/SpeedTarget`, `FromFuuz/Message` | All | What the Line 1 Machine screen sends to the operator. No machine reads them |

## Switch Line 1 over

1. Install `packages/dist/MES Developer Course Ignition Add-on@1.2.0.fuuz`, or run `python tools/install.py --only ignition`. Ignition 01 installs switched off.
2. In [subscriptions.graphql](subscriptions.graphql), fill in your gateway's id and the id that links the Ignition device to it, then run it in the API Explorer. It creates the 27 tag subscriptions and assigns Ignition 01 to your gateway.
3. Open **Ignition 01 - Standard Signals From Ignition**. In each Device Subscription node, select the subscription its note names. Save and deploy.
4. Switch off **Edge 01**, **Edge 02** and **Edge 03**, then switch on **Ignition 01**. With both on, every signal arrives twice.
5. For M1 and M2, link the Ignition device as a second, non-primary device, and clear **primary** on the machine's existing link:

   ```graphql
   mutation {
     createWorkunitDevice(payload: [{ create: { id: "M1-ignition", workunitId: "M1", deviceId: "YOUR_IGNITION_DEVICE_ID", primary: false } }]) { id }
     updateWorkunitDevice(payload: [{ where: { id: "M1-simsFoodPlantOpcua" }, update: { primary: false } }]) { id primary }
   }
   ```

6. Load an order on M2. Its number appears in `Order/Number`, and the machine answers on `Mes/OrderAck`.

## Show Line 1 in Fuuz

The screens find Ignition through the device links from step 5.

1. In [screen-subscriptions.graphql](screen-subscriptions.graphql), fill in the id that links the Ignition device to your gateway, then run it once. It creates 33 more tag subscriptions.
2. Open **Ignition 04 - Live Line 1 Values**. In the node **Line 1 Tags**, choose your Ignition device and your gateway. Leave **Device Subscription** at `#`: it means every subscription of that device. Save and deploy.
3. Open **MES Developer Course → MES Developer Course Ignition → Line 1 Overview**.

## Go back, or upgrade

To go back, switch off Ignition 01, switch on Edge 01, 02 and 03, and set **primary** on each machine's original link again.

After upgrading from 1.1.0 to 1.2.0, open the **Versions** tab of Ignition 01 and deploy the version in which you selected the subscriptions: it works the same as the new one. Check that Ignition 01 is switched on, then set up Ignition 04 as above.

The flows are generated by `tools/ignition_flows.py` and `tools/line1_screens.py`, the screens by `tools/line1_screens.py` and `tools/line1_mes_screens.py`. [What each node does](flows/NOTES.md).
