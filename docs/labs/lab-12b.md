# Lab 12b: Stretch: scrap reason Pareto

**Session 6 · 40 min (optional), on your own after the session · GraphQL, JSONata, Screens**

## The situation

Scrap is easy to count and hard to explain. A Pareto shows which reasons matter most, and how much scrap has no reason at all.

**What you'll build:** Show which scrap reasons matter most, and expose how much scrap has no reason at all.

> **From your world.** It's the first chart most continuous improvement teams ask for. Here it's built from the same production history MES Core's control panel and the edge write.

## Start by hand

Write the JSONata grouping expression (`$r{ key: $sum(quantity) }`) yourself.

## Build it

1. Build `Core Ext 03 - Scrap Pareto`: query MES Core `ProductionHistory` where `scrap` is true for one `Workcenter` (line) and time range, then group the quantities by `scrapReason.code`.
2. Build the `ScrapPareto` screen: time range and line filter, and a Show button whose action runs the flow in a flow step and, in that step's post transform (which receives the flow's response as `$`), writes the result into a form with `fn.setValue`. `$executeFlow` reaches only backend flows, not Screen flows. Show each reason with its share and the cumulative percent.
3. Discuss: edge-counted scrap arrives through Core's PRODUCE with no reason. What would you change on the line, in the handler or in the control panel to fix that?
4. Stretch further: replace the client-side grouping with a GraphQL aggregation.

## Check your work

**Checkpoint.** Optional: the Pareto shows Unassigned scrap next to operator-reported reasons.

Before you move on, confirm:

- Bars are sorted largest first and the last cumulative percent is 100%.
- Records with no reason count as Unassigned.

## Reflect

- How much of your plant's scrap would land in Unassigned today?

## Stuck?

Compare your work with the reference build, or import it and carry on:

- `solution/core-extension/flows/mesDevCourseCoreScrapPareto.json`
- `solution/core-extension/screens/ScrapPareto.json`

The AI prompt for this lab is in [`prompts/lab-12b.md`](../../prompts/lab-12b.md).
