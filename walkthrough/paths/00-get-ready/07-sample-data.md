---
title: Start with sample history, or an empty line
minutes: 3
page: courseData
deepLink: /mesCourseData/courseData
routeConfirmed: true
check: setup.sampleData
---
The Starter package loads a week of sample history for Line 1 the first time it runs: states, counts and scrap on M1
to M4, every record with an id that starts `TEST-`. It gives the line board, OEE and the Pareto something to show
before your own flows are counting. The checks in this walkthrough ignore it, so it never passes a step for you.

## Steps

1. Open **Course Data** (`/mesCourseData/courseData`). It shows how many `TEST-` records you have.
2. Choose how you want to start:
   - **Generate**: a week of sample history, if you have none.
   - **Add a week**: another week, up to 30 days.
   - **Reset**: the last 7 days rebuilt, after you have run the line by hand and want a clean week again.
   - **Remove**: every sample record deleted and M1 to M4 cleared, for an empty line.
3. Confirm when it asks. Each button answers with what it changed.
4. Click **Check my work**.

## You should see

**Passed**: either "Sample history is loaded" or "No sample history: the line starts empty." Both are fine.

## If it does not work

- **Course Data is not in the menu**: install the MES Developer Course Starter package (previous step), and sign in
  with a developer or supervisor role. Operators cannot run it.
