# Prompt for Lab 12c: Optional: Lot traceability

Use with Claude or another LLM after you have done the "by hand" part of the lab. Attach these files from the repo:

- `solution/traceability/data-models/*.json`
- `starter/traceability-seed.json`
- `docs/course-1/examples/trace-finished-lot.graphql`
- `docs/course-1/examples/trace-material-lot.graphql`

Then paste:

```text
You are helping me build part of an MES as a Fuuz app (Fuuz Industrial Operations platform, fuuz.com).
Follow Fuuz conventions exactly as they appear in the attached artifacts: PascalCase model names, camelCase fields,
relation pairs (`xxxId` + `xxx`), GraphQL Connection queries (`edges { node { ... } }`), mutation payload arrays
(`[{ create }]`, `[{ where, update }]`, `[{ where, create, update }]`), and data flow JSON with `nodes[].data.nextNodes`.
If something isn't in the artifacts or you are not sure a property exists, say so instead of inventing it.

Task: Write the traceability query described below against the attached models and MES Core's model names, which I paste below.

Lab goal: Trace a finished lot back to its order, material lots, suppliers, operators, quality checks and machine stops, and a material lot forward to everything it went into, each with one query.

My details (edit these):
- What I have built so far: <describe or paste your JSON>
- What I need now: <the specific model, flow, screen or query>
- Anything that differs from the reference line: <machine names, tags, fields>

Return the complete JSON (or query) in one code block, then a short list of anything I must set by hand in Fuuz
(connections, devices, schedules, roles) and anything you were unsure about.
```

## Check the answer before you import it

- Every one-to-many relation points at an existing `...Id` field on the related model.
- No MES Core model was edited.
- The query has no client-side joins or second query: every hop is a nested relation field.
- The forward trace from L-7781 returns FG-1208-01.
- Compare it with the reference artifact; differences should be ones you asked for.
