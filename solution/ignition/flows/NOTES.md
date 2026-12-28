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

## Ignition 04 - Live Line 1 Values

- **Screen Opened**: Runs once, when a Line 1 screen opens.
- **Read Every Tag Once**: Ignition sends a value only when it changes, so the first values are read.
- **Shape The First Values**: Adds when they arrived, and one row that tells the screen the first read is done.
- **Line 1 Tags**: Select your Ignition device, then its gateway. Keep # in Device Subscription: it means every subscription of that device. It listens only while the screen is open.
- **Collect For One Second**: Redraws the screen once a second at most, however fast the tags change.
- **Newest Of Each Tag**: Turns the tag events into rows: the tag, its value and when Ignition set it. A value with bad quality is left empty.
- **Any Line 1 Values?**: Other tags on the same gateway are left out.
- **Update The Screen**: Puts the rows in the screen's LineValues table. Every element that reads them redraws. Nothing is saved.

## Ignition 05 - Read Line 1 Once

- **Asked By The Screen**: Called once when a Line 1 screen opens.
- **Try**: If Ignition doesn't answer, the screen still opens and says so.
- **Find The Ignition Device**: The device that Line 1's machines were linked to in module 12.
- **Read The Tags**: One request for every tag the screens show.
- **Shape The Rows**: The same row shape as the live values.
- **No Values**: The screen shows No data for every machine.
- **Respond**: Gives the rows to the screen.

## Ignition 06 - Send To A Machine Screen

- **Values To Send**: Called with { machine, speedTarget, message }.
- **Check Limits**: Nothing reaches Ignition unless it passes here.
- **Keep The Request**: The next steps need it after the query.
- **Within Limits?**: A refused request goes straight back with its reason.
- **Try**: If Ignition doesn't answer, the screen says so in plain words.
- **Find The Ignition Device**: The device that Line 1's machines were linked to in module 12.
- **Write To Ignition**: Two memory tags in the machine's FromFuuz folder. The machine itself isn't changed.
- **Check Quality**: A write counts only when Ignition gives both tags good quality.
- **No Answer**: The connection to Ignition is down, or the device isn't linked.
- **Respond**: Tells the screen what happened.

## Ignition 07 - Shift So Far

- **Asked By The Shift Screen**: Called when the screen opens, and when the MES announces a change.
- **Try**: If the MES can't answer, the screen says so.
- **Get Shift Schedules**: Each schedule event holds a daily rule, in plant time, and a duration.
- **Find The Shift Under Way**: The plant's clock decides, also after the clocks change.
- **Keep The Shift**: The next query replaces the payload.
- **Is A Shift Under Way?**: Between shifts there is nothing to work out.
- **No Shift Now**: The screen says that no shift is under way.
- **Get States And Units**: A state that began before the shift is cut off at its start.
- **Work Out The Shift So Far**: Availability, performance, quality and the time in each state, up to now.
- **No Answer**: The screen says that the MES didn't answer.
- **Respond**: Gives the figures to the screen.
