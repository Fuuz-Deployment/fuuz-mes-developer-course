# Fit-gap worksheet: your build vs. MES Core

Fill this in during Lab 11 for **your own plant**, not the course line. The goal is a decision per area, with a reason.

| Area | What you built in the course | MES Core equivalent (models, flows, screens) | Gaps for your plant | Decision: adopt, extend or build | Why |
| --- | --- | --- | --- | --- | --- |
| Plant model | Site, Area, WorkCenter, Shift | | | | |
| Work orders | WorkOrder, list and detail screens, release flow | | | | |
| Production counts | ProductionRecord, Edge 01 and 03 | | | | |
| Machine states and downtime | MachineStateEvent, DowntimeEvent, Document 01 | | | | |
| Reasons | ReasonCode with PLC fault map | | | | |
| OEE | OeeShiftResult, System 01, dashboard | | | | |
| Edge integration | Line standard, normalizer, brownfield mapper | | | | |
| ERP integration | Integration 01 and 02 | | | | |
| Security | Roles from Lab 10 | | | | |

## Questions to answer

1. Which of your requirements does Core cover with no change?
2. Where would extending Core in your own module be cheaper than building?
3. Where is your plant different enough that your own build is the better fit?
4. What would you have to keep in step with Core upgrades if you extended it?
