# Flow notes

What each node in these reference flows is for, and what to watch for.

## Integration 01 - ERP Work Order Pull

- **Get Released Orders**: Connection MockERP points at the mock-erp service.
- **Map New Orders**: The mapping students write by hand in Lab 9: ERP field names on the left, MES on the right.

## Integration 02 - ERP Completion Post

- **Log ERP Error**: Not marked synced, so the next completion update retries.
