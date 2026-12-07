# Prompt for Lab 7: Downtime from the machine

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/flows/system/mesDevCourseSysStandardSignalHandler.json`
- `starter/seed-data.json`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the JSONata that turns a golden standard STATE signal and fault code into a MES Core STATE_CHANGE request, using the state list described below.

Lab goal: Machine states and fault codes drive MES Core's state history, and operators only add what the machine can't tell them.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- A state that isn't on the workunit's list for its mode falls back to STOPPED instead of being refused.
- A repeated STATE signal with no change doesn't create another history record.
- Compare it with the reference artifact; differences should be ones you asked for.
