---
lab: "4"
number: 4
labTitle: The control panel and the line board
session: 2
day: 2
labMinutes: 90
summary: Run an order by hand on the control panel, then build the line board, a read-only screen of your own that shows every machine's state, the orders loaded on them and what the edge counted.
sims: []
packages: [MES Core]
prereqs: [l03.all]
checkpoint: An order loaded, run, scrapped and completed on M2 by hand, and the line board showing LINE1 at /mesDevCourse/line/LINE1.
title: What you will build
minutes: 3
check: self.read
homeworkSteps: [03-line-board]
---
The operator lives on one screen all shift. The course installs it on MES Core's flows as the **Machine Control Panel**: a status band, the loaded order and its
counts, and five big buttons that change with the machine's state: start, stop, scrap, call help and end the run. You run an order on it by hand first,
so you know exactly what the machines will take over in Session 3.

Then you build the screen a supervisor keeps open: the **line board**. It reads Core's records and your own
`EdgeMachine` rows for one line and changes nothing, so operators keep running orders from the control panel.

> **From your world.** One HMI screen per line becomes one screen for every line, chosen by the line in the URL.
> The screen reads the graph, and every table on it updates live.
