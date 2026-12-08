# Flow notes

What each node in these reference flows is for, and what to watch for.

## Document 01 - Order Download Handshake

- **Order Loaded On A Workunit**: MES Core's dispatch LOAD creates a ProductionSetupOutput for the workunit: that is the moment the order starts there.
- **Keep Setup Output**: A data change message carries value.before and value.after.
- **Get Machine, Device And Order**: The workunit's primary WorkunitDevice is the gateway device; EdgeMachine says whether it follows the standard.
- **Shape Order Context**: Flattens the answer and converts the workunit's ideal duration (ISO 8601, such as PT1.5S) to seconds.
- **Keep Order Context**: The device write and both logs read it from the context.
- **Machine Can Take Orders?**: MAPPED machines have no order tags; the MES keeps the context instead.
- **Write Order Context**: Writes the order tags, then Mes.OrderReq, with the OPC UA driver's write function (opcuaWrite): one entry per node, each with its OPC UA data type.
- **Log Download**: The machine acknowledges with Mes/OrderAck, which the handler sees as ORDER_ACK.
- **Log Skipped**: No primary device, or a MAPPED machine: nothing to write.
