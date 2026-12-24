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
- **ERP Order Just Completed?**: Status moved to Complete, the order came from the ERP, and it hasn't been posted yet. MES Core sets Complete by itself as soon as the ordered quantity is reached, while the machine may still be running the order.
- **Keep Completed Order Id**: Which order to check.
- **Run Ended**: MES Core deletes the workunit's ProductionSetupOutput when the operator ends the run: from then on no more units are counted.
- **Get Order Of The Run**: The deleted record names the distribution; the distribution leads to the order.
- **Keep Run Order Id**: Which order to check.
- **Lock Order**: Finishing an order can complete it and end its run at the same moment. One at a time, so SAP never gets two confirmations.
- **Try**: If the confirmation fails, the order isn't marked, and the catch branch still releases the lock.
- **Get Order Now**: Reads the order again inside the lock, with the machines it is still loaded on.
- **Keep Order**: The order, and how many machines still have it loaded.
- **Complete And Off The Machine?**: Post only the final quantity: complete, from the ERP, not posted yet, and no longer loaded. Otherwise the other trigger posts it later.
- **Get Production History**: MES Core keeps every good and scrap record in ProductionHistory, linked to the order through its distributions.
- **Total Good And Scrap**: Sums the records; $sum of nothing would be undefined, so count first.
- **Confirm In ERP**: Reads the order's operations, fetches a CSRF token and posts a final confirmation of the last operation (ProdnOrdConf2) with the good and scrap totals, through the simsSapS4 device.
- **Mark Synced**: Core's WorkOrder has no ERP fields of its own, so the sync time goes in customData, merged with what is there.
- **Log Posted**: Records that the ERP has the completion.
- **Log ERP Error**: Not marked synced: open the order in Core and complete it again to retry.
- **Unlock Order**: Releases the lock, on every path.
