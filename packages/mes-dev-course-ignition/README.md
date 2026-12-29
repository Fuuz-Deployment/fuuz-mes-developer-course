# MES Developer Course Ignition Add-on 1.2.0

Optional: connects Line 1 to the course's MES through Ignition and the Fuuz module for Ignition. Ignition 01 turns tag values into the course's standard signals, Ignition 02 writes a loaded order to the machine, and Ignition 03 sets its stack light. Seven screens show Line 1 live from Ignition, and send a speed target and a message back. The MES itself does not change. Ignition 01 installs switched off, so nothing is counted twice: follow [solution/ignition](../../solution/ignition/README.md) to switch Line 1 over. Requires MES Core and the starter, solution and andon packages.

Install `../dist/MES Developer Course Ignition Add-on@1.2.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| Data flows | 7 | Ignition 03 - Andon Light Through Ignition, Ignition 01 - Standard Signals From Ignition, Ignition 04 - Live Line 1 Values, Ignition 02 - Order Download Through Ignition, Ignition 05 - Read Line 1 Once, Ignition 07 - Shift So Far, Ignition 06 - Send To A Machine Screen |
| Screens | 7 | Line 1 Alarms, Line 1 Call For Help, Ignition Connection, Line 1 Overview, Line 1 Machine, Line 1 Shift, Line 1 Work Orders |
| ModuleGroup | 1 | MES Developer Course |
| Module | 1 | MES Developer Course Ignition |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
