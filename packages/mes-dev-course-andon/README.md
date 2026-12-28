# MES Developer Course Andon Add-on 1.4.0

An andon call add-on for MES Core (Lab 12) and the scrap reason Pareto (Lab 12b): the AndonCall model and andonCallNumber sequence, the Andon Calls notification channel, Core Ext 01 to 03, the Andon Call button widget for the operator station, a Machine Control Panel with that button in its Andon sheet, and the Andon board and Scrap Pareto screens with their menu routes. The panel is a substitute: every link to the course's Machine Control Panel opens it, and the original stays as it is. Requires the course package (MES Core, the Machine Control Panel, andon and scrap reasons) and the EdgeMachine model from Lab 1 or the solution package, which the andon light flow reads. To get the emails, add yourself as a recipient of the Andon Calls channel after you install it.

Install `../dist/MES Developer Course Andon Add-on@1.4.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| Data models | 1 | AndonCall |
| Data flows | 3 | Core Ext 01 - Andon Call Actions, Core Ext 02 - Andon Light And Notify, Core Ext 03 - Scrap Pareto |
| Screens | 4 | Andon, Andon Call, Machine Control Panel - Andon, Scrap Pareto |
| ModuleGroup | 1 | MES Developer Course |
| Module | 1 | MES Developer Course Andon |
| Sequence | 1 | Andon Call Number |
| NotificationChannel | 1 | Andon Calls |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
