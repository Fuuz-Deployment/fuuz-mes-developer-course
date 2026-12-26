# Flow notes

What each node in these reference flows is for, and what to watch for.

## System 01 - OEE Shift Rollup

- **Hourly At 5 Past**: Configure the schedule as hourly at minute 5.
- **Get Shift Schedules**: Shifts are platform schedules in Plant 1's schedule group; each event holds a daily rule and a duration.
- **Shift Windows That Just Ended**: Turns each daily rule into today's and yesterday's window and keeps the ones that ended in the last hour.
- **Any Windows?**: Most hours no shift has ended: the flow stops here.
- **Keep Windows**: The next query replaces the payload, so the windows go to the context.
- **Get State And Production History**: Reads MES Core's WorkunitStateHistory and ProductionHistory around the windows. States that began before a window are clipped to it.
- **Compute OEE**: Availability, performance and quality per workunit and shift. Students: compare with Core's ProductionRun OEE.
- **Upsert OEE Results**: The id is workunit + shift + date, so reruns overwrite. A row that already exists for that machine, shift and date keeps its own id.
- **Log Results**: One line per run: how many workunit-shift results were written.

## System 02 - Standard Signal Handler

- **Standard Signals**: Fires for every message on mes.standardSignal, from Edge 01, 02 and 03. The message is in value.
- **Keep Signal**: A topic event is { headers, topic, value }: the standard signal itself is value.
- **Signal The MES Uses?**: Heartbeats and order acks arrive every second or so and change nothing here; letting them queue for the lock would crowd out counts and states. A count more than two minutes old is skipped too: counters are totals, so the next fresh count carries every unit, and a queue that fell behind drains in seconds instead of replaying old totals out of order.
- **Good Count?**: A dropped good count costs nothing, because the next one, a second later, carries the total. A reject count is sent only when a unit is rejected, so the next one can be minutes away, and a dropped state, mode or fault is lost for good. So those wait longer for the lock.
- **Lock Machine For Good Count**: One message per machine at a time, so two counts never compute their deltas from the same last value. Equipment can send a new count every second, so a message that finds the machine busy gets two retries and is then dropped; the next count still carries the total. Long retry chains pile up runs waiting on the same machine and stall the whole handler.
- **Lock Machine For State Or Reject**: The same lock as the good counts use, with more retries: a jam's state and fault arrive together, and with two retries one of them was dropped. On a machine with an order, good counts keep the lock busy, and rejects would fall behind: recording one takes Core about two seconds, so 100 retries wait about half a minute. If it still can't get the lock it throws an error, so a lost signal shows in the logs.
- **Try**: Any error goes to the catch branch, which logs it and still releases the lock.
- **Get Edge Machine**: Finds the EdgeMachine record for the signal's edgePath and the MES Core workunit it belongs to.
- **Keep Edge Machine**: Adds the record to the context as machine.
- **Get Loaded Order And State Lists**: Asks MES Core which order is loaded on the workunit (its production setup output) and which states each of its state lists allows.
- **Decide What Happened**: Counter deltas, state translation and fault-to-state lookup, in JSONata. Writes nothing: it only decides.
- **Keep Decision**: The switch and the nodes after it read the decision from the context.
- **Read Record Again**: A run can stall in the flow engine for minutes, longer than the lock lives, and then finish with what it read at the start. Reading the record again just before writing catches that.
- **Still Current?**: Goes on only if nothing changed the record since this run read it, and a count is still under two minutes old. Otherwise a newer message has already done the work, and writing now would put an older counter back.
- **Log Stale Run**: Nothing is written: a later message carries the same totals.
- **Route By Kind**: The first branch whose condition is true runs. Branch conditions read the context, not the payload.
- **Save Counters First**: Stores the new counter values before Core is called, so a count is never handed to Core twice, even when Core's answer is lost or slow.
- **Read Counters Back**: Reads the EdgeMachine record again, from the primary, to prove the save landed before any units go to Core.
- **Did The Save Land?**: Only a saved counter may be handed to Core. If the stored value is not the one just written, the next signal would count the same units again, so this one records nothing and says so.
- **Log Unsaved Counter**: The units in this signal are not recorded; the next signal's delta covers them.
- **Record Production In Core**: Calls MES Core's productionFunctions flow with PRODUCE: Core writes ProductionHistory and updates the loaded order's counts.
- **Did Core Record It?**: The counters are already saved, so a refused count is never sent to Core again. The refusal is logged, then the handler checks why.
- **Log Refused Count**: Core's MESSAGE says why.
- **Keep Core's Message**: The check after the next query reads it.
- **Is The Order Still Loaded?**: A count can arrive while the order is being unloaded: it was loaded when this run looked, and gone when Core recorded the units. Reads the order's setup output again, and the units already kept for this machine.
- **Order Unloaded Meanwhile?**: Keeps the units as made with no order loaded, but only when the order is gone and Core's message starts with Failed to Produce. Core sends those before it writes anything. Any other error can come after the write, so keeping the units would count them twice; the log is the record.
- **Keep Units Without An Order**: Adds the units to the EdgeMachine record's unloaded count, the same place as units made with no order loaded, so none are lost.
- **Change State In Core**: Calls MES Core's workunitFunctions flow with STATE_CHANGE: Core closes the last WorkunitStateHistory and opens a new one.
- **Did Core Accept It?**: Core answers { SUCCESS, MESSAGE }. On a refused state change the edge state is not saved, so the next state message retries it.
- **Log Core Refusal**: Core's MESSAGE says why, for example a state that isn't on the workunit's list.
- **Save Edge State**: Stores the last counter values, state, fault and mode on the EdgeMachine record (and any units counted with no order loaded).
- **Log Handler Error**: Logs the failure with the context, then falls through to the unlock.
- **Unlock Machine**: Releases the lock taken at the start, on every path.

## System 03 - Line Setup Actions

- **Request**: Called with { ACTION, ... }: ADD_LINE, ADD_MACHINE, BROWSE, WIRE, UNWIRE, DELETE_LINE or DELETE_MACHINE.
- **Keep Request**: Keeps the request for the action.
- **Do Action**: Each action in JSONata with $query and $mutate: MES Core records for a new line, executeDeviceFunction to browse, an EdgeTagMap record to wire a pool tag.
- **Respond**: Answers the screen with SUCCESS and MESSAGE.
