# Prompt for Lab 12: Extend MES Core and ship: andon call

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/core-extension/data-models/AndonCall.json`
- `solution/setup/Sequence.json`
- `solution/setup/NotificationChannel.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonActions.json`
- `solution/core-extension/flows/mesDevCourseCoreAndonLight.json`
- `solution/core-extension/screens/AndonCallButton.json`
- `solution/core-extension/screens/AndonBoard.json`
- `docs/labs/fit-gap-worksheet.md`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Adapt the attached andon artifacts to the MES Core model and field names I paste below.

Lab goal: Add a common MES feature on top of MES Core without touching Core's own objects, package it, and decide where else your plant would extend Core.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- No Core model or flow was edited, and neither was the Machine Control Panel: its substitute differs from it in only two places, the added Screen Widget and the hidden tiles.
- A second press of the same call doesn't page twice.
- A workunit with no primary `WorkunitDevice` (M3) still shows calls on the board without trying to write a light.
- The package contains only your module.
- Compare it with the reference artifact; differences should be ones you asked for.
