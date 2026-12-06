# Flow notes

What each node in these reference flows is for, and what to watch for.

## Screen 01 - Operator Station Actions

- **Request**: Called by the operator station buttons with { ACTION, workOrderId, ... }.
- **Start Order**: Edge counts follow the RUNNING order on the line.
- **Report Manual Scrap**: Manual scrap is recorded but not added to edge counters.

## Screen 02 - Release Work Orders

- **Request**: Called by the Release button with { ids: [...] }.
- **Get Planned Orders**: Only PLANNED orders can be released.

## Screen 03 - OEE Today

- **Request**: Called from the OEE dashboard's page load action with $executeFlow.
