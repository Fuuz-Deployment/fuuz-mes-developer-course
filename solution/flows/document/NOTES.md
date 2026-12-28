# Flow notes

What each node in these reference flows is for, and what to watch for.

## Document 01 - Order Download Handshake

- **Order Loaded On A Workunit**: MES Core's dispatch LOAD creates a ProductionSetupOutput for the workunit: that is the moment the order starts there.
- **Keep Setup Output**: A data change message carries value.before and value.after.
- **Get Machine, Device And Order**: The workunit's primary WorkunitDevice is the gateway device; EdgeMachine says whether it follows the standard. Its subscriptions are named with the standard path, so the Health.Heartbeat one tells where the machine's MES tags are.
- **Shape Order Context**: Flattens the answer and converts the workunit's ideal duration (ISO 8601, such as PT1.5S) to seconds.
- **Keep Order Context**: The device write and both logs read it from the context.
- **Machine Can Take Orders?**: MAPPED machines have no order tags; the MES keeps the context instead.
- **Write Order Context**: Writes the order tags, then OrderReq, in the machine's Mes folder with the OPC UA driver's write function (opcuaWrite): one entry per node, each with its OPC UA data type.
- **Log Download**: The machine acknowledges on OrderAck (subscribed as Mes/OrderAck), which the handler sees as ORDER_ACK.
- **Log Skipped**: No primary device, no Health.Heartbeat subscription to find the tags by, or a MAPPED machine: nothing to write.

## Document 02 - Live Screen Updates

- **Loaded Order Changed**: MES Core keeps a loaded order's good and scrap counts on ProductionSetupOutput and announces nothing when they change.
- **Count Changed?**: Good, scrap or order quantity differs, or the order was loaded or unloaded. Any other edit stops here.
- **Shape Count Message**: The equipment comes first: screens filter on workunitId.
- **Publish Count Change**: Control panels and the Production Home listen here.
- **Andon Request Changed**: MES Core announces only Quality and Supervisor requests. This hears every type.
- **Shape Request Message**: An AndonRequest names its equipment in source.
- **Andon Call Changed**: Lab 12's own AndonCall model: raised, acknowledged or resolved.
- **Shape Call Message**: The same message shape as a request, so one topic serves both.
- **Publish Andon Change**: Control panels, the Andon board and the Production Home listen here.
- **Shift Ended**: System 01 writes one OEE result for each workunit when its shift ends. A rerun updates the result, so only a new one counts.
- **Shape Shift Ended Message**: Names the shift that ended: a panel still showing it reads the new one.
- **State History Added**: MES Core stamps the shift under way on every state change.
- **Operator History Added**: MES Core stamps it on every sign-in and sign-out too.
- **Record Is Current?**: Sample history and late entries carry a past shift: they stop here.
- **Shape Shift Message**: Names the shift under way: a panel already showing it does nothing.
- **Publish Shift Change**: Control panels listen here for their shift label.
- **Wired Tag Changed**: Edge 05 saves each tag's last value on EdgeTagMap; wiring and unwiring change it too.
- **Shape Tag Message**: The same message shape Edge 05 publishes for state and fault changes.
- **Publish Tag Change**: The Line Setup page listens here.

## Document 03 - Order Totals From Production History

- **Production History Changed**: Every record of units made, whoever writes it: MES Core, a screen or another system.
- **Order Total Changed?**: Only records that belong to an order, and only when the quantity, the scrap flag or the order differs. Any other edit stops here.
- **Keep Order Ids**: A record moved to another order changes both. since: from when records are read one by one, the last minute for a new record, all of them for an edit or a delete.
- **Order Finished At A Station**: An order can be finished short of its quantity, and then no further count arrives to complete it.
- **Just Set To Complete?**: This flow's own quantity updates stop here.
- **Keep Finished Order Id**: The quantity is already right; only the work order needs a look.
- **Lock Order**: One change at a time for an order, so an older sum never replaces a newer one.
- **Try**: Any error is logged, and the lock is still released.
- **Production Changed?**: A finished order skips the sum.
- **Sum Production History**: Adds up all the records each time instead of adding the new one, so a missed, repeated or corrected record can't leave the total wrong. Fuuz sums on a copy of the database that can be a moment behind, so the newest records are read from the primary, one by one.
- **Find Totals To Save**: Scrap is left out. An order that was deleted, or whose total is already right, is skipped.
- **Anything To Save?**: While an order runs for the first time, MES Core's number is already right.
- **Save Produced Quantity**: Fuuz works out the balance from it.
- **Get Work Order Now**: Read after the total is saved, so when two machines finish an order together, the last one sees both totals.
- **Is The Work Order Done?**: Made: every process reached the order quantity, MES Core's own rule. Finished: every process was sent to a station, and nothing of it is loaded, on hold or waiting. A canceled order is left alone, and one on hold is not finished for you.
- **Work Order Done?**: Usually not yet.
- **Complete Work Order**: Integration 02 posts an ERP order from this change.
- **Log Order Total Error**: The next record of the order puts its total right.
- **Unlock Order**: Releases the lock on every path.
