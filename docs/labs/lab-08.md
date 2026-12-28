# Lab 8: OEE rollup and dashboard

**Session 5 · 90 min: live, then the dashboard on your own · System flows, Aggregations, Screens**

## The situation

OEE is only useful if everyone trusts the number. That means it's calculated one way, in one place, with rules anyone can read.

**What you'll build:** OEE per machine per shift, computed the same way every time from MES Core's histories.

> **From your world.** You've probably seen OEE calculated in several places and several ways. Here the rules live in one flow, and the results are records you can query like any other.

## Start by hand

Compute availability, performance and quality for one shift with a calculator from Core's state and production history, then compare with the flow.

## Build it

1. Build `System 01 - OEE Shift Rollup` on an hourly schedule: get availability from each workunit's schedule group, then how that time was used from its state history. In a JSONata step, `$scheduleGroup(id).getCurrentSchedules(from, to, { "inclusive": true })` returns the shifts and `$scheduleGroup(id).getAvailabilityBetween(from, to)` returns the time the machine was meant to run, with breaks and holidays taken out. A schedule group with no shifts means planned 24/7: use MES Core's `default` group for it, whose one shift runs around the clock. Fuuz joins the back-to-back days of that shift into one long range, so cut it into days, one result each. Keep the shifts that just ended, read `workunitStateHistory` and `productionHistory` for them, and compute OEE by state category. A machine can stay in one state for days, so also read each workunit's `currentStateHistory`, and history rows that ended after the shift began, however long ago they started. Look back a day, not an hour, so the first run has shifts to work out: the reference flow looks back 65 minutes until you set `$lookbackMinutes` to `1440`.
2. Upsert results with a deterministic id so reruns overwrite. Only one result per machine, shift and date is allowed, and one refused row stops the whole save: if a row already exists under another id, such as your practice row from Lab 2, update that one.
3. Build `OeeDashboard`: OEE, availability, performance and quality as ring gauges, a 14-day trend against the 85% world-class line, and a filterable results table. Performance over 100% means the ideal cycle time or a count is wrong: save it as 100% so it can't lift OEE, and show the real figure in a **Check** column so someone fixes the cause. The gauges come from `Screen 02 - OEE Today`, a System flow: the Refresh button's transformation calls `$executeFlow("screen02OeeToday", { "variables": {} })` (the id Fuuz gave your flow, shown on its Details tab), which returns the flow's response, reads the trend with `$query`, and keeps both in Screen context with `fn.setContextValue`. The gauges and the trend are SVG drawn by a JSONata style transform on a container, so they redraw whenever that context changes. The page load presses the button. Build these on the `Native` tab of a Tabs element; a `Dashboard` tab can draw the same figures in HTML, like the line board's (stretch).

## Check your work

**Checkpoint.** CP8: the dashboard shows OEE for the last completed shift.

Before you move on, confirm:

- Available time comes from the workunit's own schedule group: breaks, holidays and days with no shift don't count.
- A schedule group with no shifts means planned 24/7, and every hour counts.
- Planned downtime reduces planned production time, not availability.
- A state that began before the shift is clipped to the shift window.
- A machine that stayed in one state for the whole shift gets that state's time, however long ago it began.

## Reflect

- Where did your hand calculation differ from the flow, and which one was right?
- Which OEE rules would your plant argue about, such as planned downtime or ideal cycle time?

## Stuck?

Compare your work with the reference build:

- `solution/flows/system/mesDevCourseSysOeeShiftRollup.json`
- `solution/screens/OeeDashboard.json`

To carry on from the reference build instead, load these files. The ones above don't import: [how to load them](../../solution/import/README.md) takes a minute per file.

- `solution/import/flows/mesDevCourseSysOeeShiftRollup.json` for `System 01 - OEE Shift Rollup`
- `solution/import/screens/OeeDashboard.json`

The AI prompt for this lab is in [`prompts/lab-08.md`](../../prompts/lab-08.md).
