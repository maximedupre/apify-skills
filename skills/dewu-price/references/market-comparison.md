# Compare Dewu and POIZON Russia prices

## Match the size

Compare the lowest Dewu ask with the POIZON Russia offers of the `lowestAskSize` size:

```bash
jq 'map(. as $p | {title, styleCode, productUrl, poizonUrl: .poizon.productUrl,
  lowestAskSize, lowestAskPriceCny, askPriceIncludesTax, lowestAskPriceBeforeTaxCny,
  sameSizeOffers: [.sizes[]? | select(.size != null and .size == $p.lowestAskSize)
    | {color, otherOptions, sizeEu, sizeRu,
       offers: ([.poizonOffers[]? | {priceRub, offerType, deliveryOptions}] | sort_by(.priceRub))}]})' items.json
```

- When `sameSizeOffers` has several entries, they differ by color or another option, such as the original box. Dewu does not state which option has the lowest ask, so show the options.
- When `sameSizeOffers` has no offers, report that no same-size comparison is possible. `poizon.startingPriceRub` can belong to another size, so use it only as a general price level.
- For any other size, give the range from `lowestAskPriceCny` to `highestAskPriceCny` and the RUB offer, without a calculated difference.

## Use the same price basis

1. Get a current CNY to RUB rate from the user or a source that you can cite. The rows have no exchange rate.
2. Convert `lowestAskPriceCny`, and state whether it includes tax. When it does, `lowestAskPriceBeforeTaxCny` gives the price without tax.
3. Compare with the lowest `priceRub`, and name its `offerType` and delivery time. A cheaper offer can take longer to arrive.
4. Call the result a price difference, not a profit. The rows do not include shipping to the user, seller fees, or customs costs.
