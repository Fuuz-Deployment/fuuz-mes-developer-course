# Flow notes

What each node in these reference flows is for, and what to watch for.

## Core Ext 01 - Andon Call Actions

- **Request**: Called with { ACTION, workunitId, andonTypeId, comment, userId } or { ACTION, andonCallId, resolutionNote, userId }. Screens pass userId from $metadata.user.id.
- **Already Open?**: One open call per machine and type: pressing twice doesn't page twice.
- **Raise Call**: Document flow Core Ext 02 lights the stack light and notifies.
- **Acknowledge Call**: The model trigger stamps acknowledgedAt and responseSeconds.

## Core Ext 02 - Andon Light And Notify

- **Machine Has A Light?**: A workunit with no deviceId in its integrationData has no light to drive; the andon board still shows the call.
- **Set Stack Light**: Uses the setAndonLight function defined on the device (writes Mes.AndonLight).

## Core Ext 03 - Scrap Pareto

- **Request**: Called by the Scrap Pareto screen with { from, to, workcenterId }.
- **Group By Reason**: Largest reason first, with each reason's share and the running total.
