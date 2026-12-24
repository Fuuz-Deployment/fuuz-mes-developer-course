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
- **Wired Tag Changed**: Edge 05 saves each tag's last value on EdgeTagMap; wiring and unwiring change it too.
- **Shape Tag Message**: The same message shape Edge 05 publishes for state and fault changes.
- **Publish Tag Change**: The Line Setup page listens here.
