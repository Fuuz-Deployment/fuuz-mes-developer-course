---
title: Build the widget and place it on the control panel
minutes: 30
page: screens
deepLink: /system/development/screens
routeConfirmed: false
screenshot: shots/04-control-panel/04-panel-widget.png
shot:
  show: Core's control panel for M2 with the EdgeMachinePanel widget showing path, profile and last signal.
  highlight: The widget inside the control panel.
check: l04.widget
---
A widget screen reads its inputs from the Screen Widget that hosts it, as `$metadata.urlParameters.<name>`.

## Steps

1. Create the screen in **Name it exactly**. On load, run `Screen 04 - Edge Machine Panel` with
   `{ "workunitId": $metadata.urlParameters.workunitId }` and keep the answer in screen context.
2. Show the path, the profile, the last state and when it arrived, and the counts made with no order loaded.
3. Open Core's control panel screen in the designer and add one **Screen Widget** with screen `EdgeMachinePanel` and
   `screenParams` `{ "workunitId": $metadata.urlParameters.id }`.
4. Save and deploy both, then open M2's control panel.
5. Click **Check my work**.

## Name it exactly

| Record | Field | Value |
|---|---|---|
| Screen | Name | `EdgeMachinePanel` |
| Screen | Module | `mesDevCourse` |

## You should see

**Passed**: "EdgeMachinePanel is on Core's control panel, and the control panel gained only one Screen Widget." The
panel shows M2's path. Its state stays empty until Lab 5 connects the line.
