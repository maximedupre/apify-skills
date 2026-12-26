---
name: offerup-marketplace
description: "Collects public OfferUp listings for local sourcing and asking-price comparisons. Use when an agent needs OfferUp keyword searches, search or category URL exports, listing URL or ID lookups, or recurring listing-change monitoring."
---

# OfferUp Scraper

Run [OfferUp Scraper](https://apify.com/maximedupre/offerup-marketplace?fpr=qn4m5w) to collect public listings without an OfferUp login. Use the [input schema](https://apify.com/maximedupre/offerup-marketplace/input-schema?fpr=qn4m5w) to check any input field before adding it. Check [pricing](https://apify.com/maximedupre/offerup-marketplace/pricing?fpr=qn4m5w) for cost questions and the [API tab](https://apify.com/maximedupre/offerup-marketplace/api?fpr=qn4m5w) for platform options.

## Run and retrieve results

1. Choose a workflow below and save its JSON as `input.json`. Supply `discoveryMethod` and its matching array explicitly: form prefills are not API defaults. Use a positive `maxItems` to bound the number of saved listings across the run; omission or zero allows all available results.
2. With `APIFY_TOKEN` available in the environment, run these commands in a private working directory. Keep the token out of logs and shared files; avoid shell tracing.

   ```sh
   set -eu
   : "${APIFY_TOKEN:?APIFY_TOKEN must be set}"
   curl --fail-with-body --silent --show-error \
     -X POST 'https://api.apify.com/v2/acts/maximedupre~offerup-marketplace/runs' \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H 'Content-Type: application/json' \
     --data-binary @input.json > run.json
   run_id=$(jq -er '.data.id' run.json)

   while :; do
     curl --fail-with-body --silent --show-error \
       "https://api.apify.com/v2/actor-runs/$run_id" \
       -H "Authorization: Bearer $APIFY_TOKEN" > status.json
     status=$(jq -er '.data.status' status.json)
     case "$status" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
       *) sleep 5 ;;
     esac
   done

   dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
   curl --fail-with-body --silent --show-error \
     "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   jq '{status: .data.status, statusMessage: .data.statusMessage}' status.json
   jq 'length' items.json
   ```

3. Check both the terminal status and `items.json`. A failed or interrupted run may have partial results; report that limitation. A successful run with no rows means no listings were saved, so inspect the status message and run logs before presenting a market conclusion. If an HTTP request fails, retain the run ID and resume polling that run rather than creating duplicate paid runs. Polling has no local time limit; the run's platform settings still apply.
4. Report listing IDs, asking prices, currency, and relevant public details. Every row requires `listingId`, `title`, `price`, and `currency`; other fields may be absent. Deduplicate combined exports by `listingId`.

## Compare local asking prices

1. Choose keywords for comparable items and one search location. This example collects up to 25 bicycle listings near Seattle:

   ```json
   {"discoveryMethod":"keywords","keywords":["bicycle"],"zipCode":"98101","radiusMiles":20,"maxPrice":500,"sortBy":"priceAsc","maxItems":25}
   ```

2. Run the shared protocol. Use separate runs when keywords need different filters, because all keywords in one run share the same filters.
3. Compare `price` by title, condition, and location. Treat prices as asking prices, not completed sales. Include the sample size and missing condition data in the comparison.

## Export an existing search or category

1. Use a public OfferUp search, category, or explore URL to preserve the intended search. This example adds a shared price ceiling:

   ```json
   {"discoveryMethod":"searchUrls","searchUrls":[{"url":"https://offerup.com/search?q=desk"}],"maxPrice":150,"maxItems":20}
   ```

2. Run the shared protocol. Shared input filters override matching URL settings. Set a location explicitly when the search area matters; otherwise OfferUp chooses it.
3. Summarize the matching listings with IDs and available public locations. `rank` is the source search position before skips and filters, so gaps are expected.

## Enrich a shortlist of listing IDs

1. Use listing IDs or public `/item/detail/` URLs from an existing shortlist. This example uses a previously collected listing ID; replace it with a current shortlist ID if it is no longer available:

   ```json
   {"discoveryMethod":"listings","listings":["67c0753b-074a-38cd-8e60-2f006fb150d2"],"maxItems":1}
   ```

2. Run the shared protocol. Direct lookups request available listing details automatically; search filters do not apply to this method.
3. Join returned rows to the shortlist using `listingId`. Review `description`, `photos`, `seller`, and `vehicle` when present. An omitted row or field is unavailable evidence, not proof of a sale or a negative seller attribute.

## Monitor listing changes across repeated searches

1. Read [recurring comparisons](references/recurring-comparisons.md) when tracking price changes, disappearance, or reappearance. It explains the retained observations and the limits of absence evidence.
2. Use the same search and filters on each run. This example tracks price changes for bicycles:

   ```json
   {"discoveryMethod":"keywords","keywords":["bicycle"],"zipCode":"98101","comparisonFields":["price"],"maxItems":0}
   ```

3. Run the shared protocol for each observation. Unlimited scans can cost more; a positive cap bounds saved rows but prevents reliable absence detection when it stops the scan.
4. Report `tracking.change`, `tracking.changedFields`, and observation timestamps. Separate rows lacking `tracking` from validated comparisons.

## Gotchas

- Use only the array matching `discoveryMethod`; fields for other methods are ignored.
- Choose one location input: `zipCode`, `cityLocation`, or `coordinates`. `radiusMiles` needs a location in the input or search URL because distances need a search center.
- Optional details are requested for all methods. Valid search rows can survive detail failures, so fields such as seller ratings and vehicle mileage are not guaranteed. Photos remain source URLs.
- Delivery, date, and price-drop filters require confirming public data. Missing facts can exclude rows; narrow filters can produce an empty dataset.
- Each run saves a listing only once, even when multiple submitted searches match it. `maxItems` includes retained absence rows as well as current matches.
