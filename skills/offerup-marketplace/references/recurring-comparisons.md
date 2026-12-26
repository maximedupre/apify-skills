# Recurring comparisons

The Actor retains validated search observations in the named key-value store `offerup-marketplace-observations`, under `OBSERVATIONS`. Repeat runs in the same Apify account with that store intact. Direct listing lookups do not use this history. Run observations sequentially to avoid competing updates to shared history.

Comparison scope includes the effective search, location, and filters. Changing those settings can establish a separate baseline. Keep `comparisonFields` consistent when comparing reports; it selects listing fields such as `price`, `title`, or `vehicle.mileage`. Omit it or use an empty array to compare all listing attributes. Tracking fields cannot be selected.

| `tracking.change` | Interpretation |
| --- | --- |
| `new` | First validated observation within this search scope. |
| `unchanged` | Selected listing attributes match the retained observation. |
| `updated` | Selected attributes differ; inspect `tracking.changedFields`. |
| `absent` | A complete successful scan no longer found the listing in this search. |
| `reappeared` | A previously absent listing was observed again. |

`tracking.firstSeenAt` records the first validated observation, `lastSeenAt` the latest validated presence, and `comparedAt` the comparison time. Missing tracking means the row did not support a validated comparison.

Absence requires a complete successful scan. A cap, interruption, or incomplete detail validation can prevent absence detection. An absent row contains the last saved listing details, so its price and availability are historical. Absence does not establish deletion or sale: a listing may simply fall outside the search. Use `maxItems: 0` only when a full scan fits the task's budget; consult the [pricing tab](https://apify.com/maximedupre/offerup-marketplace/pricing?fpr=qn4m5w) before planning recurring scans.
