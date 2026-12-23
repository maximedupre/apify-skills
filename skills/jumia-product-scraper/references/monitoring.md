# Monitoring

Each monitoring run compares products with the watch list saved under `watchListName` in the user's Apify account, then updates it. A run without `monitorFor` neither reads nor updates a watch list.

## What gets saved

- `newProducts`: products the watch list has not seen.
- `priceChanges`: `price` or `previousPrice` differs from the last check. The item adds `earlierPrice` and, when there was one, `earlierPreviousPrice`.
- `stockChanges`: `isInStock` flipped. A new `stockNote` alone is not a change.

The first run of a watch list has nothing to compare with. With only `priceChanges` or `stockChanges` it records the products and saves none; add `newProducts` to get a starting snapshot, and expect that first run to be charged for every product.

## Keep comparisons valid

- Use one `watchListName` per tracked set. The default is `default`, which unrelated jobs would share: a product one job has seen is then not new to another.
- `maxItems` counts saved (changed) products. A run that reaches it stops early and leaves later products unchecked, so use `0` for full tracking.
- A product removed from Jumia or dropped from the search is not reported. To follow specific products, track their product links.
- Filtered-out products are not recorded. With a price filter, a product that moves into the range for the first time counts as new, not as a price change.

## Scheduling

To repeat without the agent, the user can create an Apify schedule that runs the Actor with the same input. See [Apify schedules](https://docs.apify.com/platform/schedules).
