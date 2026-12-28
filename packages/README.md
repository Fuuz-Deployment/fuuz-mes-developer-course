# Course packages

The course as installable Fuuz packages. Import a `.fuuz` file from `dist/` on your application's **Installed Packages** page, after MES Core 1.0.12. [GETTING-STARTED.md](../GETTING-STARTED.md) walks through the whole setup.

| Package | Who installs it | What it holds |
| --- | --- | --- |
| [`MES Developer Course Starter@1.5.0.fuuz`](dist/) | Every learner, before Lab 1 | Line 1's plant data on MES Core: shifts, machine states, line, machines M1 to M4, products, scrap and andon reasons, the training roles (Developer, Operator, Supervisor), badge-in employees, and the Course Data screen with a week of `TEST-` sample history (Generate, Add a week, Reset, Remove), and the schedule that gives ended machine states their end time. None of the lab models, flows or screens. [Contents](mes-dev-course-starter/README.md) |
| [`MES Developer Course Solution@1.21.0.fuuz`](dist/) | Instructors, for the finished reference build | The course module, topic, models, flows, screens, routes and schedules, the EdgeMachine rows and the Lab 12c traced order. [Contents](mes-dev-course-solution/README.md) |
| [`MES Developer Course Andon Add-on@1.4.0.fuuz`](dist/) | Instructors, after the solution | The Lab 12 andon call add-on, with a substitute for the Machine Control Panel, and the Lab 12b scrap Pareto. [Contents](mes-dev-course-andon/README.md) |
| [`MES Developer Course Ignition Add-on@1.1.0.fuuz`](dist/) | Optional, after the solution and andon packages | Three flows that connect Line 1 through Ignition and the Fuuz module for Ignition, in place of the course's Edge flows. [Setup](../solution/ignition/README.md), [contents](mes-dev-course-ignition/README.md) |
| [`MES Developer Course Test Data@1.4.0.fuuz`](dist/) | Test and demo applications, last | Test work orders in every status, and a scheduled flow that keeps 7 days of Line 1 states, counts, scrap and andon calls and 14 days of shift OEE current. Never in a learner's application. [Contents](mes-dev-course-test-data/README.md) |

Install them in that order, from **Installed Packages** (**Install From File**, or **Install From URL** with the file's raw GitHub link). Each installation shows its stages and log under Installed Packages. Each folder beside `dist/` is the same package unpacked, laid out like Fuuz's own accelerator repositories: `manifest.json`, `definition.json` (the Package Builder selections), `package-data.json`, and one file per model, flow, screen and data set for reading and diffs.

A `.fuuz` file is a gzip tar of `manifest.json`, `definition.json` and `package-data.json`. Rebuild them all after changing `solution/` or `starter/`:

```bash
python tools/package.py
```

Ids follow Fuuz exports (`<package>_pdv_<version>`, `<package>_pdv_<version>_<Model>`) and the source files, so rebuilding unchanged content gives the same packages. Raise the version in `tools/package.py` when you change a package that people have installed, and the flow and screen version numbers with it: the Fuuz installer refuses a flow whose deployed version is newer than the package's (`NewerFlowVersionError`), and a package can't reinstall the same name and version over a failed attempt. The course and solution packages both hold the Machine Control Panel, so give the course a number neither package has used, and the solution a higher one: the installer refuses a screen version number the application already has. Raise the minor number (1.0.x to 1.1.0), not the patch number: saving a flow by hand in an application, as you do to bind an edge flow to your gateway, makes the next patch version there, and the installer refuses a flow version number that already exists. An update also replaces the edge flows, so bind them to your gateway again afterward, or deploy your own earlier version again from the flow's **Versions** tab. On Fuuz 2026.12, an update over an earlier version stops at the schedule records the application already has (`Cannot query field "maintenanceType"`), after its flows and screens are deployed; check any records the package adds by hand. A first install is not affected. Flow and screen version ids are derived from their content, so they never collide with versions `tools/install.py` created from the same files.

Keep released `.fuuz` files in `dist/` when you add a newer version: Fuuz downloads a package from its original link again to uninstall it.

All three were installed with the platform's package installer (`install` on the `packageManagement` API, the call behind Install From File and Install From URL). In a new, empty 2026.12 application, MES Core 1.0.12 then the starter, solution and add-on, as committed, each completed with no errors or warnings. They also went into an application that already held the course from `tools/install.py`, where the solution and add-on needed copies with their flow and screen version numbers raised. The training roles were installed and checked on their own in both applications.
