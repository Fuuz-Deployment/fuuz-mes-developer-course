---
title: Build the button and the board
minutes: 15
page: screens
deepLink: /system/configuration/screens
routeConfirmed: true
screenshot: shots/12-andon/05-screens.png
shot:
  show: The Machine Control Panel for M2 with its Andon sheet open and the AndonCallButton widget's reason tiles inside it (Maintenance, Quality, Material, Supervisor).
  highlight: The MAINTENANCE tile.
check: l12.screens
---
## Steps

1. Create `AndonCallButton`: one big tile per active andon reason, most urgent first (`customData.priority`). A tap
   raises a call for that reason and the tile reads **CALLED**; once someone acknowledges, it reads **ON THE WAY** in
   green; a second tap clears the call. It reads `$metadata.urlParameters.workunitId` and sends `$metadata.user.id`
   as the person raising the call.
2. Add it to the Machine Control Panel's **Andon** sheet with one Screen Widget in the empty `helpExtra` container, element name
   `AndonCallWidget`, `screenParams` `{ "workunitId": $metadata.urlParameters.id }`. Then turn on Hidden for the sheet's own tiles (`andonTilesBox`),
   which raise MES Core andon requests: your widget raises your own calls now. Name the widget's open-call form
   `StationCalls` (data `{ open: [...] }`) so the panel closes the sheet after each tap.
3. Create `AndonBoard` with a **Tabs** element: `Wallboard` and `Respond`.
   - **Respond**: counts of calls waiting, answered and past their response target, then every open call as a card
     edged in its light color, oldest first, with **Acknowledge** and **Resolve** on the card. Resolve asks what was
     done in a form step before it calls `Core Ext 01`.
   - **Wallboard** (optional): the same calls as an HTML page in a **Webpage** element, large enough to read from
     across the floor (`tools/dashboards/andon.html` in the course repository).
4. Save and deploy. Click **Check my work**.

## You should see

**Passed**: "Screen AndonBoard exists." The check confirms `AndonCallButton` first, so a pass means both screens are there.
