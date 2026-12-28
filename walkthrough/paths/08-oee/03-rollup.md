---
title: Build the rollup
minutes: 35
page: dataFlows
deepLink: /system/orchestration/dataFlows
routeConfirmed: true
screenshot: shots/08-oee/03-rollup.png
shot:
  show: Flow designer for System 01 - OEE Shift Rollup with the schedule groups, the two history queries, the calculation and the upsert.
  highlight: The clip function in the calculation transform.
check: l08.rollup
---
## Steps

1. Create `System 01 - OEE Shift Rollup` (System).
2. Read each workunit's `scheduleGroupId`. In a JSONata **Transform**, ask each schedule group for its shifts that ended in
   the last 24 hours, with `$scheduleGroup(id).getCurrentSchedules(from, to, { "inclusive": true })`, then for the time
   each shift was available, with `$scheduleGroup(id).getAvailabilityBetween(from, to)`. Breaks and holidays are already
   taken out. A group with no shifts means planned 24/7: use MES Core's `default` group for it, whose one shift runs
   around the clock. Fuuz joins the back-to-back days of that shift into one long range, so cut it into days.
3. For each workunit and window, query `WorkunitStateHistory` rows that overlap the window and `ProductionHistory`
   rows inside it.
4. Clip each state to the shift's available time, split planned from unplanned by the state's category, and calculate the
   four numbers.
5. Upsert `OeeShiftResult` with a **Mutate** node (`upsertOeeShiftResult`), id `<workunit>_<schedule>_<shift date>`, so a rerun overwrites.
6. Add comment nodes. Save and deploy. In **Data Flow Schedules** (`/system/orchestration/dataFlowSchedulesEditor`), add
   the schedule in **Name it exactly** for this flow, then press its magnifier and add a frequency of type **Cron**,
   `5 * * * *` (five past every hour).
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

- **You loaded the reference flow and no rows appear**: it looks back only 65 minutes. In the shift step, set
  `$lookbackMinutes` to `1440` (a day), then save and deploy.
- **No completed shift yet**: a fresh application may not have one. Run the flow with a past window, or press
  **Generate** on Course Data for a week of sample shifts.
