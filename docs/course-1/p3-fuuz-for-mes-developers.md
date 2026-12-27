# P3. Fuuz for MES Developers

**About 45 minutes · Self-paced · Bring the feature you wrote down in P0**

## Start here

Pull out the feature you wrote down in P0. You're going to rebuild it, on paper, in Fuuz terms. By the end of this module you should be able to say which Fuuz building block each part of it becomes, and which part would be easier or harder here.

## What you'll be able to do

- Map the objects you use on Ignition, Sepasoft, Kepware, FactoryTalk and Opcenter onto Fuuz building blocks.
- Recognize where a concept carries over directly and where Fuuz works differently.

## 1. The concept map

| What you know | Where you know it from | In Fuuz | What changes |
| --- | --- | --- | --- |
| Tags and tag providers | Ignition, Kepware, FactoryTalk | Devices and their subscriptions on the Edge Gateway | Signals flow into the application as events, not as a tag database the MES polls |
| UDTs, tag templates | Ignition, Kepware | A line standard applied at the edge, plus a normalizer flow | One standard serves every machine and both OPC UA and MQTT (P7, Lab 5) |
| Perspective or Vision views, FactoryTalk displays | Ignition, FactoryTalk | Screens | Screens bind straight to the GraphQL API and to screen flows |
| Gateway event and timer scripts | Ignition | Data flows: Edge, System, Document, Integration, Screen | Each trigger has its own flow type; flows are visual and logged run by run |
| Named queries, stored procedures | Ignition, SQL-based MES | The generated GraphQL API, plus queries in flows | You don't write the CRUD layer; the data model generates it |
| MES objects: equipment, material, operations | Sepasoft, Opcenter | Data models you own, or accelerators such as MES Core | You can read and extend every model |
| Work order, production and OEE modules | Sepasoft Track and OEE, FactoryTalk ProductionCentre | MES Core, extended with models, flows and screens you build in your own module | Build first, then compare with the accelerator |
| Project export, version control | Ignition, Opcenter | Packages, promoted Build to QA to Production | Packages carry the whole feature |

## 2. Three shifts in thinking

**Events, not polling.** In a SQL-backed MES you often poll a tag or a table and compare it with the last value. In Fuuz the Edge Gateway subscribes to a signal and sends each change as an event, and a flow reacts to it. Data changes in a model can trigger flows too. Screens follow the same rule: they subscribe to a topic and reload when a change arrives, and never query on a timer. You'll design most logic as "when this happens, do that".

**The data model is the API.** When you save a model, Fuuz generates its GraphQL queries and mutations, including relations. Screens, flows, integrations and AI assistants all use the same API, so there is one way in and one set of rules.

**Your module, their module.** When you extend an accelerator, you build in a module of your own and leave the vendor's objects alone. That keeps upgrades safe, and it's what Lab 12 practices.

When you need one of their screens or flows to work differently, you give it an **Application Substitute**: your own copy, which Fuuz opens wherever the original is used. The original stays as it came, so the vendor's package can still be updated, and turning your copy off brings the original back. An update doesn't change your copy, so compare the two after each one. Data models have no substitutes; you add custom fields, or a model of your own related to theirs.

> **From your world.** Sepasoft users will recognize the ISA-95 equipment model in Lab 1. It's MES Core's: you tour its relations, then relate your own models to it, so you work on a real MES from the first lab.

## Try it

Take your P0 feature and fill in this table on paper.

| Part of your feature | What it was built with | Fuuz building block | Easier, harder or the same? |
| --- | --- | --- | --- |
| | | | |

Keep it. In Lab 12 you'll use it to decide where your own plant would adopt, extend or build on MES Core.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- Most of what you know carries over; the names change.
- Think in events, let the data model generate the API, and extend in your own module.
- To change a screen or flow that came in a package, substitute it. Don't edit it.
