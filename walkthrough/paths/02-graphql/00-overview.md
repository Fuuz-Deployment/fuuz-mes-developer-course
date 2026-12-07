---
lab: "2"
number: 2
labTitle: GraphQL for MES
session: 1
day: 1
labMinutes: 60
summary: Answer the questions supervisors ask every shift with saved GraphQL queries on Core's graph, filtered, paged and aggregated on the server.
sims: []
packages: [MES Core]
prereqs: [l01.all]
checkpoint: Saved queries for open orders, a workunit's current state and today's production return data.
title: What you will build
minutes: 3
check: self.read
homework: true
---
Supervisors ask the same three questions every shift: which orders are open, what each machine is doing now, and how
much the line made today. Each is one GraphQL query against Core's graph, which screens, flows, integrations and AI
assistants all share.

You will save three queries in your module:

| Saved query | Answers |
|---|---|
| `mesDevCourseOpenOrders` | Open orders with product and status, newest first |
| `mesDevCourseWorkunitNow` | Each workunit's current state and how long it has been in it |
| `mesDevCourseProductionToday` | Good and scrap quantity per workunit since the start of the shift |

> **From your world.** A named query or stored procedure per screen becomes one generated API. Relations replace
> joins, and filters, paging and aggregates run on the server.
