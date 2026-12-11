---
title: Build the rollup
minutes: 35
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/08-oee/03-rollup.png
shot:
  show: Flow designer for System 01 - OEE Shift Rollup with the schedule windows, the two history queries, the calculation and the upsert.
  highlight: The clip function in the calculation transform.
check: l08.rollup
---
## Steps

1. Create `System 01 - OEE Shift Rollup` (System).
2. Read the shift windows of schedule group `PLANT1` that ended in the last 24 hours.
3. For each workunit and window, query `WorkunitStateHistory` rows that overlap the window and `ProductionHistory`
   rows inside it.
4. In JSONata, clip each stop to the window, split planned from unplanned by the state's category, and calculate the
   four numbers.
5. **Upsert** `OeeShiftResult` with id `<workunit code>-<schedule code>-<shift date>`, so a rerun overwrites.
6. Add comment nodes. Save, deploy, and add an hourly schedule.
7. Run it once by hand. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Data flow | Name | `System 01 - OEE Shift Rollup` |
| Schedule | Name | `mesDevCourseOeeHourly` |

## You should see

**Passed**: "OeeShiftResult has the last shift for M1 to M3, and a second run did not add rows." Compare M2 with your
numbers from the last step.

## If it does not work

- **No completed shift yet**: a fresh application may not have one. Run the flow with a past window, or run the line
  simulator faster: add `--speed 4` to `line-sim`'s command in `simulators/docker-compose.yml` and run
  `docker compose up -d line-sim`.
