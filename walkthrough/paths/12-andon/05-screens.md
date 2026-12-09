---
title: Build the button and the board
minutes: 15
page: screens
deepLink: /system/configuration/screens
routeConfirmed: true
screenshot: shots/12-andon/05-screens.png
shot:
  show: The Machine Control Panel for M2 with its Call Help sheet open, the AndonCallButton widget inside it (help needed, comment, Call for help, and this station's open calls).
  highlight: The Call for help button.
check: l12.screens
---
## Steps

1. Create `AndonCallButton`: a reason select, an optional comment, one large **Call for help** button, and this
   workunit's open calls underneath. It reads `$metadata.urlParameters.workunitId` and sends `$metadata.user.id` as
   the person raising the call.
2. Add it to the Machine Control Panel's Call Help sheet with one Screen Widget in the empty `helpExtra` container,
   `screenParams` `{ "workunitId": $metadata.urlParameters.id }`.
3. Create `AndonBoard` with a **Tabs** element: `Wallboard` and `Respond`.
   - **Respond**: counts of calls waiting, answered and past their response target, then every open call as a card
     edged in its light color, oldest first, with **Acknowledge** and **Resolve** on the card. Resolve asks what was
     done in a form step before it calls `Core Ext 01`.
   - **Wallboard** (optional): the same calls as an HTML page in an **Embedded Webpage**, large enough to read from
     across the floor (`tools/dashboards/andon.html` in the course repository).
4. Stretch: Core already has `AndonRequest` for quality and supervisor requests. Build `AndonRequestBoard` with
   **Call quality** and **Call supervisor** buttons for a machine, and a live table of open requests with a Clear
   action, so you can compare Core's request model with your own `AndonCall`.
5. Save and deploy. Click **Check my work**.

## You should see

**Passed**: "Screen AndonBoard exists." The check confirms `AndonCallButton` first, so a pass means both screens are there.
