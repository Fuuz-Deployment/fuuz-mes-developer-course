---
title: Connect to the mock ERP
minutes: 10
page: connections
deepLink: /system/integration/connections
routeConfirmed: true
check: l09.connection
---
> **Demonstrated in Session 5, then on your own.** Watch the connection and the pull's mapping in the session, then build this step and the next two before Session 6.

## Steps

1. Use the mock ERP your instructor hosts, or your own: the course start file runs one behind a tunnel and its
   window ends with **Your mock ERP for Lab 9:** and an `https://…trycloudflare.com` address. A cloud application
   cannot reach your laptop's localhost, which is why the tunnel is there.
2. Click **Open Connections**, then the **+** button (Create; not Connect Tenant): an HTTP connection with **Name it exactly** and the ERP's base URL.
3. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Connection | Name | `MockERP` |

## You should see

**Passed**: "MockERP answers GET /orders."
