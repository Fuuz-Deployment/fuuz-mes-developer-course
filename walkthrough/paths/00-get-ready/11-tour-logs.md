---
title: "Tour: the logs"
minutes: 8
page: flowLogs
deepLink: /system/orchestration/dataFlowDeploymentLogs
routeConfirmed: true
screenshot: shots/00-get-ready/11-tour-logs.png
shot:
  show: Data Flow Logs with its filters (dates, Log Type, Data Flow, Node) and today's runs.
  highlight: The Data Flow filter and the Log Type chips.
check: setup.tourLogs
---
When something does not happen, the logs tell you where it stopped. There are four you will use:

| Log | Where | What it shows |
|---|---|---|
| **Data Flow Logs** | Logs, `/system/orchestration/dataFlowDeploymentLogs` | Each flow run's messages per node, by level |
| **App Span Event Logs** | Logs, `/applications/applicationTrace/applicationSpanEventLogs` | Traced screen, flow and gateway events with timings, found by date, trace or a rule you build |
| **Integration Logs** | Logs, `/system/integration/integrationRequestLogs` | Every request made over a connection (Lab 9) |
| **Data Changes** | Data Management, `/system/accessControl/appDataChangeHistory` | Who changed which record, and from what to what |

## Steps

1. Open **Course Data** (`/mesCourseData/courseData`) and press **Reset**. It rebuilds the week of sample history.
2. Click **Open Data Flow Logs**. Pick `Course Data 01 - Sample History` in **Data Flow**, leave every **Log Type**
   on, and search. Open the run you just started (node **Log Summary**):
   its message (the grid's **Short Message**) says what Reset removed and added, and **Context** shows what the flow worked with.
   Clear the Data Flow filter and you also see Error rows from MES Core's **Production Run Functions** (node
   Query History), one per sample count: Core reacts to every new production record and finds no loaded order for
   sample data. They change nothing. Learning which errors matter is half of reading logs.
3. Open **App Span Event Logs** and **Integration Logs** to see where they are. Both start empty: pick a date range
   or build a rule, then search. Integration Logs fill up in Lab 9.
4. Open **Data Changes**. In **Record Type** search for `Setting` and pick it, in **Records** pick `TimeZone`, then
   press search. Select the row: it shows your change, Before empty and After `America/Detroit`, with who made it
   and when.
5. Click **Check my work**.

## You should see

**Passed**: "Course Data 01 ran at ... and logged it."
