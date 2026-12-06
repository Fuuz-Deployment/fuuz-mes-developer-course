# Flow notes

What each node in these reference flows is for, and what to watch for.

## System 01 - OEE Shift Rollup

- **Hourly At 5 Past**: Configure the schedule as hourly at minute 5.
- **Compute OEE**: Downtime that started before the window is clipped to it. Students: try changing this to an aggregate.
- **Upsert OEE Results**: The id is work center + shift + date, so reruns overwrite.
