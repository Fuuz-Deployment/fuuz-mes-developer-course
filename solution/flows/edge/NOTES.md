# Flow notes

What each node in these reference flows is for, and what to watch for.

## Edge 01 - Standard Signal Normalizer

- **Standard Machine Events**: Select one M1 or M2 subscription per node, with one node per subscription all wired here; a node with none selected never fires. Name each subscription with the tag's standard path, such as demo.plant1.line1.m2.Count.Good for the capper's Mes/GoodCount node: the event carries only that id (at the end of its topic) and the value, as a string.
- **Normalize To Standard Signal**: Reads the standard path from the subscription id at the end of the event topic and maps it to a signal name, with PackML states and unit modes in the standard's words. Returns null for anything that isn't a standard signal.
- **Publish Standard Signal**: Every machine, standard or mapped, lands on mes.standardSignal. On the gateway, publish through the publishMessages mutation.

## Edge 02 - Brownfield Mapper (Machine 3)

- **Machine 3 ControlLogix Tags**: Pick the simsLogixL83e device (EtherNet/IP) from the simulator's package, with Line_State, Line_GoodCount, Line_RejectCount, Line_FaultCode, AlarmCode and HMI_Mode subscribed. Each event carries one tag: its subscription id ends in the tag name, and the value is a string. On the gateway this node listens to one subscription, so the flow has one node per tag, all wired to Set Context. install.py --gateway adds them; a node with none selected never fires.
- **Keep Raw Event**: Keeps the raw tag event so later nodes can read it after the query replaces the payload.
- **Tag The Mapper Uses?**: The package also subscribes tags the standard has no use for, such as Line_Speed, which changes every second. Stop them here: queued for the lock, they crowd out the states and alarms.
- **Good Count?**: The PLC sends a good count every second, and a reject count, state, alarm or mode only when it changes. A good count that can't get the lock is dropped, because the next one carries the total. The others wait longer, because the next one can be minutes away.
- **Lock Machine 3 For State Or Reject**: The same lock as the good counts use, with more retries. If it still can't get the lock it throws an error, so a lost event shows in the logs.
- **Lock Machine 3 For Good Count**: Raw events arrive in bursts; the lock keeps the raw image consistent.
- **Get Machine 3 Edge Record**: Reads the course's EdgeMachine record for Machine 3: it holds the mapper's last image of the PLC. It reads the primary copy, so an event never starts from the image before the one just saved.
- **Keep Edge Record**: Adds the EdgeMachine record to the context as machine.
- **Map To Standard**: State translation, the OEM-to-plant fault table and counter pass-through all happen here, in JSONata.
- **Keep Signals**: Keeps the signals to publish; the next node saves the mapper state.
- **Save Mapper State**: Stores the new PLC image on the EdgeMachine record for the next event.
- **Unlock Machine 3**: Releases the lock as soon as the state is saved.
- **Signals To Publish**: Sends the signals on, or null to stop when this tag changed nothing.
- **Publish Standard Signals**: Publishes each signal as its own message on mes.standardSignal, exactly like a standard machine, through the publishMessages mutation.

## Edge 03 - Checkweigher Mapper (Machine 4)

- **Checkweigher Tags**: One OPC UA subscription per checkweigher tag on the food plant device, named cw01.AcceptCount, cw01.RejectCount and cw01.BeltSpeed. On the gateway this node listens to one subscription, so the flow has one node per tag, all wired to Map To Standard; a node with none selected never fires.
- **Map To Standard**: Counters pass through, and the belt speed becomes a state, in JSONata. Returns null for tags that aren't part of the standard.
- **Publish Standard Signals**: Publishes each signal as its own message on mes.standardSignal, exactly like a standard machine, through the publishMessages mutation.

## Edge 05 - Line Setup Tag Router

- **Gateway Device Events**: One node per Line Setup pool subscription (ids starting ls-), all wired here. install.py --gateway subscribes the pool and adds the nodes; a node with none selected never fires.
- **Line Setup Tag?**: Keeps only subscriptions the Line Setup page made (ids starting ls-) and reads the raw value. Returns null for every other tag.
- **Mapped Here?**: Edge 01 to 03 handle every other tag: the flow stops here for them.
- **Keep Tag**: Keeps the raw tag so later nodes can read it after the query replaces the payload.
- **Get Tag Map**: Reads this tag's EdgeTagMap record: equipment, signal, value map and the last value sent.
- **Map To Standard**: Translates the raw value with the tag map and builds the standard signal. Returns null when the tag isn't mapped (yet).
- **Mapped?**: A tag the Line Setup page subscribed but hasn't mapped yet stops here.
- **Keep Signal**: Keeps the signal and the live-view update.
- **Save Last Value**: Stores the raw value and time on the tag map, for the Line Setup page's live view.
- **Publish Standard Signal**: Publishes the signal on mes.standardSignal, exactly like Edge 01 to 03: System 02 turns it into state, downtime and counts. A state or fault change also goes on mes.lineSetupTag, which the Line Setup page listens to for its live view.
