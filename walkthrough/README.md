# Self-paced lab walkthrough

The step-by-step walkthrough of every workshop lab, shown in the **MES Developer Course** app inside each learner's
Fuuz application. The app walks each step with the exact names to use, a link to the right page, a screenshot, and a
**Check my work** button that reads the learner's application and says what passes. The same steps work on your own,
between sessions, or after the workshop.

The lab guides in `docs/labs/` say what each lab is for and how it is assessed. This folder says how to do it, one
step at a time.

| Path | Lab | Session | On your own |
|---|---|---|---|
| `paths/00-get-ready/` | Get your application ready: MES Core, gateway, simulators, course module | Before Session 1 | All of it |
| `paths/01-core-plant-model/` | Lab 1 · Your plant on MES Core | 1 | |
| `paths/02-graphql/` | Lab 2 · GraphQL for MES | 1 | All of it, after Session 1 |
| `paths/03-work-orders/` | Lab 3 · Work orders on Core | 2 | |
| `paths/04-control-panel/` | Lab 4 · The control panel and the line board | 2 | The line board, after Session 2 |
| `paths/05-golden-standard/` | Lab 5 · Golden standard line | 3 | |
| `paths/06-brownfield/` | Lab 6 · Brownfield mapping | 4 | The gap checklist, after Session 3 |
| `paths/06b-checkweigher/` | Lab 6b · A vendor checkweigher (optional) | 4 | All of it, after Session 4 |
| `paths/07-downtime/` | Lab 7 · Downtime the machine reports | 4 | The open-downtime report, after Session 4 |
| `paths/08-oee/` | Lab 8 · OEE per shift | 5 | The dashboard, after Session 5 |
| `paths/09-erp/` | Lab 9 · ERP integration | 5 | All of it, after the Session 5 demo |
| `paths/10-roles/` | Lab 10 · Roles and access | 5 | |
| `paths/12-andon/` | Lab 12 · Extend MES Core and ship it: andon call | 6 | |
| `paths/12b-scrap-pareto/` | Lab 12b · Scrap reason Pareto (optional) | 6 | All of it, after Session 6 |

The workshop runs as six live sessions of about three hours, with work on your own between them. The
schedule is in [`delivery/schedule.md`](../delivery/schedule.md). Each session opens by reviewing the work you did on
your own, so finish it, with **Check my work** passing, before the next session.

## Step files

Each step is one Markdown file, `paths/<nn>-<lab>/<nn>-<step>.md`, with YAML front matter:

| Field | |
|---|---|
| `title`, `minutes` | The step's title and how long it takes |
| `page`, `deepLink`, `routeConfirmed` | The page the step's **Open** button goes to; `routeConfirmed: false` until the path has been opened in an application |
| `screenshot`, `shot` | The screenshot to show (`shots/<lab>/<step>.png`) and what it must show, for whoever captures it |
| `check` | The check **Check my work** runs (`self.read` and other `self.*` checks are confirmed by the learner) |

`00-overview.md` also carries the lab's fields: `lab`, `number`, `labTitle`, `session`, `labMinutes`, `summary`,
`sims`, `packages`, `prereqs` and `checkpoint`. `homework: true` marks a lab done on your own, and `homeworkSteps`
lists the steps of a live lab that you finish on your own. `day` repeats `session` for the app. The workshop decks read
their lab slides from these, so the decks and the app always agree.

Steps use the same sections throughout: what and why in a short paragraph, **Steps**, **Name it exactly** (every name
the learner types), **You should see**, and **If it does not work**.

## Putting changes into the app

The app keeps its own copy of these steps and of the session slides, inside its flows. After changing a step, export
`mesWalkSeed`, `mesWalkSlideSeed`, `mesWalkApi` and `mesWalkCheck` from the application that holds the app, and run
`node tools/walkthrough-app/build.mjs <exported.json> <new.json>`. Keep the export, because it is the way back. Import and
deploy the four flows together, then run the two seed flows. `tools/walkthrough-app/study-guides.mjs` prints the six
session study guides from the same file.

## To confirm on an application

The steps follow the course on MES Core 1.0.12. These are not yet confirmed on a live application:

- **Core page paths** (`/mesCore/...`) and the platform's data model, screen, API Explorer and package pages: every
  step with `routeConfirmed: false`.
- **Core field names** used in queries (`workcenter.workunits`, `constraint`, `scheduleGroup`, `status.code`,
  `workunitStateHistory.endAt`) and the exact Core flow requests.
- **Lab 7's note flow** (`Document 02 - Unplanned Stop Note`) and how it asks for a note: the reference solution
  does not include it yet.
- **Screenshots**: none are captured yet.
