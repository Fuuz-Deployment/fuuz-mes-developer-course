# Prompt for Lab 1: Plant and execution data models

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/data-models/*.json`
- `starter/seed-data.json`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the ModelDefinition for one model at a time, matching the conventions in the attached examples.

Lab goal: Model Line 1 the way ISA-95 sees it, then add the execution records the MES writes.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- The model saves and shows up in the GraphQL explorer.
- Every relation has both an `...Id` field and a relation field.
- Sequence fields are excluded from create and update mutations.
- Compare it with the reference artifact; differences should be ones you asked for.
