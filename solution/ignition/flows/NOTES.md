# Flow notes

What each node in these reference flows is for, and what to watch for.

## Ignition 01 - Standard Signals From Ignition

- **Normalize Ignition Event**: Reads the standard path from the subscription id and drops values with bad quality.
- **Publish Standard Signal**: The same topic the course's Edge flows use, so the MES needs no change when a machine moves to Ignition.
- **Has Rejects?**: Only reject totals go on, so nothing empty is sent.
- **Hold Rejects**: Keeps messages in order: states go first, good counts 1.7 s later and rejects 3.3 s later.
- **Publish Rejects**: Every reject total goes this way, so they stay in order.
- **Has Anything But Counts?**: States, modes, faults, heartbeats and order acks go straight on.
- **Has Good Count?**: Good totals follow the state.
- **Hold Good Count**: Lets a state sent at the same time go first.
- **Publish Good Count**: Every good total goes this way, so they stay in order.
- **M2 State**: Select the subscription ignition.demo.plant1.line1.m2.State. It reads [default]demo/plant1/line1/m2/State.
- **M2 Mode**: Select the subscription ignition.demo.plant1.line1.m2.Mode. It reads [default]demo/plant1/line1/m2/Mode.
- **M2 Count Good**: Select the subscription ignition.demo.plant1.line1.m2.Count.Good. It reads [default]demo/plant1/line1/m2/Report/Good.
- **M2 Count Reject**: Select the subscription ignition.demo.plant1.line1.m2.Count.Reject. It reads [default]demo/plant1/line1/m2/Report/Reject.
- **M2 Fault Code**: Select the subscription ignition.demo.plant1.line1.m2.Fault.Code. It reads [default]demo/plant1/line1/m2/Fault/Code.
- **M2 Health Heartbeat**: Select the subscription ignition.demo.plant1.line1.m2.Health.Heartbeat. It reads [default]demo/plant1/line1/m2/Report/Heartbeat.
- **M2 Mes OrderAck**: Select the subscription ignition.demo.plant1.line1.m2.Mes.OrderAck. It reads [default]demo/plant1/line1/m2/Mes/OrderAck.
- **M2 Snapshot**: Select the subscription ignition.demo.plant1.line1.m2.Snapshot. It reads [default]demo/plant1/line1/m2/Report/Snapshot.
- **M1 State**: Select the subscription ignition.demo.plant1.line1.m1.State. It reads [default]demo/plant1/line1/m1/State.
- **M1 Mode**: Select the subscription ignition.demo.plant1.line1.m1.Mode. It reads [default]demo/plant1/line1/m1/Mode.
- **M1 Count Good**: Select the subscription ignition.demo.plant1.line1.m1.Count.Good. It reads [default]demo/plant1/line1/m1/Report/Good.
- **M1 Count Reject**: Select the subscription ignition.demo.plant1.line1.m1.Count.Reject. It reads [default]demo/plant1/line1/m1/Report/Reject.
- **M1 Fault Code**: Select the subscription ignition.demo.plant1.line1.m1.Fault.Code. It reads [default]demo/plant1/line1/m1/Fault/Code.
- **M1 Health Heartbeat**: Select the subscription ignition.demo.plant1.line1.m1.Health.Heartbeat. It reads [default]demo/plant1/line1/m1/Report/Heartbeat.
- **M1 Mes OrderAck**: Select the subscription ignition.demo.plant1.line1.m1.Mes.OrderAck. It reads [default]demo/plant1/line1/m1/Mes/OrderAck.
- **M1 Snapshot**: Select the subscription ignition.demo.plant1.line1.m1.Snapshot. It reads [default]demo/plant1/line1/m1/Report/Snapshot.
- **M4 State**: Select the subscription ignition.demo.plant1.line1.m4.State. It reads [default]demo/plant1/line1/m4/State.
- **M4 Count Good**: Select the subscription ignition.demo.plant1.line1.m4.Count.Good. It reads [default]demo/plant1/line1/m4/Report/Good.
- **M4 Count Reject**: Select the subscription ignition.demo.plant1.line1.m4.Count.Reject. It reads [default]demo/plant1/line1/m4/Report/Reject.
- **M4 Snapshot**: Select the subscription ignition.demo.plant1.line1.m4.Snapshot. It reads [default]demo/plant1/line1/m4/Report/Snapshot.
- **M3 State**: Select the subscription ignition.demo.plant1.line1.m3.State. It reads [default]demo/plant1/line1/m3/State.
- **M3 Mode**: Select the subscription ignition.demo.plant1.line1.m3.Mode. It reads [default]demo/plant1/line1/m3/Mode.
- **M3 Count Good**: Select the subscription ignition.demo.plant1.line1.m3.Count.Good. It reads [default]demo/plant1/line1/m3/Report/Good.
- **M3 Count Reject**: Select the subscription ignition.demo.plant1.line1.m3.Count.Reject. It reads [default]demo/plant1/line1/m3/Report/Reject.
- **M3 Fault Code**: Select the subscription ignition.demo.plant1.line1.m3.Fault.Code. It reads [default]demo/plant1/line1/m3/Fault/Code.
- **M3 Health Heartbeat**: Select the subscription ignition.demo.plant1.line1.m3.Health.Heartbeat. It reads [default]demo/plant1/line1/m3/Report/Heartbeat.
- **M3 Snapshot**: Select the subscription ignition.demo.plant1.line1.m3.Snapshot. It reads [default]demo/plant1/line1/m3/Report/Snapshot.

## Ignition 02 - Order Download Through Ignition

- **Order Loaded On A Workunit**: The same trigger as Document 01: MES Core's dispatch LOAD creates a ProductionSetupOutput.
- **Keep Setup Output**: A data change message carries value.before and value.after.
- **Get Machine, Devices And Order**: All device links, to see which path writes to this machine.
- **Shape Order**: Ideal duration is ISO 8601, such as PT1.5S; the machine wants seconds.
- **Keep Order**: The writes and the logs read it from the context.
- **Written Through Ignition?**: False for a machine the course's Document 01 writes to, and for one without order tags.
- **Write Order**: The order first, on its own: the machine must never see the request before the order. The request goes false here and true in the next write, so every download is a fresh request.
- **Order Written?**: No request unless every tag took its value.
- **Request Download**: The machine answers on Mes/OrderAck, which the MES sees as ORDER_ACK.
- **Request Written?**: Checks the last write too.
- **Log Download**: The acknowledgment arrives later, as a signal.
- **Log Failed Write**: Includes Ignition's answer for each tag.
- **Log Skipped**: Not an Ignition machine.

## Ignition 03 - Andon Light Through Ignition

- **Andon Call Changed**: The same trigger as Core Ext 02: a call is raised, acknowledged or resolved.
- **Get Machine, Devices And Open Calls**: All device links, to see which path drives this light.
- **Decide Light**: Core Ext 02's rule: the highest-priority open call sets the color, flashing once acknowledged.
- **Keep Decision**: The write and the logs read it from the context.
- **Written Through Ignition?**: False for a machine Core Ext 02 writes to, and for one without a light.
- **Set Stack Light**: One tag, written by Ignition.
- **Light Written?**: Ignition answers with a quality for the tag.
- **Log Light**: What the light shows now.
- **Log Failed Write**: Includes Ignition's answer.
