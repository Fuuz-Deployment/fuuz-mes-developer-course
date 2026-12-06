# Prompt for Lab 5: Golden standard line

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `standard/line-integration-standard.md`
- `solution/flows/edge/mesDevCourseEdgeStandardNormalizer.json`
- `solution/flows/edge/mesDevCourseEdgeStandardSignalHandler.json`
- `solution/flows/document/mesDevCourseDocOrderDownload.json`
- `simulators/README.md`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the Edge flow described below, using the standard signal envelope from the attached normalizer.

Lab goal: Machines 1 and 2 follow the line standard and feed the MES with no machine-specific logic.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- Only the constraint machine's counts update the work order.
- A counter rollover produces a small positive delta, not a negative one.
- Compare it with the reference artifact; differences should be ones you asked for.
