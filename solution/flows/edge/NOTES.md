# Flow notes

What each node in these reference flows is for, and what to watch for.

## Edge 01 - Standard Signal Normalizer

- **Standard Machine Events**: Select one M1 or M2 subscription per node, with one node per subscription all wired here; a node with none selected never fires. Name each subscription with the tag's standard path, such as demo.plant1.line1.m2.Count.Good: the event carries only that id (at the end of its topic) and the value, as a string.
- **Normalize To Standard Signal**: Reads the standard path from the subscription id at the end of the event topic and maps it to a signal name. Returns null for anything that isn't a standard signal.
- **Publish Standard Signal**: Every machine, standard or mapped, lands on mes.standardSignal. On the gateway, publish through the publishMessages mutation.

## Edge 02 - Brownfield Mapper (Machine 3)

- **Machine 3 ControlLogix Tags**: Pick the simsLogixL83e device (EtherNet/IP) from the simulator's package, with Line_State, Line_GoodCount, Line_RejectCount, Line_FaultCode, AlarmCode and HMI_Mode subscribed. Each event carries one tag: its subscription id ends in the tag name, and the value is a string. On the gateway this node listens to one subscription, so the flow has one node per tag, all wired to Set Context. install.py --gateway adds them; a node with none selected never fires.
- **Keep Raw Event**: Keeps the raw tag event so later nodes can read it after the query replaces the payload.
- **Lock Machine 3**: Raw events arrive in bursts; the lock keeps the raw image consistent.
- **Get Machine 3 Edge Record**: Reads the course's EdgeMachine record for Machine 3: it holds the mapper's last image of the PLC.
- **Keep Edge Record**: Adds the EdgeMachine record to the context as machine.
- **Map To Standard**: State translation, the OEM-to-plant fault table and counter pass-through all happen here, in JSONata.
- **Keep Signals**: Keeps the signals to publish; the next node saves the mapper state.
- **Save Mapper State**: Stores the new PLC image on the EdgeMachine record for the next event.
- **Unlock Machine 3**: Releases the lock as soon as the state is saved.
- **Signals To Publish**: Sends the signals on, or null to stop when this tag changed nothing.
- **Publish Standard Signals**: Publishes each signal as its own message on mes.standardSignal, exactly like a standard machine, through the publishMessages mutation.

## Edge 03 - Vendor Checkweigher Mapper (Machine 4)

- **Checkweigher Messages**: An MQTT client device on the lab broker with one subscription to vendor/cw01/#, payload encoding json. Select that subscription here: a node with no subscription selected never fires.
- **Map To Standard**: Parses the vendor payload, stamps gateway time and translates counts, run state and alarms, in JSONata. Returns null when there is nothing to publish.
- **Publish Standard Signals**: Publishes each signal as its own message on mes.standardSignal, exactly like a standard machine, through the publishMessages mutation.
