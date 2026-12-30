# P2. Platform Tour

**About 60 minutes · Self-paced · Keep your application open**

## Start here

A new controls engineer joins your team and asks where things live: where the tags are defined, where the screens are, who can change what, and how a change gets from the test system to the plant. You could answer that for your current platform without thinking. By the end of this module you can answer it for Fuuz.

## What you'll be able to do

- Explain how environments, enterprises, instances, applications and the edge fit together.
- Find the places where data models, data flows, screens and devices are built.
- Explain how users, roles and modules decide what each person sees.
- Describe how a change moves from Build to QA to Production.

## 1. Environment, enterprise, instance, application, edge

Fuuz is organized from the top down in five levels.

| Level | What it is | A plant example |
| --- | --- | --- |
| Environment | The top level, one for each stage of an application's life. Each enterprise has its own | Build, QA, Production |
| Enterprise | The whole company on Fuuz | Acme Foods |
| Instance | A single site or factory, or a virtual site for enterprise-level applications | Acme Foods Plant A |
| Application | One running solution, with its own data, models, flows, screens and users | Acme MES |
| Edge | The gateways and devices at the plant | Plant A gateway |

Your training application is one application, and you work in the Build environment. An MES application that serves many sites sits in a virtual site, and each real site is data in that application, not a separate installation. P0c showed why that matters.

## 2. Where things are built

Open your application and find each of these. Click into each one; you don't need to change anything yet.

| You want to... | Go to | You'll use it in |
| --- | --- | --- |
| Define what data the MES stores | Data models | P4, Lab 1 |
| Query or change data directly | The GraphQL explorer | P4, Lab 2 |
| Automate logic on a schedule, an event or a button | Data flows, and their schedules | P6, Labs 4 to 9 |
| Build what operators and supervisors see | Screens | Labs 3, 4 and 8 |
| Connect machines | Device gateways and devices | P7, Labs 5 and 6 |
| Connect business systems | Connections and data mappings | Lab 9 |
| Package and promote work | Packages and installed packages | Lab 12 |

## 3. Modules, menus and roles

Fuuz groups an application's work into **modules**, and modules into **module groups**. A module is the unit you own: in the workshop you build the course MES in a module of your own, and in Lab 12 you extend MES Core in a separate module so that Core stays upgradeable.

What a person sees is decided by **roles**. A role grants access to screens, menus and data through policies. An operator role might see only the operator station; a supervisor role adds work orders, OEE and the andon board. You'll build exactly those roles in Lab 10.

> **From your world.** Ignition projects and their security zones, or FactoryTalk's area-based security, do the same job. The difference is that a Fuuz role covers both the screens and the data API, so a user who can't see a screen also can't query its data around it.

## 4. Build, QA and Production

You build in Build. When a feature is ready, you put it in a **package** and install that package in QA, test it there, then install it in Production. Nobody edits Production by hand. Because packages carry models, flows and screens together, a feature arrives whole or not at all.

## Try it

1. Open your application and write down the names of its environments.
2. Find the data models list and count how many models already exist.
3. Find the roles page and open one role to see what it grants.
4. Find the data flows list and the schedules editor.

## Check your understanding

Take the short quiz. You need 80% to pass.

## Takeaways

- Environment, enterprise, instance, application, edge: one MES application can serve many sites.
- Each kind of work has its own designer: models, flows, screens, devices, connections.
- Roles control screens and data together.
- Changes move by package, from Build to QA to Production.

**Go deeper:** the **Fuuz Platform Foundation Course** and **Fuuz Admin Training** in this LMS.
