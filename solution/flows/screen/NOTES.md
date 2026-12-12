# Flow notes

What each node in these reference flows is for, and what to watch for.

## Screen 01 - Release Work Orders

- **Request**: Called by the Release button with { ids: [...] }.
- **Set Context**: Keeps the request; later nodes read ids from the context.
- **Anything Selected?**: Guards against an empty selection.
- **Nothing Selected**: Tells the planner what to do.
- **Confirm Release**: Releasing sends work to the floor, so it asks first.
- **Get Planned Orders And The Constraint**: Only Planned orders can be released. Orders run on the line's constraint workunit.
- **Build Operation And Dispatch**: MES Core runs orders through operations (WorkOrderProcess) dispatched to workunits (WorkOrderProcessDistribution). One operation, one dispatch, per order.
- **Release**: One request: upsert operations and dispatches, then mark the orders Released. Core's control panel can now load them on M2.
- **Released**: Confirms how many orders went out.
- **Refresh Table**: Reloads the work order table so the new status shows.

## Screen 02 - OEE Today

- **Request**: Called by the OEE dashboard with $executeFlow, on page load and from its Refresh button.
- **Get Recent Results**: The newest shift results. The plant's own shift date decides which day they belong to, so the dashboard never has to guess the time zone.
- **Average**: Simple averages across workunits and shifts; null when there is nothing yet, which the tiles show as a dash.
- **Respond**: Returns the tile values to the screen.

## Screen 03 - Badge Out

- **Request**: Called with { id }: the ProductionSetupOperator row to sign out.
- **Get Sign-In**: The sign-in row and its workunit's schedule group and current run.
- **Keep Sign-In**: Adds the row to the context as op.
- **Signed In?**: Nothing to do when the row is already gone.
- **Remove Sign-In**: Deletes the ProductionSetupOperator row, as MES Core's BADGE_OUT does.
- **Write Operator History**: A Badge Out OperatorHistory row, with the shift's schedule, as MES Core writes it.
- **Respond**: Tells the screen it worked.
- **Respond Already Out**: The row was already removed.
