---
lab: "12"
number: 12
labTitle: Extend MES Core and ship it, andon call
session: 6
day: 6
labMinutes: 84
summary: Look back at what Core gave you, then add the feature plants ask for first after go-live, an andon call, in its own module on top of Core, and ship it as a package.
sims: [opcua-food-plant]
packages: [MES Core]
prereqs: [l05.all, l10.roles]
checkpoint: A Maintenance call from M2's control panel lights M2 red and emails you a link to it, the board acknowledges and resolves it, and the package installs in QA with only your module.
title: What you will build
minutes: 3
check: self.read
---
You have spent five sessions on MES Core. Before you extend it, take ten minutes to decide, for your own plant, where you
would adopt it as it ships, extend it, or build something of your own.

Then the add-on. Operators call for help with one tap on the control panel they already use, and supervisors and
responders work the calls from a board:

| Piece | What it is |
|---|---|
| Module `mesDevCourseAndon` | Everything below, apart from Core |
| `AndonCall` | The call: workunit, Core `AndonReason`, comment, who raised it, response and resolution times |
| `Core Ext 01 - Andon Call Actions` | Raise, acknowledge, resolve; a second press does not page twice |
| `Core Ext 02 - Andon Light And Notify` | The highest-priority open call drives the light, found through Core's `WorkunitDevice`; a new call goes to the channel |
| Notification channel `Andon Calls` | Who gets the email, and what it says, with a link that opens the call |
| `AndonCallButton`, `AndonBoard` | The widget on the control panel, and the board for supervisors |
| A substitute for the Machine Control Panel | The panel with your widget in its Andon sheet. It opens in place of the original, which you leave alone |

No Core model, flow or screen changes, and neither does the course's Machine Control Panel.
