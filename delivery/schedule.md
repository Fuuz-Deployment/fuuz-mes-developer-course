# Workshop schedule: six sessions

The Fuuz Certified MES Developer workshop runs as six live sessions of about three hours, with work on your
own between them. Live time goes to what is better with an instructor and the whole cohort on the same line: new
ideas, the Edge Gateway, mapping a machine that was never set up for an MES, and shipping an add-on. Work you can do
well alone, with the walkthrough and **Check my work**, happens between sessions.

| | Live | On your own |
| --- | --- | --- |
| Time | About 18 hours, in six sessions | About 3 hours 30 minutes between sessions, plus the capstone |
| Where | Remote video call, or the lab at Fuuz HQ | Your own training application, with the MES Developer Course app |

Every session after the first opens with 30 minutes on the work you did on your own: your instructor checks it, and
anyone who got stuck gets help before the session moves on. Come with **Check my work** passing, or with the step
where you got stuck, and with a question or two from the lab's "Think about it" list. Most sessions also end with an
open help block before the wrap-up, so nobody leaves with a lab half working.

When you finish the work on your own, tick the **homework check-in** at the end of that session's chapter in the LMS
workshop course, at least two hours before the next session. It's a short checklist of what your build now does, and
it's how your instructor knows you're ready.

## Before Session 1

Finish Course 1, including P7 and the P8 pre-workshop checkpoint, and work through **Get your application ready** in
the MES Developer Course app (about 45 minutes). Session 1 starts with a short environment check, not with installs.

## Session 1: Your plant on MES Core

| Clock | What |
| --- | --- |
| 0:00 | Welcome, the lab line, environment check |
| 0:45 | MES Core is your foundation: how an application is organized, and how you extend Core without editing it |
| 1:00 | **Lab 1** · Your plant on MES Core (break inside) |
| 2:25 | GraphQL on Core's graph: the first query of Lab 2, together |
| 2:40 | Open help: finish Lab 1, questions |
| 2:50 | Wrap-up and what to do before Session 2 |

**On your own before Session 2 (about 60 minutes):** Lab 2, GraphQL for MES.

## Session 2: Orders and the control panel

| Clock | What |
| --- | --- |
| 0:00 | Your Lab 2 queries: checked, and help for anyone stuck |
| 0:30 | **Lab 3** · Work orders on Core (break inside) |
| 1:55 | **Lab 4** · Run an order by hand on the control panel |
| 2:25 | The line board: what you'll build |
| 2:35 | Open help: finish Labs 3 and 4, questions |
| 2:50 | Wrap-up and what to do before Session 3 |

**On your own before Session 3 (about 50 minutes):** the line board, the second half of Lab 4. Start the simulators
and check your gateway is online before Session 3.

## Session 3: Connect the line

| Clock | What |
| --- | --- |
| 0:00 | Your line boards: checked, and help for anyone stuck |
| 0:30 | The Edge Gateway and the line standard, G1 to G10 |
| 1:05 | **Lab 5** · Golden standard line (break inside) |
| 2:30 | Meet Machine 3: a ControlLogix programmed for its HMI |
| 2:40 | Open help: finish Lab 5, questions |
| 2:50 | Wrap-up and what to do before Session 4 |

**On your own before Session 4 (about 15 minutes):** score M3 on the brownfield gap checklist, the first step of
Lab 6.

## Session 4: Brownfield and downtime

| Clock | What |
| --- | --- |
| 0:00 | Your gap checklist scores: checked and compared |
| 0:30 | **Lab 6** · Brownfield mapping (break inside) |
| 1:40 | **Lab 7** · Downtime the machine reports |
| 2:35 | Debugging clinic: find it in the log, on the problems you hit today |
| 2:50 | Wrap-up and what to do before Session 5 |

**On your own before Session 5 (about 15 minutes):** the open-downtime report, the last build step of Lab 7.
Optional: Lab 6b, a vendor checkweigher with its own tags (45 minutes).

## Session 5: OEE and the business

| Clock | What |
| --- | --- |
| 0:00 | Your open-downtime reports: checked, and help for anyone stuck |
| 0:30 | **Lab 8** · OEE per shift: the definition by hand, then the rollup flow (break inside) |
| 1:30 | **Lab 9** · ERP integration: the connection and the mapping, demonstrated |
| 1:50 | **Lab 10** · Roles and access |
| 2:35 | Open help: finish Labs 8 and 10, questions |
| 2:50 | Wrap-up and what to do before Session 6 |

**On your own before Session 6 (about 65 minutes):** the OEE dashboard, the last step of Lab 8 (25 minutes), and
Lab 9, pulling orders from the SAP S/4HANA simulator and posting confirmations back (40 minutes).

## Session 6: Extend MES Core and ship

| Clock | What |
| --- | --- |
| 0:00 | Your ERP sync and OEE dashboard: checked, and help for anyone stuck |
| 0:30 | **Lab 12** · Extend MES Core and ship it: the fit-gap, then the andon call add-on (break inside) |
| 1:55 | Capstone kickoff: the rules, your brief, your plan |
| 2:35 | Looking back: what you built, and what you'd take to your plant |
| 2:50 | Questions and next steps |

## After Session 6: the capstone

You build your capstone brief on your own within three business days of Session 6. Plan on about 2 hours 15 minutes
of building; the brief is sized for that. Then you book a 20-minute demo with your grader by video call: ten minutes
showing it working and walking through your design, then questions. The capstone, the rubric and the other
certification gates are described in Course 1, P0.

## Optional labs

| Lab | When |
| --- | --- |
| 6b · A vendor checkweigher | After Session 4 |
| 12b · Scrap reason Pareto | After Session 6 |
| 12c · Lot traceability | Any time after Lab 2 |

Optional labs don't count toward certification. They're there for when you want more.

## A good rhythm

- **Two or three sessions a week.** A day between sessions gives you time for the work on your own without losing the
  thread. Three a week, such as Monday, Wednesday and Friday, finishes the sessions in two weeks, well inside your
  30-day training application.
- **Block an hour after each session.** The work on your own is easiest while the session is fresh.
- **Stuck on the work on your own?** Post the step and what you see in the cohort channel, or come to the drop-in
  half hour before the next session if your instructor runs one.
- **Keep the simulators running** from Session 3 to Session 6, or start them in Kojo before each session. The gateway needs Docker running. On macOS and Linux, add the ControlLogix
  addresses again if the computer restarted.
