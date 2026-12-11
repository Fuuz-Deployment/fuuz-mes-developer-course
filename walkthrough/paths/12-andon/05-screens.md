---
title: Build the button and the board
minutes: 15
page: screens
deepLink: /system/configuration/screens
routeConfirmed: true
screenshot: shots/12-andon/05-screens.png
shot:
  show: M2's control panel with the AndonCallButton widget (reason, comment, Call for help, open calls) and the AndonBoard beside it.
  highlight: The Call for help button.
check: l12.screens
---
## Steps

1. Create `AndonCallButton`: a reason select, an optional comment, one large **Call for help** button, and this
   workunit's open calls underneath. It reads `$metadata.urlParameters.workunitId` and sends `$metadata.user.id` as
   the person raising the call.
2. Add it to the Machine Control Panel's Andon sheet (the Andon tab in the designer): one Screen Widget in the
   `helpExtra` container, element name `AndonCallWidget`, `screenParams` `{ "workunitId": $metadata.urlParameters.id }`.
   Then turn on Hidden for the sheet's own tiles (`andonTilesBox`): your widget makes those calls now. Name the
   widget's open-call form `StationCalls` (data `{ open: [...] }`) so the panel closes the sheet after each call.
3. Create `AndonBoard`: every open call as a card in its light color, oldest first, with Acknowledge and Resolve.
4. Save and deploy. Click **Check my work**.

## You should see

**Passed**: "AndonCallButton is on the control panel and AndonBoard is deployed."
