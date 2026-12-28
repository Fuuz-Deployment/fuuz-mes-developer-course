# Fit-gap worksheet: MES Core at your plant

Fill this in during Lab 12 for **your own plant**, not the course line. You've now built on MES Core through five sessions: for each area, decide whether you'd adopt Core as it is, extend it in your own module the way you did with andon, or build your own, and say why.

| Area | What the course used | Gaps for your plant | Decision: adopt, extend or build | Why |
| --- | --- | --- | --- | --- |
| Plant model | Core Area, Workcenter, Workunit; shifts as platform schedules | | | |
| Work orders | Core WorkOrder, operations and dispatches; course list, detail and release | | | |
| Production counts | Core ProductionHistory through productionFunctions; Edge 01 and System 02 | | | |
| Machine states and downtime | Core State, StateList (plcCode) and WorkunitStateHistory through workunitFunctions | | | |
| Scrap reasons | Core ScrapReason; Pareto in Lab 12b | | | |
| OEE | Course OeeShiftResult and System 01, from Core histories | | | |
| Edge integration | Line standard, normalizer, brownfield mappers, EdgeMachine | | | |
| ERP integration | Integration 01 and 02 on Core WorkOrder | | | |
| Andon | Course AndonCall on Core AndonReason and WorkunitDevice | | | |
| Security | Roles from Lab 10 | | | |

## Questions to answer

1. Which of your requirements does Core cover with no change?
2. Where would extending Core in your own module be cheaper than building?
3. Where is your plant different enough that your own build is the better fit?
4. Which of Core's screens or flows would you change with a substitute, and who compares it with the original after each upgrade?
5. What else would you have to keep in step with Core upgrades for each extension?
