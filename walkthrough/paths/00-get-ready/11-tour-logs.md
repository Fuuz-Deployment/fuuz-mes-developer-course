---
title: "Tour: the logs"
minutes: 8
page: flowLogs
deepLink: /system/orchestration/dataFlowDeploymentLogs
routeConfirmed: true
screenshot: shots/00-get-ready/11-tour-logs.png
shot:
  show: Data Flow Logs with the level filter (Info, Warn, Error, Debug, Fatal) and recent runs.
  highlight: The flow filter and one run's messages.
check: setup.tourLogs
---
When something does not happen, the logs tell you where it stopped. There are four you will use:

| Log | Where | What it shows |
|---|---|---|
| **Data Flow Logs** | Logs, `/system/orchestration/dataFlowDeploymentLogs` | Each flow run's messages per node, by level |
| **App Span Event Logs** | Logs, `/applications/applicationTrace/applicationSpanEventLogs` | Screens, flows and gateway events with timings; filter by screen, flow or gateway |
| **Integration Logs** | Logs, `/system/integration/integrationRequestLogs` | Every request made over a connection (Lab 9) |
| **Data Changes** | Data Management, `/system/accessControl/appDataChangeHistory` | Who changed which record, and from what to what |

## Steps

1. Open **Course Data** (`/mesCourseData/courseData`) and press **Reset**. It rebuilds the week of sample history.
2. Click **Open Data Flow Logs**, filter on the flow `Course Data 01 - Sample History`, and open the run you just
   started. Read its messages.
3. Open **App Span Event Logs** and find the same run by its flow.
4. Open **Data Changes**, pick the record type **Setting**, and find your own change to **Time Zone**.
5. Click **Check my work**.

## You should see

**Passed**: "Course Data 01 ran at ... and logged it."
