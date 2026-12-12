# Prompt for Lab 6b: Stretch: a vendor checkweigher

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json`
- `standard/brownfield-gap-checklist.md`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the JSONata mapping expression for the device described below, publishing golden standard signals.

Lab goal: Map the vendor checkweigher onto the standard, inferring its state from what it does report.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- When the belt stops, M4 shows Stopped within seconds.
- Every M4 signal carries the gateway's time.
- A counter reset doesn't produce a negative or huge count.
- Compare it with the reference artifact; differences should be ones you asked for.
