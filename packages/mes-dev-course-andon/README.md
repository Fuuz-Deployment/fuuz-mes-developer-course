# MES Developer Course Andon Add-on 1.0.0

An andon call add-on for MES Core (Lab 12) and the scrap reason Pareto (Lab 12b): the AndonCall model and andonCallNumber sequence, Core Ext 01 to 03, the Andon Call button widget for the operator station, the Andon board and Scrap Pareto screens with their menu routes. Requires MES Core, the starter package (andon and scrap reasons) and the EdgeMachine model from Lab 1 or the solution package, which the andon light flow reads.

Install `../dist/MES Developer Course Andon Add-on@1.0.0.fuuz` from **Platform > Packages** in your application. See [GETTING-STARTED.md](../../GETTING-STARTED.md) for the order.

| What | Count | Items |
| --- | --- | --- |
| Data models | 1 | AndonCall |
| Data flows | 3 | Core Ext 01 - Andon Call Actions, Core Ext 02 - Andon Light And Notify, Core Ext 03 - Scrap Pareto |
| Screens | 4 | Andon, Andon Call, Andon Request Board, Scrap Pareto |
| ModuleGroup | 1 | MES Developer Course |
| Module | 1 | MES Developer Course Andon |
| Sequence | 1 | Andon Call Number |

Built by `python tools/package.py` from `solution/` and `starter/`; do not edit these files by hand.
