# Prompt for Lab 6: Brownfield mapping

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json`
- `standard/brownfield-gap-checklist.md`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the JSONata mapping expression that turns the legacy signals below into golden standard signals.

Lab goal: Machine 3 has none of the standard. Map it at the edge so the MES can't tell the difference.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- Right after a deploy, M3 shows no state until `Line_State` reports, rather than a made-up STOPPED.
- An e-stop shows as ABORTED, and a jam or major fault as HELD, whatever Line.State says, and warnings like label low don't stop the clock.
- No change was needed in System 02 or any MES flow.
- Compare it with the reference artifact; differences should be ones you asked for.
