# Prompt for Lab 11: Accelerator comparison

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `docs/labs/fit-gap-worksheet.md`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Compare the attached course model with the MES Core model list I paste below.

Lab goal: Decide, for your own plant, where Fuuz MES Core saves you time and where your own build fits better.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- Each row has a decision and a reason tied to your plant.
- Compare it with the reference artifact; differences should be ones you asked for.
