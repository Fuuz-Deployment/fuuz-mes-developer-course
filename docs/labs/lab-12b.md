# Lab 12b: Stretch: scrap reason Pareto

**Session 6 · 40 min (optional), on your own after the session · GraphQL, JSONata, Screens**

## The situation

Scrap is easy to count and hard to explain. A Pareto shows which reasons matter most, and how much scrap has no reason at all.

**What you'll build:** Show which scrap reasons matter most, and expose how much scrap has no reason at all.

> **From your world.** It's the first chart most continuous improvement teams ask for. Here it's built from the same production history the control panel and the edge write.

## Start by hand

Write the JSONata grouping expression (`$r{ key: $sum(quantity) }`) yourself.

## Build it

1. Build `Core Ext 03 - Scrap Pareto`: query MES Core `ProductionHistory` where `scrap` is true for one `Workcenter` (line) and time range, then group the quantities by `scrapReason.code`.
2. Build the `ScrapPareto` screen: time range and line filter, and a Show button whose transformation calls the flow with `$executeFlow(flowId, { "variables": { from, to, workcenterId } })` and keeps the response in Screen context with `fn.setContextValue`. `$executeFlow` returns the response only from System flows, so make the flow a System flow; a flow action step's post transform receives the button, not the response. Draw the Pareto as SVG from that context (bars per reason, a cumulative-percent line), with tiles for total scrap and the top reason.
3. Discuss: edge-counted scrap arrives through Core's PRODUCE with no reason. What would you change on the line, in the handler or in the control panel to fix that?
4. Stretch further: replace the client-side grouping with a GraphQL aggregation.

## Check your work

**Checkpoint.** Optional: the Pareto draws a bar for each reason operators picked on the control panel, with any scrap counted at the edge shown as Unassigned.

Before you move on, confirm:

- Bars are sorted largest first and the last cumulative percent is 100%.
- Records with no reason count as Unassigned.

## Reflect

- How much of your plant's scrap would land in Unassigned today?

## Stuck?

Compare your work with the reference build:

- `solution/core-extension/flows/mesDevCourseCoreScrapPareto.json`
- `solution/core-extension/screens/ScrapPareto.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseCoreScrapPareto.json` for `Core Ext 03 - Scrap Pareto`
- `solution/import/screens/ScrapPareto.json`

The AI prompt for this lab is in [`prompts/lab-12b.md`](../../prompts/lab-12b.md).
