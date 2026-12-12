---
title: Sign in as the operator
minutes: 20
check: l10.refused
---
## Steps

1. Give a test user only **MES Course Operator** as its default role, and sign in as that user in a second browser
   profile or a private window.
2. Open the control panel: it works. Try work order management: it is not there.
3. In the API Explorer as that user, try to update a state list. It must be refused.
4. Optional: do the same as a supervisor (releasing an order works) and as an engineer (adding a state to a state
   list works, the flow designer does not open).
5. Click **Check my work** (as yourself) and confirm.

## You should see

**Done**, once you confirm. Keep your own developer role: removing it locks you out.
