# P0c. Connected Data, From One Line to the Enterprise

**About 45 minutes · Self-paced · Take it after P0b**

## Start here

You answered the 09:40 question in P0b: the rejects came from cap lot L-7781 on WO-1043. Quality's follow-up comes an hour later:

> Which other orders used lot L-7781, which customers did they ship to, and did any of them also have capper downtime?

Picture answering that on a system you've built before. How many tables would you join? Who writes the query, the endpoint that serves it and the screen that shows it? Then the VP of operations asks for the same answer across all six plants.

This module is about making both questions easy: first within one plant, then across the enterprise.

## What you'll be able to do

- Explain how Fuuz makes MongoDB relational, and why that's more than MongoDB with GraphQL.
- Use one generated GraphQL API for screens, flows, integrations and AI assistants.
- Explain why a self-describing schema makes it easier for AI assistants to work with your data than a traditional tabular database does.
- Explain how one Fuuz enterprise runs an MES across many sites, and what event streaming adds.

## Part 1: Data that knows how it's connected

### MongoDB, made relational

In Fuuz you describe each kind of record, such as a `WorkOrder`, a `DowntimeEvent` or an `AndonCall`, in a **model definition**: its fields, its relations to other models, its rules and its indexes. Records are stored in **MongoDB** as documents, so a record can carry nested and variable data, such as a measure with its unit or a product's specification, without extra tables.

Document databases have always been flexible. What they traditionally lacked was relations: a link was just an ID that your code had to follow and keep valid. Fuuz closes that gap with its own ORM layer, which makes relations real:

- **Relations are declared in the model.** A `WorkOrder` has a `product`, a `ProductionRecord` has a `workOrder`, and the ORM knows every one of those edges.
- **Relations are enforced.** References are checked on write, and the delete rule you choose (prevent, cascade or set null) runs in the same transaction as the delete.
- **Relations are queryable.** One query follows a production record to its work order, product, area and site. One-to-many relations come back with their own filters, sorting and paging, and filters can ask for records where *some*, *all* or *none* of the related records match.

So you get both at once: the flexibility of documents and the relations of a relational database, organized as a graph and served through a GraphQL API the platform generates from your models.

That graph is what makes context cheap. Linking a quality check to a lot, the lot to the orders that consumed it and each order to its downtime is a matter of declaring relations.

### One API for every purpose

Everything that touches MES data in Fuuz uses the same generated GraphQL API: screens, flows, integrations, reports and AI assistants. That API is simple to work with:

- **Ask for the shape you need.** A query names exactly the fields it wants, including fields on related records, and the answer comes back nested in that shape, ready for a screen or a flow.
- **One endpoint, one language.** No per-entity endpoints, stored procedures or named queries to build and keep in step.
- **Typed and validated.** Every field, filter and mutation has a type. A malformed query is rejected before it runs.
- **Generated, not written.** Add a model or a relation and the API, filters, aggregations and mutations update with it.

![Traditional tabular data layers compared with a Fuuz model definition](images/data-layers.svg)

### The API shows you what's there

The graph doesn't just answer queries. It shows you what you can ask. In the GraphQL explorer, autocomplete offers exactly the fields, filters and relations that exist on the model you're in. Type `workOrder {` and it offers `product`, `area` and every other relation on a work order, each with its type. Step into `product {` and it offers the product's fields. You build the query by following the graph, with no schema diagram, extra introspection tools, subqueries or scripts to stitch records together.

The same self-describing schema serves AI assistants. One introspection query returns every model, field, typed relation, filter and mutation, with the descriptions you wrote in your model definitions. An assistant can read it, see how work orders, lots and downtime connect, and write a query that's valid the first time. The server checks every query against the schema before it runs, so a mistake fails clearly instead of returning the wrong rows. Fuuz also makes your models available to AI assistants through MCP, so tools such as Claude can explore and query them directly.

Compare that with a traditional tabular database such as SQL Server or Postgres. A developer or an AI assistant can list tables and columns, but has to work out the rest: which joins are meaningful, which link tables connect what, which columns hold codes and which hold IDs, and which views or stored procedures hold the business rules. The API your screens use is usually separate code the assistant can't see. And a plausible join that's subtly wrong still runs and still returns rows.

You'll use this in every lab: each one comes with an AI prompt, and the assistant works best when it can see your models.

### Side by side

| What you need | Traditional tabular database (SQL Server, Postgres) | Fuuz (MongoDB + relational ORM + GraphQL) |
| --- | --- | --- |
| **Link records across domains** | Foreign keys, join tables and the queries that join them | Declare a relation on the model, and every query can follow it |
| **Read linked data in one call** | Write the join or view, then build the API that serves it | One query walks the relations and returns exactly the fields you ask for |
| **Give a screen the shape it needs** | Reshape flat rows into nested objects in code | The answer is already nested the way you asked |
| **Filter by related records** | Subqueries or `EXISTS` clauses | Relation filters: `_some`, `_all`, `_none` |
| **Roll up numbers** | `GROUP BY` queries, exposed through an API you build | `_aggregate` in the same query: count, sum, average, median, percentiles |
| **Add a field or link later** | `ALTER TABLE`, then update data access code, API and screens | Publish a new model version. The API regenerates, and existing records migrate with a JSONata expression if needed. |
| **Store records whose shape varies** | Nullable columns, extra tables or an entity-attribute-value design | Embedded objects and JSON fields inside the document, filterable by path |
| **Add site-specific fields to a standard model** | Extra columns or side tables, often a fork | Custom fields, with the standard model untouched. That's how MES Core stays upgradable. |
| **React when data changes** | Database triggers, change data capture or polling | Turn on data change publishing, and flows subscribe |
| **Know who changed what** | Audit columns and triggers, or temporal tables | Created and updated time and user on every record, plus optional change history |
| **Discover what you can query** | Schema diagrams, documentation, or reading foreign keys | Autocomplete offers every field and typed relation as you type |
| **Let an AI assistant explore and query the data** | Infer joins and meaning from table and column names | Read the self-describing schema, relations and descriptions included |

### A traceability report, two ways

A recall question arrives: finished lot FG-1208-01 is suspect. Which order made it, from which material lots and suppliers, who handled them, what did quality find, and what went wrong on the line?

Here's that report against the workshop models, extended with lots, material consumption and quality checks. On the left is the Fuuz GraphQL query. On the right is the same report from a well-designed PostgreSQL schema.

![A traceability report as a Fuuz GraphQL query and as PostgreSQL](images/traceability.svg)

What to notice:

- **You can write it with autocomplete.** Every nested field in the query is offered by the explorer as you type, because the API exposes each typed relation. For the SQL, you'd first look up the foreign keys and link tables.
- **The GraphQL query reads like the report.** Each nested field, such as `materialLot`, `qualitySpecification` or `state`, follows a relation declared in a model. There are no join conditions to write or get wrong.
- **The answer comes back in the report's shape.** Materials, quality checks and downtime arrive as nested lists under the lot, ready for a screen.
- **The SQL has to fight its own shape.** The lot has three one-to-many branches. Join them directly and every material row multiplies by every quality check and every downtime event, so each branch needs its own lateral subquery and hand-built JSON.
- **The SQL is only the start.** It still needs an endpoint to run it, permissions around it, and an update whenever a table changes. The GraphQL query runs through the API every screen and flow already uses.
- **The graph works in both directions.** Add a relation from a material lot to its consumptions, and "which orders used lot L-7781?" is the same kind of query, starting from the lot.

> **Try it.** In the workshop's optional Lab 12c you add lot models to MES Core, whose work orders, quality reports and machine state history are already there, load a traced order and build this query yourself with autocomplete. Then you run it the other way, from cap lot L-7781 forward to every order and finished lot it went into.

<details>
<summary>Copy the queries</summary>

Fuuz GraphQL ([`examples/trace-finished-lot.graphql`](examples/trace-finished-lot.graphql)):

```graphql
query TraceFinishedLot($lot: String!, $from: DateTime!, $to: DateTime!) {
  productionLot(where: { lotNumber: { _eq: $lot } }) {
    edges { node {
      lotNumber
      quantity
      startedAt
      producedAt
      workOrder {
        number
        actualStartAt
        actualFinishAt
        product { code name }
        workOrderStatus { name }
      }
      consumptions {
        edges { node {
          quantity
          consumedAt
          operatorName
          workunit { name }
          materialLot {
            lotNumber
            supplierName
            product { code name }
          }
        } }
      }
      qualityReport {
        code
        result
        qualityChecks {
          edges { node {
            qualitySpecification { name lowerBound upperBound }
            value
            result
            note
          } }
        }
      }
      workunit {
        name
        workunitStateHistories(where: { occurAt: { _gte: $from, _lt: $to } }) {
          edges { node {
            occurAt
            message
            state { name stateCategory { name } }
          } }
        }
      }
    } }
  }
}
```

PostgreSQL ([`examples/trace-finished-lot.sql`](examples/trace-finished-lot.sql)):

```sql
SELECT pl.lot_number, pl.quantity,
       wo.number AS work_order, wo.actual_start, wo.actual_end,
       p.code AS product_code, p.name AS product_name,
       a.name AS area,
       COALESCE(mc.materials, '[]'::json) AS materials,
       COALESCE(qc.checks, '[]'::json) AS quality_checks,
       COALESCE(dt.downtime, '[]'::json) AS downtime
FROM production_lot pl
JOIN work_order wo ON wo.id = pl.work_order_id
JOIN product p ON p.id = wo.product_id
JOIN area a ON a.id = wo.area_id
LEFT JOIN LATERAL (
  SELECT json_agg(json_build_object(
           'quantity', c.quantity, 'consumedAt', c.consumed_at,
           'consumedBy', u.name, 'lotNumber', ml.lot_number,
           'supplier', ml.supplier_name,
           'materialCode', m.code,
           'materialName', m.name)) AS materials
  FROM material_consumption c
  JOIN material_lot ml ON ml.id = c.material_lot_id
  JOIN material m ON m.id = ml.material_id
  LEFT JOIN app_user u ON u.id = c.created_by_user_id
  WHERE c.work_order_id = wo.id
) mc ON true
LEFT JOIN LATERAL (
  SELECT json_agg(json_build_object(
           'characteristic', q.characteristic, 'result', q.result,
           'checkedAt', q.checked_at, 'checkedBy', u.name)) AS checks
  FROM quality_check q
  LEFT JOIN app_user u ON u.id = q.created_by_user_id
  WHERE q.work_order_id = wo.id
) qc ON true
LEFT JOIN LATERAL (
  SELECT json_agg(json_build_object(
           'startTime', d.start_time,
           'durationSeconds', d.duration_seconds,
           'workCenter', wc.name, 'reason', rc.name)) AS downtime
  FROM downtime_event d
  JOIN work_center wc ON wc.id = d.work_center_id
  LEFT JOIN reason_code rc ON rc.id = d.reason_code_id
  WHERE d.work_order_id = wo.id
) dt ON true
WHERE pl.lot_number = $1;
```

</details>

> **From your world.** Your SQL carries over. `WHERE` becomes `where`, `ORDER BY` becomes `orderBy`, `GROUP BY` becomes `_aggregate`, and a `JOIN` becomes a nested relation field such as `workOrder { product { name } }`.

## Part 2: From one plant to the enterprise

### Site by site, or one enterprise

Most MES products were designed around one plant: a server and a database on the plant network, sized for that plant's lines. Many run a plant very well, and some vendors offer enterprise add-ons. But when a company runs six plants, a site-by-site design means six copies to install, upgrade, keep in step and integrate, and a cross-plant view becomes a project of its own.

Fuuz starts from the enterprise and adds sites to it.

![Site-by-site MES compared with one Fuuz enterprise](images/enterprise.svg)

**How Fuuz is organized.** From the top down: **environment**, **enterprise**, **instance**, **application** and **edge**. The environment is the top level (Build, QA and Production), and each enterprise has its own. An instance is a single site or factory, or, for an application that serves the whole enterprise, a virtual site. Each application keeps its own data, and at the edge are the gateways and devices at the plant. Products, customers and reason codes can live in a shared application that every site uses, and an enterprise application can roll up results from all of them.

**How sites connect.** Choose the deployment that fits the business:

| Option | How it works | Fits when |
| --- | --- | --- |
| Full cloud | People, sites and business systems connect straight to one Fuuz enterprise | Connections are reliable and there's little equipment to integrate |
| Two-tier | A Fuuz gateway at each site feeds one enterprise shared by every site, and buffers through network drops | Most multi-site MES deployments, including the one you'll build |
| Three-tier | Each plant runs its own Fuuz enterprise on site, which keeps running on its own and rolls up to a central enterprise | Plants that must ride through long network outages |

### Events, not exports

Fuuz is event-native. Records publish data change events, and gateways publish machine changes on topics that are visible across the enterprise. Flows subscribe to both. That means an andon call at Plant B can alert a central quality team, a lot hold at one plant can reach every plant that received the lot, and completed orders post to ERP through one integration, all as they happen rather than in a nightly batch.

Back to the VP's question from the start. With every plant on the same models and events, "which orders across all six plants used lot L-7781?" is the same query as before, run against the enterprise.

| What the business needs | MES installed site by site | One Fuuz enterprise |
| --- | --- | --- |
| Roll out a new feature, such as an andon call | Install and validate it at each site, often on different versions | Build it once and promote the package to each site through Build, QA and Production |
| Compare OEE or scrap across plants | Export each site's data and reconcile the definitions | Every site uses the same models and calculations, rolled up in one place |
| Share products, reason codes and standards | Copy and maintain master data at each site | Keep it once in a shared application |
| Integrate with ERP | One interface per site | One set of integration flows for every site |
| React to something at another site | A phone call or an email | Events and flows cross site boundaries |
| Add a plant | A new server, install and integration project | Add an application and a gateway, then deploy the packages you already have |
| Keep a plant running when the network drops | A real strength: everything is local | Gateways buffer in two-tier, and three-tier sites run on their own |

> **Reflect.** How many copies of your downtime reason codes exist across your plants today? When one changes, how long does it take every site to match?

In the workshop you'll build for one line at one site. Every model, flow and screen you build is a package you could deploy to the next site unchanged, and in the last session you'll package your own.

## Key takeaways

- Fuuz makes MongoDB relational. Its ORM layer declares, enforces and queries real relations, so you get document flexibility and relational links in one graph.
- One generated GraphQL API serves screens, flows, integrations and AI assistants, and returns data in exactly the shape you ask for.
- The API exposes exactly what's available, typed relations included, so developers build queries with autocomplete and AI assistants read the same schema instead of guessing joins from table names.
- On a traditional tabular database you build the API, events, audit trail and migrations yourself. In Fuuz you declare them once.
- One Fuuz enterprise, with applications per site and events across them, lets you roll out, compare and integrate once instead of once per plant.

## Check your understanding

1. A colleague says, "Fuuz is just MongoDB with GraphQL." What does the ORM layer add that neither gives you on its own?
2. Your plant wants every quality check linked to the work order and material lot it inspected. What do you add to the `QualityCheck` model?
3. Name two things you'd build as separate layers on a traditional tabular database that a Fuuz model definition gives you.
4. You ask an AI assistant to write a query for scrap by product and shift. Why is it more likely to get it right against the Fuuz GraphQL API than against the same data in Postgres?
5. Your company has six plants. Name two things that are easier with one Fuuz enterprise than with an MES installed at each plant.
6. A remote plant must keep running through network outages of several days. Which deployment option fits?

<details>
<summary>Suggested answers</summary>

1. Real relations: declared in the model, enforced on write and delete, and queryable as a graph. Plus a generated, typed API and the services every model gets (events, audit, custom fields, migrations).
2. Two relations: `workOrderId` with a `workOrder` relation field, and `lotId` with a `lot` relation field. Every query can then follow them.
3. Any two of: the API with nested queries, data change events, audit fields and change history, custom fields, versioned migrations, batch writes in one transaction.
4. The GraphQL schema tells the assistant every model, field and relation, with descriptions, so it doesn't have to guess join paths. The server also validates the query against the schema before running it. In Postgres the assistant must infer joins and meaning from table and column names, and a wrong join still returns rows.
5. Any two of: rolling out a feature once, comparing KPIs with the same definitions, shared master data, one ERP integration, events across sites, adding a plant from existing packages.
6. Three-tier. The plant runs its own Fuuz enterprise on site and rolls up to the central enterprise.

</details>

## Go deeper

- [Fuuz platform architecture and deployment options](https://www.fuuz.com/platform/architecture)
- You'll build your first model and query it in P4, Data models and GraphQL basics.
