---
lab: "12b"
number: 12.5
optional: true
labTitle: Scrap reason Pareto
day: 3
labMinutes: 40
summary: Show scrap by reason with its cumulative percent from Core's production history, and how much scrap arrived with no reason at all.
sims: []
packages: [MES Core]
prereqs: [l12.all]
checkpoint: The Pareto shows Unassigned scrap next to operator-reported reasons, largest first, ending at 100 percent.
title: What you will build
minutes: 2
check: self.read
---
`Core Ext 03 - Scrap Pareto` groups `ProductionHistory` scrap by `scrapReason.code`, and the `ScrapPareto` screen
draws it. Scrap counted at the edge arrives with no reason, which is the point of the exercise.
