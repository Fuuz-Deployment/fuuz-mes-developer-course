# Lab 12b: Stretch: scrap reason Pareto

**Day 3 · 40 min (optional) · GraphQL, JSONata, Screens**

## The situation

Scrap is easy to count and hard to explain. A Pareto shows which reasons matter most, and how much scrap has no reason at all.

**What you'll build:** Show which scrap reasons matter most, and expose how much scrap has no reason at all.

> **From your world.** It's the first chart most continuous improvement teams ask for. Here it's built from the same records the operator station writes.

## Start by hand

Write the JSONata grouping expression (`$r{ key: $sum(scrapCount) }`) yourself.

## Build it

1. Build the `ScrapPareto` screen: time range and line filter, and a Show button whose action queries scrap records and stores the Pareto in screen context.
2. Render the bars with cumulative percent in a Text element.
3. Discuss: edge-counted scrap arrives with no reason. What would you change on the line or the operator station to fix that?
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

- `solution/core-extension/screens/ScrapPareto.json`

The AI prompt for this lab is in [`prompts/lab-12b.md`](../../prompts/lab-12b.md).
