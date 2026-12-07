# Flow notes

What each node in these reference flows is for, and what to watch for.

## Edge 01 - Standard Signal Normalizer

- **Standard Machine Events**: Select the M1 and M2 subscriptions here; a node with no subscription selected never fires. Name each subscription with the tag's standard path, such as demo.plant1.line1.m2.Count.Good: the event carries only that id (at the end of its topic) and the value, as a string.
- **Normalize To Standard Signal**: Reads the standard path from the subscription id at the end of the event topic and maps it to a signal name. Returns null for anything that isn't a standard signal.
- **Publish Standard Signal**: Every machine, standard or mapped, lands on this one topic.

## Edge 02 - Brownfield Mapper (Machine 3)

- **Machine 3 ControlLogix Tags**: Pick the simsLogixL83e device (EtherNet/IP) from the simulator's package, with Line_State, Line_GoodCount, Line_RejectCount, Line_FaultCode, AlarmCode and HMI_Mode subscribed. Each event carries one tag: its subscription id ends in the tag name, and the value is a string. Select the subscriptions here; a node with none selected never fires.
- **Lock Machine 3**: Raw events arrive in bursts; the lock keeps the raw image consistent.
- **Map To Standard**: State translation, the OEM-to-plant fault table and counter pass-through all happen here, in JSONata.
- **Publish Standard Signals**: Bulk publishing sends each signal as its own message, exactly like a standard machine.

## Edge 03 - Standard Signal Handler

- **Standard Signals**: Fed by Edge 01 and Edge 02.
- **Lock Work Center**: One message per work center at a time so counter deltas never double count.
- **Decide What To Write**: Counter deltas, state changes and fault codes, in JSONata.
- **Write Count**: Empty arrays are skipped when there is nothing to write.
- **Write State Event**: Edge 03 creates the event; the downtime Document flow reacts to it.

## Edge 04 - Vendor Checkweigher Mapper (Machine 4)

- **Checkweigher Messages**: An MQTT client device on the lab broker with one subscription to vendor/cw01/#, payload encoding json. Select that subscription here: a node with no subscription selected never fires.
- **Map To Standard**: Parses the vendor payload, stamps gateway time and translates counts, run state and alarms, in JSONata. Returns null when there is nothing to publish.
- **Publish Standard Signals**: Bulk publishing sends each signal as its own message, exactly like a standard machine.
