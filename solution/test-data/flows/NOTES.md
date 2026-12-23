# Flow notes

What each node in these reference flows is for, and what to watch for.

## Test 01 - Rolling Test History

- **Every 10 Minutes**: Configure the schedule as every 10 minutes. The first run after the package installs loads the whole history; later runs add the last half hour and drop rows older than 7 days.
- **Set Options**: Load mode, with andon calls and OEE results.
- **Get Line 1 And Test Records**: Line 1's machines and shifts, and the ids of test records already written. Test records have ids that start with TEST-.
- **Build Missing History**: A fixed pseudo-random timeline: the same machine and half hour always get the same state, so a run only adds what's missing. Machines someone ran for real in the last 8 hours keep their current state.
- **Anything To Write?**: Most runs have nothing new: the flow stops here.
- **Write Test History**: One request, in order: machines whose sample state goes lose it, sample rows are deleted, ended states get their end time, new ones are created, and machines point at their new current state. Then OEE, andon calls and calls that ended.
- **Log Counts**: One line per run that wrote something.
