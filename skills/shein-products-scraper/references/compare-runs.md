# Compare two runs

Compare the rows of an older run (`old.json`) with a newer run (`new.json`) of the same product IDs.

```bash
jq -n --slurpfile old old.json --slurpfile new new.json '
  def by_id: map({key: .productId, value: .}) | from_entries;
  def sizes: [.sizeOptions[]? | select(.stock != null) | {key: .size, value: .stock}] | from_entries;
  ($old[0] | by_id) as $o | ($new[0] | by_id) as $n
  | {
      changed: [
        $n[] | . as $now | $o[.productId] | values | . as $before
        | ($before | sizes) as $bs | ($now | sizes) as $ns
        | {
            productId: $now.productId,
            name: $now.name,
            oldPrice: $before.currentPrice,
            newPrice: $now.currentPrice,
            wasInStock: $before.isInStock,
            isInStock: $now.isInStock,
            soldOutSizes: [$ns | to_entries[] | select(.value == 0 and ($bs[.key] // 0) > 0) | .key],
            restockedSizes: [$ns | to_entries[] | select(.value > 0 and $bs[.key] == 0) | .key]
          }
        | select(.oldPrice != .newPrice or .wasInStock != .isInStock
            or (.soldOutSizes + .restockedSizes | length) > 0)
      ],
      missingFromNew: [$o | keys[] | select($n[.] == null)],
      onlyInNew: [$n | keys[] | select($o[.] == null)]
    }'
```

How to read the result:

- **`changed`** has only the products with a different price, a different stock status, or a size that sold out or came back.
- **A product in `missingFromNew` is not proof that it was removed.** Read the log of the newer run. `No SHEIN product with a price was found` means that the US store does not sell it now. `SHEIN did not give the data` means that the read failed: run that ID again.
- **A lower stock number is not a sales count.** Sellers add stock between runs, so the command reports only changes to and from 0.
- **A price change can be a short promotion.** Check `promotions[].endsAt` in both rows before you call it a new regular price.
