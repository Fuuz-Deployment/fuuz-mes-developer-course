# Prompt for Lab 4: Running the line on MES Core

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/screens/LineBoard.json`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Generate the screen JSON for the read-only line board described below, using MES Core's models.

Lab goal: Run an order by hand in MES Core's control panel, then build a line board that shows what Core recorded.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- The board only reads: every change goes through Core's control panel or Core's flows.
- Nested columns such as `currentStateHistory.state.name` show values, not blanks.
- Compare it with the reference artifact; differences should be ones you asked for.
