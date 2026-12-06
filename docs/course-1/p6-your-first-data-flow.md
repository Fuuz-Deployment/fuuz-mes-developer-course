# P6. Your First Data Flow

**About 60 minutes · Self-paced · Hands-on in your application**

## Start here

Every morning at 06:00 the plant manager wants yesterday's lost minutes for Line 1 waiting in the system, without anyone running a report. In Ignition you'd write a gateway timer script. In Fuuz you build a data flow, and every run of it is logged so you can see exactly what it did.

## What you'll be able to do

- Pick the right flow type for a trigger.
- Build a scheduled flow that queries, transforms and saves data.
- Read a flow's logs to find out why it didn't do what you expected.

## 1. Five flow types, one per trigger

| Flow type | Starts when... | In the workshop |
| --- | --- | --- |
| System | A schedule fires, or another flow or API call starts it | OEE rollup every hour (Lab 8) |
| Document | A record in a data model is created, updated or deleted | Open and close downtime when the machine state changes (Lab 7) |
| Integration | An external system or connection is involved | Pull orders from the ERP (Lab 9) |
| Screen | A user acts on a screen | Start an order from the operator station (Lab 4) |
| Edge | A signal arrives at the Edge Gateway | Turn tag changes into counts and states (Labs 5 and 6) |

Pick the type from the trigger. The building blocks inside are mostly the same.

## 2. The shape of almost every flow

Most MES flows follow five steps:

1. **Trigger**: a schedule, a data change, a signal or a button.
2. **Read**: a Query node gets what the decision needs.
3. **Decide and shape**: Transform, If/Else or Script nodes.
4. **Act**: a Mutate node writes records, or a device function writes to a machine.
5. **Record**: a Log node, so the next person can see what happened.

Keep values you need later with **Set Context**, then read them as `$state.context` in any later node.

> **From your world.** A gateway script hides its steps inside code. A Fuuz flow shows them as nodes, and its log shows the payload at each node for each run, which turns "it didn't work" into "the Query node returned nothing".

## 3. Build it

Build a System flow called `practiceDailyLostMinutes` that totals yesterday's stops from your P4 models.

1. Add a **Schedule** trigger. For testing, you'll run it by hand.
2. Add a **Query** node for `practiceStop`, filtered to `startTime` from yesterday's start to today's start. Build the two dates in the node's variables with JSONata.
3. Add a **Transform** node that returns `{ "minutes": $sum(practiceStop.edges.node.durationMinutes), "stops": $count(practiceStop.edges.node) }`.
4. Add a **Log** node that writes `"Lost minutes yesterday: " & minutes`.
5. Save, deploy and run it by hand. Open the run's log and check the payload after each node.
6. Add a schedule in the schedules editor so it runs daily at 06:00 in your plant's time zone.

## 4. When it doesn't work

Open the flow's log first, then walk the nodes in order:

- **The Query node returned no edges.** Check the date window and the time zone of your `startTime` values.
- **The Transform returned nothing.** A missing field gives no result rather than an error. Check the path against the payload in the log.
- **The flow never ran.** Check the flow is deployed and the schedule is enabled.

Use breakpoints in the designer to pause at a node and inspect the payload. In the workshop's debugging clinic you'll add try and catch handling so failures are logged with a clear message instead of silently stopping.

## Try it

1. Create a model `PracticeDailySummary` with `day`, `minutes` and `stops`, and add a Mutate node so each run saves one record.
2. Make the flow skip the Log node when there were no stops, using an If/Else node.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- Choose the flow type from the trigger.
- Trigger, read, decide, act, record.
- The flow log shows every node's payload; read it before changing anything.

**Go deeper:** the data flow chapters of the **Fuuz Application Development** course in this LMS.
