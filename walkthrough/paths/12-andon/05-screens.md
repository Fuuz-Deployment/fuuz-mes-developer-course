---
title: Build the button and the board, and substitute the panel
minutes: 25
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

**Build your two screens**

1. Create `AndonCallButton`, with **Usable as Widget** turned on: one big tile per active andon reason, most urgent first
   (`customData.priority`). A tap raises a call for that reason and the tile reads **CALLED**; once someone acknowledges,
   it reads **ON THE WAY** in green; a second tap clears the call. It reads `$metadata.urlParameters.workunitId` and sends
   `$metadata.user.id` as the person raising the call. A button can't go straight into **Cards**: put a **Container** in
   the card first. Name its open-call form `StationCalls` (data `{ open: [...] }`), so
   the panel closes the sheet after each tap.
2. Create `AndonBoard` with a **Tabs** element: `Wallboard` and `Respond`.
   - **Respond**: counts of calls waiting, answered and past their response target, then every open call as a card
     edged in its light color, oldest first, with **Acknowledge** and **Resolve** on the card. Resolve asks what was
     done in a form step before it calls `Core Ext 01`.
   - **The email's link**: it opens the board with `$metadata.urlParameters.callId`. Add that id to the cards' filter when
     it's there, so the responder sees one call, ready to resolve, and open **Respond** first with the screen's page load
     action: `$exists($metadata.urlParameters.callId) ? $components.<your tabs>.fn.setTab(1)`.
   - **Wallboard** (optional): the same calls as an HTML page in a **Webpage** element, large enough to read from
     across the floor (`tools/dashboards/andon.html` in the course repository).
3. Save and deploy both screens.

**Substitute the control panel**

An **Application Substitute** is a copy that Fuuz opens wherever the original is used. You change the copy; the original
stays as it came, and package updates leave your copy alone.

4. Open the Machine Control Panel in the Screen Designer, choose **File**, **Create Substitute** and confirm. You are now in
   `Machine Control Panel - Substitute`. Choose **File**, **Edit Properties** and change the module to
   `MES Developer Course Andon`. The change is stored when you save the screen.
5. In **Structure**, search for `AndonTiles` and select the container around it, `Container61`. In **Properties**, turn on
   **Hide** under **Behavior**. Those tiles raise MES Core andon requests; your widget raises your own calls. Clear the search.
6. From **Elements**, drag a **Widget** onto the canvas and pick **Andon Call**. In **Properties**, set **System Name** to
   `AndonCallWidget`, press the `</>` button beside **Screen Parameters** and enter
   `{ "workunitId": $metadata.urlParameters.id }`.
7. In **Structure**, drag the widget by its handle onto `Container62`, right below `Container61`. It is now in the
   **Andon** sheet.
8. Save and deploy. When Fuuz asks whether to create a route first, choose the **X**: a substitute uses the original's route.
9. Open M2's control panel and press **ANDON**: you see your tiles. In **App Designer**, the original now has a purple dot,
   which means substituted.
10. Go back, then forward again: in the substitute's **File**, **Edit Properties**, turn off **Active** and save,
    accepting the new version number. M2's link opens the original. Turn **Active** back on and save. Neither needs a deploy.
11. Click **Check my work**.

## When to use a substitute

| You want to | Do this |
|---|---|
| Change a screen or flow that came in a package | Create a substitute |
| Add something new | Build it in your own module |
| Add a field to a model that came in a package | Use custom fields, or your own model related to it. Data models have no substitutes |

Make one substitute per screen, and put every change in it. After an update of the package, compare the two: what is new
in the original does not reach your substitute by itself.

## You should see

**Passed**: "Screen AndonBoard exists." The check confirms `AndonCallButton` first, so a pass means both screens are there.
