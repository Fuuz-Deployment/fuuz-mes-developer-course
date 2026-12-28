# Starter data

`seed-data.json` holds Line 1's plant model and master data as **MES Core records**, plus the course's own `EdgeMachine` rows. MES Core (Accelerator Package 1.0.12) must be installed first: every record here goes into a Core model, except `EdgeMachine`.

The keys are in load order:

| Key | Model | What it is |
| --- | --- | --- |
| `ScheduleGroup`, `Schedule`, `ScheduleEvent` | Platform schedules | Plant 1 and its Day, Afternoon and Night shifts (8 h each). Rules are daily, with DTSTART in plant time: the schedule engine reads it in the application's **TimeZone** setting, so 06:00 is `T060000Z` all year. |
| `State`, `StateList`, `StateListState` | MES Core | Line 1's stop reasons as states, grouped by Core's state categories, and the lists each mode allows. The lists reuse Core's own `Running`, `Idle`, `Starved`, `Blocked` and `ChangeOver` states. On `LINE1-PRODUCTION`, `plcCode` holds the plant fault code that selects a state. |
| `Area`, `Workcenter`, `Workunit` | MES Core | Area `PACK`, line `LINE1`, machines `M1` to `M4`. M2 is the constraint. M4, the vendor checkweigher, is only used in the optional Lab 6b. |
| `EdgeMachine` | Course (Lab 1) | Each workunit's edge path and integration profile. M3 and M4 are MAPPED. |
| `Product` | MES Core | Three products. |
| `Process` | MES Core | `Default`, a manufactured process: Core ships only `PURCHASE`, and the release flow needs one to create operations. |
| `ScrapReason`, `AndonReason` | MES Core | Scrap reasons for Lab 12b, and andon reasons with their priority, light color, responders and response target in `customData` for Lab 12. |

Load it with the installer, which upserts by id so a rerun changes nothing:

```bash
python tools/install.py --plant-only   # MES Core records only: the learner setup before Lab 1
python tools/install.py --seed         # everything, including EdgeMachine (needs the course models)
```

Add your own address to `notifyEmails` in each andon reason's `customData` so you receive the Lab 12 notifications.

The seed has no `WorkunitDevice` rows: in Lab 5 you link each standard machine to the Edge Gateway device you created for it with a primary `WorkunitDevice` record.

## Subscriptions

`subscriptions/` holds the API Explorer commands that add the machine tags: `setup-m1.graphql` during setup, then `lab-05.graphql`, `lab-06.graphql` and `lab-06b.graphql`. The Edge flows read a tag's path from its subscription's id. A device's Subscriptions form in Fuuz makes a camel-case id from the name, which those flows can't read, and an id can't be changed later.

## Training roles

`access.json` holds the course's training roles: **MES Course Developer**, **MES Course Operator** and **MES Course Supervisor**, each with a policy group and a policy. `tools/package.py` puts them in the starter package as the five records a Fuuz export carries: `AccessControlPolicy`, `AccessControlPolicyGroup`, the group-policy link (id `<group>.<policy>`), `Role`, and the role-group link (id `<role>.<group>`). [GETTING-STARTED.md](../GETTING-STARTED.md#training-users-and-roles) says what each role can do and which access type goes with it.

## Traceability seed (optional Lab 12c)

`traceability-seed.json` adds one traced order: lot FG-1208-01 of SPARK-12, made by work order `WO-TRACE-1` on Line 1. The keys are in load order. MES Core records come first: the purchased materials as Core products (category MATERIAL), the cap torque and fill level quality specifications, the work order with its operation, dispatch and production history, M2's state history with a 5-minute cap feeder stop, and the lot's quality report with its checks. Then the Lab 12c records: four material lots from three suppliers, the finished lot, and what it consumed.

Load it after the Lab 12c models exist:

```bash
python tools/install.py --traceability --seed
```
