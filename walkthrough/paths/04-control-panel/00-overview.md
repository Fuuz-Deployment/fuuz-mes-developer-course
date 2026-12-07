---
lab: "4"
number: 4
labTitle: The operator's control panel
day: 1
labMinutes: 90
summary: Run an order by hand on MES Core's control panel, then add a widget of your own to it, the live edge panel that shows what the machine last said, without changing Core's screen beyond one Screen Widget.
sims: []
packages: [MES Core]
prereqs: [l03.all]
checkpoint: An order loaded, run, scrapped and completed on M2 by hand, and the EdgeMachinePanel widget showing on M2's control panel.
title: What you will build
minutes: 3
check: self.read
---
The operator lives on one screen all shift. In MES Core that is the workunit **control panel**: the loaded order, its
counts, the machine's state and the buttons to start, stop, scrap and complete. You run an order on it by hand first,
so you know exactly what the machines will take over tomorrow.

Then you add one thing Core cannot show, because it lives in your module: a panel with what the machine last said at
the edge. You build it as a widget screen and place it on Core's control panel with a single **Screen Widget**, which
is the only change you make to a Core screen in the whole workshop.

> **From your world.** One HMI screen per line becomes one screen for every workunit, chosen by the id in the URL.
> Logic stays in flows on the server, and the screen shows answers.
