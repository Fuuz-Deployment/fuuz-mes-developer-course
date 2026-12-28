# Load a reference file into your application

These are the reference flows, screens and data models in the formats Fuuz can load. The files in the other `solution/`
folders are the same build for the course's installer and packages, and Fuuz's designers refuse them.

Load a file when you're behind in a lab and want to carry on. Names matter: other flows, screens and
**Check my work** look for them.

## A data model

1. Create its module first if the lab does: `mesDevCourseAndon` for `AndonCall`, `mesDevCourseTrace` for the Lab 12c models.
   `AndonCall` also needs the `andonCallNumber` sequence.
   If you run the file without its module, it stops halfway: create the module, delete the models it left, and run it again.
2. If you started the model by hand, delete it in **Data Models**, because the name must be unique.
3. Open the **API Explorer**, paste the whole `models/<Name>.graphql` file over the sample query and run it. It creates
   the model and deploys it.

For Lab 12c, `LotTraceability.graphql` holds all three models, because they relate to each other and deploy together.

## A flow

1. In **Data Flows**, press **+** and create the flow with the exact name in the lab, and the type below.
2. On the flow's page, open the designer. Choose **File**, **Import**, and pick `flows/<file>.json`.
3. Save, then deploy.

| File | Name | Type |
|---|---|---|
| `mesDevCourseCoreAndonActions.json` | `Core Ext 01 - Andon Call Actions` | Screen |
| `mesDevCourseCoreAndonLight.json` | `Core Ext 02 - Andon Light And Notify` | Document |
| `mesDevCourseCoreScrapPareto.json` | `Core Ext 03 - Scrap Pareto` | System |
| `mesDevCourseDocOrderDownload.json` | `Document 01 - Order Download Handshake` | Document |
| `mesDevCourseEdgeStandardNormalizer.json` | `Edge 01 - Standard Signal Normalizer` | Edge |
| `mesDevCourseEdgeBrownfieldMapper.json` | `Edge 02 - Brownfield Mapper (Machine 3)` | Edge |
| `mesDevCourseEdgeCheckweigherMapper.json` | `Edge 03 - Checkweigher Mapper (Machine 4)` | Edge |
| `mesDevCourseEdgeLineSetupRouter.json` | `Edge 05 - Line Setup Tag Router` | Edge |
| `mesDevCourseIntErpPullOrders.json` | `Integration 01 - ERP Work Order Pull` | Integration |
| `mesDevCourseIntErpPostCompletion.json` | `Integration 02 - ERP Completion Post` | Integration |
| `mesDevCourseScreenReleaseOrders.json` | `Screen 01 - Release Work Orders` | Screen |
| `mesDevCourseScreenOeeToday.json` | `Screen 02 - OEE Today` | System |
| `mesDevCourseScreenBadgeOut.json` | `Screen 03 - Badge Out` | System |
| `mesDevCourseSysOeeShiftRollup.json` | `System 01 - OEE Shift Rollup` | System |
| `mesDevCourseSysStandardSignalHandler.json` | `System 02 - Standard Signal Handler` | System |
| `mesDevCourseSysLineSetup.json` | `System 03 - Line Setup Actions` | System |

Three things don't come with the file:

- **The Andon Calls notification channel.** `Core Ext 02` sends to it: create it as Lab 12 describes, with yourself as a
  recipient.
- **Schedules.** A flow that starts with a Schedule node needs one: create it in **Data Flow Schedules**.
- **Your gateway's subscriptions.** In an Edge flow, copy the Device Subscription node until each subscription has its own
  (13 in Edge 01, 6 in Edge 02, 3 in Edge 03), all wired to the same next node, pick the subscription in each, and assign
  the flow to your gateway, as Lab 5 step 3 describes.

## A screen

1. If you started the screen by hand, delete it in **Screens**.
2. Open a blank designer at `/system/configuration/screenDesigner`. Import doesn't load into a screen that's already open.
3. Choose **File**, **Import**, and pick `screens/<Name>.json`.
4. Save with the name it shows and the module `MES Developer Course` (`MES Developer Course Andon` for Lab 12), then deploy.
5. Close the offer to create a route and create it in **Routes** with the path the lab gives. The offer picks a
   different path, and links between the course's screens would miss it.

Lab 12's substitute for the Machine Control Panel has no file here: only **File**, **Create Substitute** in the designer links a
screen to the one it stands in for.

Each screen calls your flows by the id Fuuz made from the flow's name, such as `screen01ReleaseWorkOrders`. If you gave
a flow another name, select your flow in the screen again.

---

Course maintainers: `python tools/import_files.py` writes these files from the rest of `solution/`. Run it after
changing a flow, screen or model, and `python tools/import_files.py --check` to see whether they are up to date.
