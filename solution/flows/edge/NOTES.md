# Flow notes

What each node in these reference flows is for, and what to watch for.

## Edge 01 - Standard Signal Normalizer

- **Standard Machine Events**: Leave the device blank to subscribe to every device on the line's gateway, or pick Machines 1 and 2.
- **Normalize To Standard Signal**: Maps the standard tag path to a signal name. Returns null for anything that isn't a standard signal.
- **Publish Standard Signal**: Every machine, standard or mapped, lands on this one topic.

## Edge 02 - Brownfield Mapper (Machine 3)

- **Machine 3 ControlLogix Tags**: Pick the simsLogixL83e device (EtherNet/IP) from the simulator's package, with Line_State, Line_GoodCount, Line_RejectCount, Line_FaultCode, AlarmCode and HMI_Mode subscribed.
- **Lock Machine 3**: Raw events arrive in bursts; the lock keeps the raw image consistent.
- **Map To Standard**: State translation, the OEM-to-plant fault table and counter pass-through all happen here.
- **Publish Standard Signals**: Bulk publishing sends each signal as its own message, exactly like a standard machine.

## Edge 03 - Standard Signal Handler

- **Standard Signals**: Fed by Edge 01 and Edge 02.
- **Lock Work Center**: One message per work center at a time so counter deltas never double count.
- **Write Count**: Empty arrays are skipped when there is nothing to write.
- **Write State Event**: Edge 03 creates the event; the downtime Document flow reacts to it.
