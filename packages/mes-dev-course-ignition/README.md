# MES Developer Course Ignition Add-on 1.1.0

Optional: connects Line 1 to the course's MES through Ignition and the Fuuz module for Ignition. Ignition 01 turns tag values into the course's standard signals, Ignition 02 writes a loaded order to the machine, and Ignition 03 sets its stack light. The MES itself does not change. Ignition 01 installs switched off, so nothing is counted twice: follow [solution/ignition](../../solution/ignition/README.md) to switch Line 1 over. Requires MES Core and the starter, solution and andon packages.

Install `../dist/MES Developer Course Ignition Add-on@1.1.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| Data flows | 3 | Ignition 03 - Andon Light Through Ignition, Ignition 01 - Standard Signals From Ignition, Ignition 02 - Order Download Through Ignition |
| ModuleGroup | 1 | MES Developer Course |
| Module | 1 | MES Developer Course Ignition |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
