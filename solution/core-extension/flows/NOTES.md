# Flow notes

What each node in these reference flows is for, and what to watch for.

## Core Ext 01 - Andon Call Actions

- **Request**: Called with { ACTION, workunitId, andonReasonId, comment, userId } or { ACTION, andonCallId, resolutionNote, userId }. Screens pass userId from $metadata.user.id.
- **Set Context**: Keeps the request for every branch.
- **Route Action**: One branch per action; conditions read the context.
- **Already Open?**: One open call per machine and reason: pressing twice doesn't page twice.
- **New Call?**: No open call of this reason on this machine yet.
- **Already Called**: Reassures the operator instead of raising a duplicate.
- **Raise Call**: Document flow Core Ext 02 lights the stack light and notifies.
- **Acknowledge Call**: The model trigger stamps acknowledgedAt and responseSeconds.
- **Resolve Call**: The model trigger stamps resolvedAt and resolutionSeconds.
- **Done**: Says exactly what happened, e.g. "Maintenance call raised".
- **Reload Screen**: Answers the screen so it reloads its data.

## Core Ext 02 - Andon Light And Notify

- **Andon Call Changed**: Fires when a call is raised, acknowledged or resolved.
- **Keep Change**: Keeps value.before and value.after for the decision script.
- **Get Machine, Device And Open Calls**: The workunit, its primary device (MES Core WorkunitDevice) and every call still open on it.
- **Decide Light And Notification**: The highest-priority open call sets the light; only a new call sends email.
- **Keep Decision**: Both branches below read it from the context.
- **Machine Has A Light?**: A workunit with no primary device has no light to drive; the andon board still shows the call.
- **Set Stack Light**: Writes AndonLight in the machine's Mes folder with the OPC UA driver's write function (opcuaWrite).
- **New Call With Responders?**: Only new calls with someone to notify go on.
- **Email Responders**: Sends the platform email to the reason's responders.

## Core Ext 03 - Scrap Pareto

- **Request**: Called by the Scrap Pareto screen with $executeFlow and { variables: { from, to, workcenterId } }.
- **Set Context**: Keeps the request: from, to and the line.
- **Get Scrap**: MES Core scrap is ProductionHistory with scrap = true; reasons come from ScrapReason or the count's SCRAP data record.
- **Group By Reason**: Largest reason first, with each reason's share and the running total.
- **Respond**: Returns the bars to the chart.
