# Prompt for Lab 6b: Stretch: more brownfield mapping

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/flows/edge/mesDevCourseEdgeBrownfieldMapper.json`
- `solution/flows/edge/mesDevCourseEdgeCheckweigherMapper.json`
- `simulators/checkweigher_sim.py`
- `standard/brownfield-gap-checklist.md`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the JSONata mapping expression for the device described below, publishing golden standard signals.

Lab goal: Map two more gaps every plant has: alarms packed as bits in a word, and a vendor skid that publishes its own MQTT JSON with no timestamps.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- With two alarm bits set, the higher-priority fault wins.
- Every M4 signal carries the gateway's time, since the vendor payload has none.
- A checkweigher restart doesn't produce a negative or huge count.
- Compare it with the reference artifact; differences should be ones you asked for.
