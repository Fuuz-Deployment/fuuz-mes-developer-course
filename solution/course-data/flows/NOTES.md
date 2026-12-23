# Flow notes

What each node in these reference flows is for, and what to watch for.

## Course Data 01 - Sample History

- **Request**: Called by the Course Data screen with { ACTION: load | more | reset | remove }.
- **Set Options**: MES Core history only: learners build OEE results and andon calls in the labs.
- **Get Line 1 And Sample Records**: Line 1's machines and shifts, and every sample row already written.
- **Build Sample History**: A fixed pseudo-random timeline: the same machine and half hour always get the same state, so a run only adds what's missing. Machines someone ran for real in the last 8 hours keep their current state.
- **Keep Summary**: The answer to the screen, before the mutation replaces the payload.
- **Write Sample History**: One request, in order: machines whose sample state goes lose it, sample rows are deleted, ended states get their end time, new ones are created, and machines point at their new current state.
- **Log Summary**: One line per run in Data Flow Logs: the action and what it changed.
- **Respond**: The screen shows the summary.

## Course Data 02 - First Load

- **Every 5 Minutes Until Done**: Configure the schedule as every 5 minutes. The flow turns the schedule off after its first good run.
- **Set Options**: Load mode: add what's missing.
- **Get Line 1 And Sample Records**: Line 1's machines and shifts, and every sample row already written.
- **Build Sample History**: A fixed pseudo-random timeline: the same machine and half hour always get the same state, so a run only adds what's missing. Machines someone ran for real in the last 8 hours keep their current state.
- **Keep Summary**: For the log line at the end.
- **Write Sample History**: One request, in order: machines whose sample state goes lose it, sample rows are deleted, ended states get their end time, new ones are created, and machines point at their new current state.
- **Get My Schedule**: This flow's own schedule.
- **Turn My Schedule Off**: Runs once: Reset and Remove on the Course Data screen take it from here.
- **Log Summary**: One line: what the first load added.

## Course Data 03 - Lab Records

- **Request**: Called by the Course Data screen with { ACTION: status | equipment | traced }.
- **Set Action**: status only reports; equipment and traced load rows.
- **Get Lab Models**: Which of the lab models exist and are deployed.
- **Keep Ready**: One flag per button: its models are all deployed.
- **Load Something?**: Only when asked to load, and only once the lab's models are deployed.
- **Say Why Not**: A status call needs no message; a load before the models exist says what's missing.
- **Equipment?**: Equipment or the traced order.
- **Get Equipment Rows**: Machines that already have a row, whatever its id.
- **Missing Equipment**: Line 1's rows from starter/seed-data.json, minus machines already there.
- **Add Equipment**: Only the missing rows.
- **Get Traced Order Rows**: Every record of the traced order that already exists, by id.
- **Missing Records**: starter/traceability-seed.json, minus records already there.
- **Add Traced Order**: One request, in the file's order, so every relation finds its parent.
- **Log Summary**: One line per load in Data Flow Logs.
- **Respond**: The screen enables its buttons from ready and shows the message.
