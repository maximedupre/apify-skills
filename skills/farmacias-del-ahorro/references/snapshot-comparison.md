# Snapshot comparison

1. Retain the original snapshots, run statuses, collection times, and inputs. Matching inputs make coverage easier to compare, but catalog search ordering can change between runs.
2. Match by `productId` when available in both snapshots, otherwise by `sku`, then exact `url`. Flag ambiguous matches for review rather than merging different pack sizes or variants by name.
3. Compare `price` only when both records contain numeric prices and the same explicit `currency`. Put missing-currency or changed-currency pairs in a separate unresolved group.
4. Calculate absolute change as new price minus old price. Calculate percentage change as 100 times absolute change divided by old price only when the old price is greater than zero. Round only for display and retain the original numbers for calculation.
5. Report new and missing matches separately from price changes. An unmatched product can reflect the search cap, page limit, changed ranking, unreadable data, or partial run; it does not prove a product was introduced or discontinued.
6. Deliver a table with product identity, name, URL, old and new collection times, currency, old price, new price, absolute change, and percentage change when defined. Keep missing values explicit and include coverage limitations with the comparison.
