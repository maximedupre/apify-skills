# Search history

Use `monitoring: "new"` for a search or public listing URL. With no saved history, the first run establishes a baseline. Otherwise, returned jobs are missing from the saved history for that search. Changing the search terms or a job filter starts a separate history, while changing `maxDiscoveryItems` keeps it. Each listing URL has its own history. Direct job links and job IDs have none. A capped run can leave older jobs for later checks, so use `postedAt` to assess posting dates.

Use `monitoring: "reset"` only when the user wants to replace the saved history and return current matches again. Switch back to `"new"` for subsequent checks.
