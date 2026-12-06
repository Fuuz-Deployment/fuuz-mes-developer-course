# P0b. MES and the Industrial Stack

**About 45 minutes · Self-paced · Take it after P0**

## Start here

It's 09:40 on a Tuesday. The capper on Line 1 has been throwing rejects for half an hour. Quality wants to know why, and whether product already on the dock is affected.

You know where you'd look first. Before you read on, write down which systems at your plant you would open, and which one could actually answer the question.

Keep your answer. You'll come back to it in section 3.

## What you'll be able to do

- Place SCADA, historian, MES and ERP in the ISA-95 stack, and show where Fuuz and the Fuuz Edge Gateway fit.
- Tell the systems apart by the time each one cares about and the question each one answers.
- Show how an MES turns process facts into answers about jobs, products and lots.
- Explain why an MES and SCADA work best on separate platforms, and how they work together.

## 1. Five levels, two worlds

ISA-95 stacks a plant in five levels. Each level has its own job, owners and rhythm.

![Where Fuuz sits in the industrial stack](images/industrial-stack.svg)

| Level | Job | Typical systems | Rhythm |
| --- | --- | --- | --- |
| 4 | Plan the business | ERP, supply chain planning, PLM | Months, weeks, days |
| 3 | Run manufacturing operations | MES: work orders, tracking, downtime, OEE, quality, genealogy | Shifts, hours, minutes |
| 2 | Supervise and steer the process | SCADA, HMI, alarming, historian | Seconds |
| 1 | Control the machine | PLCs, drives, safety controllers | Milliseconds |
| 0 | Make the product | Sensors, actuators, the machines themselves | Continuous |

Levels 0 to 2 are operations technology (OT). Levels 3 and 4 are information technology (IT). Between Level 2 and Level 3 runs the OT/IT divide, with different networks, owners and rules for change on each side.

Fuuz spans that divide. The **Fuuz Edge Gateway** runs in the plant, next to SCADA. It subscribes to machine signals over OPC UA and MQTT and can write context, such as the running order, back to the line. The **Fuuz application** holds the MES itself at Level 3: data models, flows, screens and accelerators such as MES Core. Integration flows connect it up to ERP.

> **From your world.** Place the tools you use today on the stack. Ignition, FactoryTalk View and WinCC sit at Level 2. Kepware connects Levels 1 and 2. Sepasoft, Opcenter and FactoryTalk ProductionCentre do Level 3 work. SAP and Oracle live at Level 4. Which of your systems cross a level? That's usually where the integration pain lives.

## 2. Ask what time it is

The fastest way to tell these systems apart is to ask what time each one is thinking about.

![Each system lives in a different time horizon](images/time-horizons.svg)

| System | The question it answers | Its time | Its data |
| --- | --- | --- | --- |
| **SCADA** | What is happening right this second? | Now | Live values, alarms, a short trend |
| **Historian** | What exactly happened? | The past, at full resolution | The facts: every value with a timestamp |
| **MES** | What happened and why, and what needs to happen next? | The recent past and the near future | Records tied to a job: orders, counts, downtime reasons, lots, people, checks |
| **ERP** | What did we promise, make, buy and spend? | Days to months | Orders, inventory, cost, plans |

The MES is the only system that looks both ways. It records the past as events tied to a job, and it directs what happens next: the next order, the next setup, the next quality check, who answers an andon call.

## 3. Answer the 09:40 question

Here is that Tuesday morning, system by system.

![The MES adds context to historian and SCADA facts](images/mes-context.svg)

- **The historian** has the facts: the rate dropped to zero for 22 minutes at 08:00, and rejects climbed from 09:10 to 09:40.
- **SCADA** saw it live: a `CHANGEOVER` state at 08:00 and a reject gate alarm at 09:12.
- **The MES** has the context: 08:00 to 08:22 was a planned changeover to WO-1043, a new cap lot (L-7781) was loaded at 09:05, and the rejects came only from that order and that lot.

Only the MES can answer "why". It can also act: hold the lot, open a quality check and notify the supplier.

Look back at your answer from the start. If you named a historian or a SCADA screen, you'd have found out *that* the rejects happened. If you named a spreadsheet, a logbook or a call to the line lead, that was you supplying the context by hand. That's the job an MES does for you.

The answer came from links between records in four domains: production (the order), materials (the lot), quality (the rejects) and people (the crew). P0c shows how Fuuz stores and follows those links.

## 4. One platform, two jobs?

Many of you have built MES functions on a SCADA platform such as Ignition, and some of you run Sepasoft MES modules on an Ignition gateway. They're capable tools, and plenty of plants run real MES work that way. So the question isn't whether you *can* build an MES on SCADA. It's what each platform was designed to protect.

### The bedside monitor and the patient chart

A hospital runs on two very different systems.

The **bedside monitor** shows heart rate, oxygen and blood pressure right now, and alarms within seconds. It's simple, stable and always on. Nobody installs an app on it during surgery. Its recorded readings are the facts of what happened.

The **patient chart** knows who the patient is, the diagnosis, which medication went in at 09:05, and so why the heart rate changed at 09:10. It holds the plan for the next shift. It follows the patient from the ER to surgery to recovery, and the pharmacy, the lab and billing all read and write it.

Could a hospital keep charts on the monitor? It has a screen, storage and a network port. No hospital does. That isn't because monitors are bad. The monitor is too important to load with a job it wasn't built for. And the chart needs things a monitor was never meant to give: it travels with the patient, many departments use it, it changes whenever the plan changes, and it's kept for years.

Your SCADA is the monitor. Your historian is the monitor's recorded readings. Your MES is the chart.

### What each platform protects

| | SCADA platform | MES platform |
| --- | --- | --- |
| **Built around** | The tag: a live value at a point in the process | The record: an order, a lot or an event, linked to many others |
| **Follows** | The machine | The product and the job, across machines, lines and sites |
| **Changes** | Rarely, in planned windows | Often, as products, processes, customers and reports change |
| **Must never** | Lose sight of the process | Lose a record or break traceability |
| **Used by** | Operators and controls engineers | Operators, supervisors, quality, planning, maintenance, finance and ERP |
| **Lives in** | The control zone, kept as closed as possible | The operations zone, connected to business systems and the cloud |

Put both jobs on one platform and they start to trade against each other:

- **Change risk.** A new report or ERP field becomes a change to the system operators rely on to see the process. Either MES work waits for SCADA change windows, or SCADA inherits the MES's pace of change.
- **Shared load.** A month-end genealogy query or a retrying ERP sync competes with HMI screens and alarms on the same gateway.
- **Modeling effort.** Tags model equipment well and orders, lots and genealogy poorly. You end up building a database application inside a SCADA project, with your own schema, validation and audit trail.
- **Security.** An MES talks to ERP, quality systems, suppliers and the cloud. Opening those paths on a control-zone platform widens exactly what ISA/IEC 62443 zoning tries to keep narrow.
- **Reach.** SCADA is sized for one site. An MES often needs one model across many lines and sites, used by people who never stand at the line.

### Better together

Keep SCADA doing what it does best: showing operators the process and alarming in seconds. Let the MES listen to the same machine signals, through the Fuuz Edge Gateway or from what SCADA already publishes, and do the work about jobs, products and people. Each platform then changes at its own pace, and neither puts the other at risk.

That's the architecture you'll build in the workshop for one packaging line.

> **Reflect.** Think of the last MES change you made on a SCADA platform: a new screen, report or field. What change control did it go through, and who had to sign off? Would it have been easier or harder on a separate platform?

## Key takeaways

- ISA-95 Levels 0 to 2 are OT, and Levels 3 and 4 are IT. Fuuz spans the divide, with the Edge Gateway in the plant and the MES in a Fuuz application.
- SCADA is *now*. The historian is *what happened*. The MES is *what happened and why, and what's next*. ERP is *the plan and the money*.
- Context (the job, product, lot, crew and reason) turns a process fact into an answer, and the MES is where context lives.
- SCADA and MES protect different things. Run them on separate platforms that share the same signals.

## Check your understanding

1. A quality engineer asks, "Which work orders used cap lot L-7781, and what was their reject rate?" Which system answers, and why can't the others?
2. Rank ERP, SCADA and MES from the shortest time horizon to the longest.
3. Your historian shows a temperature excursion at 14:32. Name three things the MES can tell you about that moment.
4. Your plant manager wants the new OEE dashboard added to the SCADA project "since it's already there". Name two concerns you'd raise, other than performance.
5. A colleague says the historian is the MES's data. Use the hospital analogy to explain the difference.

<details>
<summary>Suggested answers</summary>

1. The MES. It records which orders consumed which lots and ties rejects to each order. The historian has the reject counts but not the orders or lots. SCADA shows only the present.
2. SCADA, MES, ERP.
3. Any three of: the work order, the product, the material lot, the crew, the recipe or setup, whether the line was in a planned state such as changeover, and the downtime or quality reason.
4. Any two of: change control on an operator-critical system, a different data model (records, not tags), users outside the control room, security zoning, and reach across lines and sites.
5. The historian is the monitor's recorded readings: every value, with no explanation. The MES is the chart: it knows the patient, the treatment and the plan, so it can explain the readings.

</details>

## Glossary

| Term | Meaning |
| --- | --- |
| ISA-95 | The international standard for integrating enterprise and control systems. It defines Levels 0 to 4 and the operations functions at Level 3. |
| SCADA | Supervisory control and data acquisition: live process visibility, control and alarming. |
| Historian | A time-series store of process values with timestamps. |
| MES | Manufacturing execution system: runs and records production at Level 3. Also called MOM (manufacturing operations management). |
| ERP | Enterprise resource planning: business planning, inventory and finance at Level 4. |
| Context | The job, product, lot, crew and reason that explain a process value. |
| Fuuz Edge Gateway | The Fuuz component in the plant that connects to equipment and moves data between the line and Fuuz. |

## Go deeper

- [ISA-95 (IEC 62264), Enterprise-Control System Integration](https://www.isa.org/standards-and-publications/isa-standards/isa-95-standard)
- [ISA/IEC 62443, security for industrial automation and control systems](https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards)
- The line integration standard you'll use in the workshop: [`standard/line-integration-standard.md`](../../standard/line-integration-standard.md)
