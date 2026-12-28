---
title: Walk the plant in GraphQL
minutes: 12
page: apiExplorer
deepLink: /system/businessIntelligence/graphiQL
routeConfirmed: true
screenshot: shots/01-core-plant-model/03-graph.png
shot:
  show: API Explorer with the workcenter query and its nested result.
  highlight: The nested workunits in the result.
check: self.graph
---
Every model has a GraphQL API the moment it is saved, and relations are fields you can follow. One query reads the
line, its machines and each machine's schedule, with no joins.

## Steps

1. Click **Open API Explorer**.
2. Paste this query and run it:

   ```graphql
   query Line1 {
     workcenter(where: { code: { _eq: "LINE1" } }) {
       edges {
         node {
           code
           name
           workunits {
             edges {
               node {
                 code
                 name
                 constraint
                 scheduleGroup { code }
               }
             }
           }
         }
       }
     }
   }
   ```

3. Use autocomplete (Ctrl+Space) inside the inner `node { }` to see what else a workunit carries. Find the field that
   names its state list for production.
4. Click **Check my work** and confirm.

## You should see

**Done**, once you confirm. The result lists M1 to M4 under LINE1, with M2 as the only `constraint: true`.

## If it does not work

- **Cannot query field**: field names are case sensitive and come from Core's models. Let autocomplete type them.
