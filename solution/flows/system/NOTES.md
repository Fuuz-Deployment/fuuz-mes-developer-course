# Flow notes

What each node in these reference flows is for, and what to watch for.

## System 01 - OEE Shift Rollup

- **Hourly At 5 Past**: Configure the schedule as hourly at minute 5.
- **Get Schedule Groups**: Each workunit has a schedule group, which holds its shifts, breaks and holidays. A group with no shifts means planned 24/7. Also reads the plant's time zone, for the shift date.
- **Shifts That Just Ended**: Asks each schedule group for the shifts that ended in the last hour ($scheduleGroup, getCurrentSchedules) and for the time each one was available (getAvailabilityBetween). A group with no shifts uses MES Core's 24-hour shift.
- **Any Windows?**: Most hours no shift has ended: the flow stops here.
- **Keep Windows**: The next query replaces the payload, so the windows go to the context.
- **Get State And Production History**: Reads MES Core's WorkunitStateHistory and ProductionHistory around the windows, and the state each workunit is in now (currentStateHistory), which may have begun days ago. States that began before a window are clipped to it.
- **Compute OEE**: Available time comes from the schedule group, run time from the state history. Students: compare with Core's ProductionRun OEE.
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
- **End Run Requested**: Called by the control panel's END RUN with { ACTION: END_RUN, workunitId, outputId, keep, force, by, userId }. outputId is the loaded order the operator saw. force ends the run even when the counts are not confirmed.
- **Keep Request**: Every later step reads the request from the context.
- **Find Edge Path**: The lock is named by the machine's edge path, so that comes first.
- **Keep Edge Path**: Named like the lock of the signals: the edge path.
- **Does The Machine Count Here?**: Equipment with no EdgeMachine record is counted by hand, so there is nothing to check.
- **Respond Not Counted Here**: The control panel then ends the run without this check.
- **Lock Machine For End Of Run**: The same lock as the signals use. While it is held no count of this machine can reach Core, and none is lost: counters are totals, so the next signal carries every unit. It outlives the slowest end of run, and it is released as soon as the check is done.
- **Try End Of Run**: Any error is logged, reported to the operator, and still releases the lock.
- **Get Machine, Order And Tags**: The machine's saved counters, the order loaded now, and where its counters are: its subscriptions are named with the standard path.
- **Keep Machine And Order**: canRead is true for a machine whose counters are OPC UA nodes on its primary device. Others end on the counts they sent.
- **Still The Same Order?**: A second press, or another panel, may have ended this order already. Ending whatever is loaded now would take off the wrong one.
- **Order Already Gone**: Nothing is changed.
- **Can The Machine Be Asked?**: Only a machine with readable counters is asked.
- **Try Asking The Machine**: A machine that is offline must not trap the order.
- **Read Final Counters**: Both counters in one request, so they belong to the same moment.
- **Keep Final Counters**: response[0] is the good counter, response[1] the reject counter.
- **No Answer**: The check goes on with the counts already received and says the machine didn't answer.
- **Try Booking**: A new Try, so an error from here on is not taken for a machine that didn't answer.
- **Work Out What Is Not Booked**: Decides only; writes nothing.
- **Keep Plan**: The booking and the comparison read it.
- **Save Final Counters**: Saved before Core is called, so no unit can be booked twice, even when Core's answer is lost.
- **Read Final Counters Back**: Proves the save landed before any units go to Core.
- **Did The Final Save Land?**: If it didn't, nothing is booked and the order stays loaded.
- **Final Save Missing**: The operator can try again.
- **Good Units Left To Book?**: Usually a second or two of production.
- **Book Last Good Units**: One call, never repeated: the comparison below shows whether Core took it.
- **Rejects Left To Book?**: A reject in the last second counts too.
- **Book Last Rejects**: With the machine's usual reject reason, as for any other reject.
- **Read What Core Booked**: Core's totals for this load, and the entries operators made on it since the run total began. Counts from the machine carry no operator name.
- **Compare Made With Booked**: The order may come off only when they agree, or when a person decides so.
- **Keep Result**: Goes back to the control panel and onto the order.
- **May The Order Come Off?**: Yes when the counts agree, or when the operator chose END ANYWAY.
- **Run Still Open?**: Core's run flow starts a run when none is open, so it is called only to stop one.
- **Stop Run In Core**: After the last units are booked, so they belong to the run.
- **Did The Run Stop?**: Core answers { title, severity, message }.
- **Unload Order In Core**: reset puts the rest of the order back in the queue; complete closes it on this machine.
- **Did The Order Come Off?**: Core answers { SUCCESS, MESSAGE }.
- **Core Refused To End**: The order is still loaded; the operator sees Core's message.
- **Order Is Off**: From here on the run has ended, whatever happens to the steps below.
- **Try Finishing Up**: An error here is logged; the run has still ended.
- **Record The End Of Run**: Adds who ended it, when, made, booked and whether the count was confirmed to the order's dispatch record.
- **Machine Answered?**: The order tags are cleared only on a machine that has them and is answering.
- **Clear Order Tags**: Golden standard G8: the MES takes its request back once the order is over.
- **Log Finishing Error**: The order is off; only the record or the tags are missing.
- **Log End Of Run Error**: The operator is told and can try again: counters are saved first, so nothing is booked twice.
- **Keep Error**: The control panel shows it.
- **Unlock After End Of Run**: On every path, before the answer goes out.
- **Respond To Control Panel**: status is MATCH, DIFFERS, NO_ANSWER, GONE or ERROR; ended says whether the order came off.

## System 03 - Line Setup Actions

- **Request**: Called with { ACTION, ... }: ADD_LINE, ADD_MACHINE, BROWSE, WIRE, UNWIRE, DELETE_LINE or DELETE_MACHINE.
- **Keep Request**: Keeps the request for the action.
- **Do Action**: Each action in JSONata with $query and $mutate: MES Core records for a new line, executeDeviceFunction to browse, an EdgeTagMap record to wire a pool tag.
- **Respond**: Answers the screen with SUCCESS and MESSAGE.
