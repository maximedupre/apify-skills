---
name: har
description: "Collects Texas homes for sale, for rent and recently sold from HAR.com, plus Texas real estate agents with phone, email and ratings. Use when an agent needs Texas listings by city, ZIP code or area, sold comps, rental prices, a lookup of a Texas street address or HAR.com link with taxes, schools and parcel number, or a list of Houston-area real estate agents."
---

# HAR.com Texas Real Estate Scraper

Choose one workflow per run. Adapt its JSON and save it as `input.json`. Every run needs `resultType` (`properties` or `agents`). The run ignores fields that belong to choices you did not pick. Check the [input schema](https://apify.com/maximedupre/har/input-schema?fpr=qn4m5w) for all filters and the [pricing page](https://apify.com/maximedupre/har/pricing?fpr=qn4m5w) for cost questions.

Always set `maxResults`. An empty or `0` value saves every available row, and you pay for each row.

## Run and fetch results

Run this Bash block with curl, jq and `APIFY_TOKEN` set in the environment. It starts [HAR.com Texas Real Estate Scraper](https://apify.com/maximedupre/har?fpr=qn4m5w) once. Keep the run ID so you can resume polling after an interruption without paying for a second run. See the [API tab](https://apify.com/maximedupre/har/api?fpr=qn4m5w) for endpoint details.

```bash
set -eu
: "${APIFY_TOKEN:?Set APIFY_TOKEN}"
api=https://api.apify.com/v2
request() {
  curl -fsS -H "Authorization: Bearer $APIFY_TOKEN" "$@"
}
run=$(request -X POST -H 'Content-Type: application/json' \
  --data-binary @input.json https://api.apify.com/v2/acts/maximedupre~har/runs)
runId=$(jq -er '.data.id' <<<"$run")
echo "Run $runId" >&2
while true; do
  run=$(request "$api/actor-runs/$runId")
  status=$(jq -er '.data.status' <<<"$run")
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 10 ;;
  esac
done
echo "$runId $status" >&2
dataset=$(jq -er '.data.defaultDatasetId' <<<"$run")
request "$api/datasets/$dataset/items?format=json" > "$runId.json"
jq -e 'if type == "array" then length else error("Expected rows") end' "$runId.json"
if [ "$status" != SUCCEEDED ]; then
  jq '.data | {status, statusMessage}' <<<"$run" >&2
  exit 1
fi
```

If the run fails, report its ID and status, and treat any rows as partial.

## Find homes for sale or rent in a Texas area

1. Put Texas cities, ZIP codes or areas such as `The Woodlands` in `locations`. Set `listingStatus` to `forSale` or `forRent`. For rentals, `minPrice` and `maxPrice` are monthly rent.
2. Add only the filters the user asked for, such as `maxPrice`, `minBedrooms`, `propertyTypes` or `listingFeatures`. Set `sortBy` (`newest`, `priceLowToHigh`, `priceHighToLow`, `largest`).
3. Run and fetch results. Show `address`, `city`, `zipCode`, `price`, `bedrooms`, `fullBathrooms`, `livingAreaSqft` and `url` for each row.

```json
{"resultType":"properties","propertySearchBy":"location","locations":["77002","Houston"],"listingStatus":"forSale","maxPrice":400000,"minBedrooms":3,"propertyTypes":["singleFamily"],"sortBy":"priceLowToHigh","maxResults":50}
```

For an exact neighborhood or map shape, the user can draw it on a HAR.com map search. Put that link in `searchUrls` as `[{"url":"..."}]` with `"propertySearchBy":"searchUrl"`. The run uses the filters, sort order and map area of the link.

## Pull sold comps for a price estimate

1. Set `listingStatus` to `soldLeased` and narrow `locations` to the subject's ZIP code. Match the subject with `propertyTypes`, bedroom and `minLivingArea`/`maxLivingArea` ranges.
2. Run and fetch results. Keep rows where `listingStatus` is `Sold`; leased rows hold monthly rent.
3. Report the median `price` and `pricePerSqft` with each comp's `address`, `closeDate` and `subdivision`. Say how many comps the estimate uses.

```json
{"resultType":"properties","propertySearchBy":"location","locations":["77494"],"listingStatus":"soldLeased","propertyTypes":["singleFamily"],"minBedrooms":3,"maxBedrooms":4,"minLivingArea":1800,"maxLivingArea":2600,"maxResults":40}
```

## Look up specific homes by address or link

1. For a street address, set `"propertySearchBy":"address"` and list full Texas addresses in `addresses`. It works for homes on or off the market. For HAR.com home links, set `"propertySearchBy":"propertyUrl"` and pass `propertyUrls` as `[{"url":"https://www.har.com/homedetail/..."}]`.
2. Turn on `includeParcelNumber` only when the user needs the parcel number (APN): each one has its own charge.
3. Run and fetch results. Report `listingStatus` to say whether the home is listed now. Give `totalTaxRate`, `marketValues`, `appraisalHistory`, `schools` and `homeValuations` when the user asks about taxes, value or schools.

```json
{"resultType":"properties","propertySearchBy":"address","addresses":["1234 Main St, Houston, TX 77002"],"includeParcelNumber":true,"maxParcelNumbersPerProperty":1,"maxResults":5}
```

An address or link that HAR.com cannot find saves no row. Report it as not found and do not guess its data.

## Build a list of real estate agents

1. Set `"resultType":"agents"`. Use `"agentSearchBy":"location"` with `locations` (Texas cities or ZIP codes), `"directory"` for the whole Texas directory, or `"profileUrl"` with `agentProfileUrls` as `[{"url":"..."}]`.
2. For location and directory searches, narrow with `agentName`, `agentBrokerage`, `minAgentRating`, `ratedAgentsOnly`, `platinumOnly`, `withEmailOnly`, `withPhoneOnly` or `minSoldCount`.
3. Run and fetch results. Show `name`, `phone`, `email`, `brokerage.name`, `rating`, `ratingCount`, `listingCounts.sold` and `profileUrl`.

```json
{"resultType":"agents","agentSearchBy":"location","locations":["Houston"],"withEmailOnly":true,"minAgentRating":4.5,"minSoldCount":5,"maxResults":100}
```

## Gotchas

- A row leaves out a field when HAR.com does not show it. Treat a missing field as unknown, not as zero or false.
- `price` means asking price, monthly rent or final sold price, by `listingStatus`. Check the status before you compare prices across rows.
- `minBathrooms` and `maxBathrooms` count full bathrooms only. Use `requireHalfBathroom` for half baths.
- Lot size filters are in square feet. One acre is 43,560 sq ft.
- `rank` exists only for location searches and search links. It is the position in HAR.com results.
