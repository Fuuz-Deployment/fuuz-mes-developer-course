---
lab: "7"
number: 7
labTitle: Downtime the machine reports
session: 4
day: 4
labMinutes: 75
summary: Make every stop name itself. Map PLC fault codes to Core states, ask the operator only for what the machine cannot know, and report the stops still open on the line.
sims: [opcua-food-plant, enip-logix]
packages: [MES Core]
prereqs: [l05.all]
checkpoint: A machine fault opens a stop with the right state from its PLC code, an unplanned stop asks the operator for a note, and the open-downtime report lists it until it ends.
title: What you will build
minutes: 3
check: self.read
homeworkSteps: [05-open-downtime]
---
The machine knows when it stopped and often why. Core keeps every state change in `WorkunitStateHistory`, so a stop
is already a record: it opens when the machine leaves a running state and Core's back-fill gives it an end time
within about a minute. Your job is to make sure the stop is named right and nobody types what the machine already said.

1. **Fault codes to states**: each state on `LINE1-PRODUCTION` carries the PLC code that means it.
2. **`Document 02 - Unplanned Stop Note`**: when an unplanned stop opens, it asks the operator for a note on the
   control panel, and only then.
3. **`mesDevCourseOpenDowntime`**: the stops still open on the line, longest first.

> **From your world.** Downtime typed in at the end of the shift, from a long list, becomes one record per stop, named
> by the machine, with the operator adding only the why.
