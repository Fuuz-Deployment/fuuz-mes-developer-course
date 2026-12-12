# Flow notes

What each node in these reference flows is for, and what to watch for.

## Integration 01 - ERP Work Order Pull

- **Every 5 Minutes**: Configure the schedule as every 5 minutes.
- **Try**: If the ERP is down, the catch branch logs it and the next run tries again.
- **Get Released Orders**: GET A_ProductionOrder_2 for plant 1000 with its status, through the simsSapS4 HTTP Client device on the gateway. Keeps orders whose system status includes REL and not TECO or DLV, for a material Line 1 makes.
- **Keep ERP Orders**: The ERP's orders go to the context before the MES query replaces the payload.
- **Get Existing Orders And Products**: ERP order numbers are kept in WorkOrder.externalId; the material cross-reference names the product.
- **Map New Orders**: The mapping students write by hand in Lab 9: ERP fields on the left, MES Core on the right.
- **Anything New?**: Nothing new: the flow stops here.
- **Create Orders**: New orders arrive Planned; a planner releases them to the line from the Release Orders action.
- **Log Created**: One line per run that created orders.
- **Log ERP Error**: The error text is in $state.lastError.

## Integration 02 - ERP Completion Post

- **Work Order Updated**: Fires on every WorkOrder update; the gate below picks the completions.
- **ERP Order Just Completed?**: Status moved to Complete, the order came from the ERP, and it hasn't been posted yet.
- **Keep Order**: The order as it is after the update.
- **Get Production History**: MES Core keeps every good and scrap record in ProductionHistory, linked to the order through its distributions.
- **Total Good And Scrap**: Sums the records; $sum of nothing would be undefined, so count first.
- **Try**: If the confirmation fails, the order isn't marked, so the next update retries.
- **Confirm In ERP**: Reads the order's operations, fetches a CSRF token and posts a final confirmation of the last operation (ProdnOrdConf2) with the good and scrap totals, through the simsSapS4 device.
- **Mark Synced**: Core's WorkOrder has no ERP fields of its own, so the sync time goes in customData, merged with what is there.
- **Log Posted**: Records that the ERP has the completion.
- **Log ERP Error**: Not marked synced, so the next completion update retries.
