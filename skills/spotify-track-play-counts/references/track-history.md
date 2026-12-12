# Measure the change in plays

For the change since the last check, use `previousPlayCount` and `previousObservedAt`. For a requested start date, use a saved observation for the same `trackId` from that date. Another run may have updated the previous count.

Subtract the starting count from `playCount` and report both observation times. If the starting observation is missing, mark the change as unknown and save the current observation as a baseline for future checks.
