# Listing change tracking

Keep the source, storefront, sort order, and filters consistent across checks. The Actor compares each listing with the last verified observation for those settings. Changing `maxItems` keeps the history. Set the same `monitoringName` to share one history across related inputs, or a new name for a separate history. Set `resetHistory: true` only to start the history again.

- `new` means the Actor verified the listing for the first time in that scope. An existing Trendyol listing can have this status.
- `changed` means a tracked field present in both checks had a different value. Source, positions, reviews, and answered questions are outside the comparison.
- `removed` means a successful check confirmed the listing was missing. Its fields come from the last verified observation.
- `reappeared` means the Actor verified a listing again after marking it missing.
- `unchanged` appears only with `trackingResults: "all"`. Set `trackingResults: "new"` to get only first-seen listings.

Set `reportMissing: false` to skip `removed` rows. Use `ignoreChanges`, such as `["images","promotions"]`, when the user cares only about other changes.

Collection URLs and direct product URLs never report `removed` listings. A row can lack `changeType` if it lacks a product ID, seller ID, listing ID, item number, currency, or numeric price. Keep that row out of change totals and report it separately if relevant.
