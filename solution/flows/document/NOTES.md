# Flow notes

What each node in these reference flows is for, and what to watch for.

## Document 01 - Downtime Tracker

- **Update Downtime**: The model trigger computes durationSeconds on close.

## Document 02 - Order Download Handshake

- **Machine Can Take Orders?**: MAPPED machines have no order tags; the MES keeps the context instead.
- **Write Order Context**: Uses the writeOrderContext function defined on the device in Course 1 module P7.
