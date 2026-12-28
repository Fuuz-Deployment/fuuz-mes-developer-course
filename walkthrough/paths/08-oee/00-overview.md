---
lab: "8"
number: 8
labTitle: OEE per shift
session: 5
day: 5
labMinutes: 90
summary: Write the plant's OEE definition down, in a flow. An hourly rollup reads Core's state and production history per shift window and writes OeeShiftResult, and a dashboard shows today.
sims: [opcua-food-plant]
packages: [MES Core]
prereqs: [l05.all, l01.oeeResult]
checkpoint: OeeShiftResult has a row per workunit for the last completed shift, a rerun overwrites it, and the dashboard shows it.
title: What you will build
minutes: 3
check: self.read
homeworkSteps: [04-dashboard]
---
Ask three people for the OEE of the same line and you get three numbers. You fix that by writing the definition
down, in one flow, following ISO 22400:

| Factor | Definition |
|---|---|
| Availability | run time / planned production time |
| Performance | ideal cycle time x total count / run time |
| Quality | good count / total count |

1. **`System 01 - OEE Shift Rollup`**: hourly, for each workunit and each shift its schedule group just completed, read Core's state
   and production history, clip each state to the shift's available time, and upsert `OeeShiftResult`.
2. **`Screen 02 - OEE Today`** and the **`OeeDashboard`** screen.
