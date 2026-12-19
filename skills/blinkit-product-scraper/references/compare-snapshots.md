# Compare two snapshots

Run this with the rows of the earlier run in `before.json` and of the later run in `after.json`. It matches rows by keyword or link, product, and delivery location.

```bash
jq -n --slurpfile b before.json --slurpfile a after.json '
  def key: [.keywordOrLink, .productId, .deliveryLocation.latitude, .deliveryLocation.longitude] | tojson;
  def byKey: map({key: key, value: .}) | from_entries;
  def brief: {productId, name, packSize, locality: .deliveryLocation.locality, city: .deliveryLocation.city, keywordOrLink};
  ($b[0] | byKey) as $old | ($a[0] | byKey) as $new |
  {
    changed: [$new | to_entries[] | .value as $n | $old[.key] | select(. != null) as $o
      | select($o.sellingPrice != $n.sellingPrice or $o.inStock != $n.inStock)
      | ($n | brief) + {priceBefore: $o.sellingPrice, priceAfter: $n.sellingPrice,
          inStockBefore: $o.inStock, inStockAfter: $n.inStock}],
    appeared: [$new | to_entries[] | select($old[.key] == null) | .value | brief + {sellingPrice, inStock}],
    disappeared: [$old | to_entries[] | select($new[.key] == null) | .value | brief + {sellingPrice, inStock}]
  }'
```

## Read the result

- **`changed`:** report price changes and stock changes separately. Report a change to or from a `null` price as a stock or listing change.
- **`appeared` and `disappeared`:** find the cause before you report one. Check in this order:
  1. The run without the row (`before` for `appeared`, `after` for `disappeared`) is incomplete, as `SKILL.md` defines it, or its log says that the location or link was skipped: the data is missing, so there is no change to report.
  2. The input has a filter: a product that stops or starts passing it disappears or appears while Blinkit still lists it. `inStockOnly` does this on a stock change, and `minPrice` or `maxPrice` on a price change. For a product link, the log line "none of them match your filters" confirms it.
  3. The input has a keyword, or a category, collection, or search link, with a product limit: the product can have moved past the limit. For later snapshots of fixed products, use product links built from their `productId` values.
  4. None of these apply: Blinkit listed the product in only one of the two runs.
- **A whole location in both lists:** Blinkit placed the same area at other coordinates. Use the coordinates from `deliveryLocation` as input from now on, and start a new first snapshot.
