# Prompt for Lab 8: OEE rollup and dashboard

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/flows/system/mesDevCourseSysOeeShiftRollup.json`
- `solution/screens/OeeDashboard.json`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the OEE calculation described below.

Lab goal: OEE per machine per shift, computed the same way every time from MES Core's histories.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- Available time comes from the workunit's own schedule group: breaks, holidays and days with no shift don't count.
- A schedule group with no shifts means planned 24/7, and every hour counts.
- Planned downtime reduces planned production time, not availability.
- A state that began before the shift is clipped to the shift window.
- A machine that stayed in one state for the whole shift gets that state's time, however long ago it began.
- Compare it with the reference artifact; differences should be ones you asked for.
