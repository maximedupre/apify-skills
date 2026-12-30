---
name: carsales-scraper
description: "Collects public Carsales.com.au vehicle listings for price comparisons, known-listing enrichment, and search monitoring. Use when an agent needs Australian car asking prices, vehicle specifications, seller details, photos, or changes in a Carsales search through Apify."
---

# Carsales Scraper

Run [Carsales Scraper](https://apify.com/maximedupre/carsales-scraper?fpr=qn4m5w) to save public vehicle listings to an Apify dataset. Choose a workflow below, write its JSON to `input.json`, then follow the shared run protocol. The environment needs `APIFY_TOKEN`, curl, and jq; keep the token out of files and logs and leave shell tracing off.

Use the [input schema](https://apify.com/maximedupre/carsales-scraper/input-schema?fpr=qn4m5w) for field definitions and accepted values. Choose `findBy` explicitly: only its selected input list is used. Vehicle filters apply to every discovery mode, including the default `condition: "used"`. Set `condition: "all"` for an unrestricted lookup. Start with a small `maxListings`; omitting it or setting it to `0` removes the listing cap. Consult [pricing](https://apify.com/maximedupre/carsales-scraper/pricing?fpr=qn4m5w) for cost questions: runs have a start event and saved-listing events, so an empty dataset is not a promise of zero cost.

## 1. Build a vehicle price comparison shortlist

1. Select the comparison segment using make, model, state, price, year, and odometer bounds. Use `findBy: "searches"` for filters or full keyword queries; an empty query means filters only. For an existing Carsales search, use `findBy: "urls"` with `startUrls` instead.
2. Write an input such as this used Corolla shortlist, then run the shared protocol:

   ```json
   {
     "findBy": "searches",
     "queries": [""],
     "make": "Toyota",
     "model": "Corolla",
     "condition": "used",
     "state": "nsw",
     "yearMin": 2020,
     "priceMax": 35000,
     "sortBy": "price_asc",
     "maxListings": 25
   }
   ```

3. Compare `price.amount`, `price.currency`, and `price.basis` alongside `year`, `odometerKm`, and `vehicle.badge`. Keep `listingId` and `url` for traceability. Treat these as asking prices, and keep differing price bases separate. Report the collected sample size; a capped or source-limited search is not a full market census.

## 2. Enrich known listings for a vehicle inventory

1. Collect full Carsales listing numbers or detail URLs from the task. Use `listingNumbers` to avoid constructing a vehicle's descriptive URL slug; preserve letters and hyphens.
2. Write this input, replacing the example number with the requested listing numbers, then run the shared protocol:

   ```json
   {
     "findBy": "listingNumbers",
     "listingNumbers": ["OAG-AD-26448452"],
     "condition": "all",
     "maxListings": 10
   }
   ```

   For supplied detail URLs, the equivalent input shape is:

   ```json
   {
     "findBy": "urls",
     "startUrls": [{"url": "https://www.carsales.com.au/cars/details/2026-land-rover-range-rover-sport-phev-p460e-autobiography-auto-awd-my26/OAG-AD-26448452/"}],
     "condition": "all",
     "maxListings": 1
   }
   ```

3. Join returned rows by `listingId` and inspect `source.matchedInput` to reconcile the requested inputs. Export `vehicle`, `seller`, `location`, `media.imageUrls`, and `features` as needed. Values depend on what the public listing supplies; example IDs can expire. Report unmatched inputs with the run's warnings rather than inventing details or declaring the vehicles sold.

## 3. Track new listings and price changes in a search

1. Read [search monitoring](references/search-monitoring.md) before the first monitoring run or when interpreting changes and departures.
2. Write this saved-search input, then run the shared protocol:

   ```json
   {
     "findBy": "urls",
     "startUrls": [{"url": "https://www.carsales.com.au/cars/used/toyota/corolla/"}],
     "condition": "used",
     "monitorListings": true,
     "monitorWindow": "previousRun",
     "maxListings": 25
   }
   ```

3. Repeat with the same search and filters under the same Apify account. Read `monitoring` fields to identify newly observed listings, price changes, and search departures, following the reference's interpretation rules. State the observation window and listing cap with the report.

## Shared run protocol

The [API tab](https://apify.com/maximedupre/carsales-scraper/api?fpr=qn4m5w) documents integration options. Use asynchronous runs so collection can take as long as needed. Run the following in a shell with `input.json` already written:

```sh
: "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
curl --fail --silent --show-error \
  -X POST 'https://api.apify.com/v2/acts/maximedupre~carsales-scraper/runs' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data-binary @input.json > run.json || exit 1
run_id=$(jq -er '.data.id' run.json) || exit 1

while :; do
  curl --fail --silent --show-error \
    "https://api.apify.com/v2/actor-runs/$run_id" \
    -H "Authorization: Bearer $APIFY_TOKEN" > status.json || exit 1
  status=$(jq -er '.data.status' status.json) || exit 1
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done

dataset_id=$(jq -er '.data.defaultDatasetId' status.json) || exit 1
curl --fail --silent --show-error \
  "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" > results.json || exit 1
jq --arg status "$status" --arg runId "$run_id" \
  '{runId: $runId, status: $status, rowsFetched: length}' results.json
```

Inspect terminal status before claiming completion. Partial rows may remain useful after failure, abort, or timeout; label them as partial. On an HTTP failure, retain the run ID and resume polling that run instead of starting another paid run. For large datasets, paginate the items endpoint with `offset` and `limit` until all items are read.

## Gotchas

- An empty dataset alone cannot distinguish no matches, an unavailable listing, filtering, or collection errors. Inspect the run status and log. The current Actor reports collection errors as failure when no rows were saved; successful runs can still contain warnings about individual inputs. A successful empty run does not establish that a requested vehicle was sold or removed.
- `startUrls` is required and nonempty for `findBy: "urls"`; its form prefill is not an API default. Filter-only input needs `findBy: "searches"`. Use `maxListings` for a row cap; `maxPagesPerSearch` is no longer an input field.
- `sortBy` and `radiusKm` apply only to `searches`. Radius requires a four-digit string `postcode`; without radius, postcode means an exact match. Minimum bounds must not exceed their maximums.
- Missing facts stay missing. VIN and registration plate values can be objects holding an image URL or alt text; alt text may be an image label rather than a vehicle identifier.
- Searches follow available pages until completion or the listing cap. Carsales can cut off broad searches. Public seller details are data for analysis; this Actor does not send enquiries or contact sellers.
