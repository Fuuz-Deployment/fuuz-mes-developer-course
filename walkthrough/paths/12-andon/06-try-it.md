---
title: Call for help
minutes: 6
page: coreControlPanel
deepLink: /mesDevCourse/controlPanel/M2
routeConfirmed: true
check: l12.run
---
## Steps

1. On M2's control panel, press **Call Help** and, in your widget, call for help with reason `MAINT`. Press it twice.
2. Check: M2's light is red (`docker compose logs line-sim` shows `andon light OFF -> RED`) and you have one email.
3. On the board, **Acknowledge**: the light flashes and the panel shows Acknowledged. **Resolve**: the light goes off.
4. Click **Check my work**.

## You should see

**Passed**: "One MAINT call on M2, resolved, with response and resolution times."
