---
name: flippa-listings-scraper
description: "Collects public Flippa business listings for acquisition shortlists, sold-listing comparisons, and repeat market snapshots. Use when an agent needs Flippa prices, monthly revenue or profit, public seller details, or listings from filtered Flippa search and category URLs."
---

# Flippa Business Listings Scraper

Collect public listing rows with `maximedupre~flippa-listings-scraper`. Choose a workflow below, save its example as `input.json`, and run the shared protocol. Use a fresh working directory for each run so its input, run metadata, and dataset stay together.

Consult the [input schema](https://apify.com/maximedupre/flippa-listings-scraper/input-schema?fpr=qn4m5w) for every input field's supported values before changing an example. The [Store page](https://apify.com/maximedupre/flippa-listings-scraper?fpr=qn4m5w) describes the Actor; the [API tab](https://apify.com/maximedupre/flippa-listings-scraper/api?fpr=qn4m5w) covers API integration. For cost questions, consult [pricing](https://apify.com/maximedupre/flippa-listings-scraper/pricing?fpr=qn4m5w): charges include a run start and each saved listing, including rows with incomplete details.

## 1. Build an acquisition shortlist

1. Translate the buyer's asset type, budget, and monthly financial targets into Search mode filters. Empty `queries` browses all matches for those filters; a keyword narrows them further.
2. Save this example as `input.json`, adapting the bounds to the task. Financial bounds are nonnegative whole USD amounts, and each minimum must be at most its maximum.

   ```json
   {
     "discoveryMethod": "search",
     "queries": [],
     "assetType": "saas",
     "listingStatus": "open",
     "maxPrice": 250000,
     "minMonthlyProfit": 1000,
     "verifiedRevenue": true,
     "sortBy": "profit_desc",
     "maxItems": 30
   }
   ```

3. Run the shared protocol. Compare `id`, `url`, `price`, `currency`, `monthlyRevenue`, `monthlyProfit`, `businessAgeMonths`, and public `seller` details where present.
4. Return a shortlist with links and the buyer's matching criteria. Mark missing values as unavailable and describe verification flags as Flippa's labels; the Actor does not independently audit businesses.

## 2. Compare recently sold businesses

1. Choose a comparable asset type or industry and use `listingStatus: "sold"`. Keep price, revenue, and profit bounds consistent with the businesses being compared.
2. Save this example as `input.json` to collect recently sold ecommerce listings.

   ```json
   {
     "discoveryMethod": "search",
     "queries": [],
     "assetType": "ecommerce",
     "listingStatus": "sold",
     "minPrice": 10000,
     "maxPrice": 500000,
     "sortBy": "price_asc",
     "maxItems": 50
   }
   ```

3. Run the shared protocol. Select rows with the financial fields needed for the comparison and report how many rows lack those fields.
4. Produce a comparison table with listing links, `status`, `price`, `currency`, and available financial metrics. Treat `profitMultiple` and `revenueMultiple` as source-reported values; explain any separately calculated multiple and its time basis. Some sold listings have no public detail page, so the dataset is a sample of available public data.

## 3. Capture a filtered market snapshot

1. Use URL mode when an existing Flippa search or category URL encodes the desired filters. Keep the URL's query parameters intact; Search mode controls are ignored in URL mode.
2. Save this example as `input.json`, replacing the URL with the target browse URL when supplied.

   ```json
   {
     "discoveryMethod": "urls",
     "startUrls": [
       {"url": "https://flippa.com/search?filter%5Bproperty_type%5D=saas"}
     ],
     "maxItems": 100
   }
   ```

3. Run the shared protocol and retain the dataset, exact input, run ID, and collection time.
4. For repeat snapshots or price-change tracking, read [snapshot comparison](references/snapshot-comparison.md) before comparing runs. For a single snapshot, deliver the rows with a note about the item limit and any warnings.

## Shared run protocol

Use Bash, `curl`, and `jq` with `APIFY_TOKEN` already supplied securely in the environment. Keep shell tracing off so the token stays private. No MCP setup is needed. The asynchronous API keeps polling separate from the run, so a client need not hold a connection open for its duration.

1. Start one run with the chosen JSON input. If the POST response is lost, check existing runs before submitting again, because a second POST can start another billable run.

   ```bash
   : "${APIFY_TOKEN:?APIFY_TOKEN must be set}"
   curl --fail-with-body --silent --show-error \
     --request POST \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     --header 'Content-Type: application/json' \
     --data-binary @input.json \
     'https://api.apify.com/v2/acts/maximedupre~flippa-listings-scraper/runs' \
     --output run.json
   run_id=$(jq -er '.data.id' run.json)
   ```

2. Poll that run until terminal status. There is no client-side polling deadline; preserve `run_id` to resume polling after an interruption. If a request fails, resolve the HTTP error and resume this run instead of starting another.

   ```bash
   while true; do
     curl --fail-with-body --silent --show-error \
       --header "Authorization: Bearer $APIFY_TOKEN" \
       "https://api.apify.com/v2/actor-runs/$run_id" \
       --output status.json || break
     status=$(jq -er '.data.status' status.json) || break
     case "$status" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
       *) sleep 5 ;;
     esac
   done
   jq '.data | {id, status, statusMessage, defaultDatasetId}' status.json
   ```

3. Confirm `status.json` contains a terminal status before fetching results. For `FAILED`, `ABORTED`, or `TIMED-OUT`, report the status and message and label any saved rows as partial. Even `SUCCEEDED` can include warnings or invalid-input soft stops: check the run log and inspect the row count before claiming completeness.
4. Fetch the default dataset. This example paginates to collect all saved rows, including when a larger `maxItems` is chosen. If any page fails, resume fetching before merging pages or presenting results.

   ```bash
   dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
   mkdir -p pages
   offset=0
   while true; do
     page_file="pages/$offset.json"
     curl --fail-with-body --silent --show-error \
       --header "Authorization: Bearer $APIFY_TOKEN" \
       "https://api.apify.com/v2/datasets/$dataset_id/items?format=json&offset=$offset&limit=1000" \
       --output "$page_file" || break
     count=$(jq -er 'if type == "array" then length else error("Expected dataset array") end' "$page_file") || break
     if [ "$count" -lt 1000 ]; then break; fi
     offset=$((offset + count))
   done
   ```

5. After every page succeeds and the final page contains fewer than 1,000 rows, merge with `jq -s 'add' pages/*.json > listings.json`. Report the run ID, terminal status, input scope, row count, and any missing fields or warnings relevant to the requested result.

## Gotchas

- Set a positive `maxItems` deliberately: omission or `0` removes the item limit. The form's prefilled value is not an API default. Available results, the run's time limit, and its charge limit can still stop collection.
- `maxItems` caps unique listings across the whole run. Listings are deduplicated by `id` across queries and URLs; earlier inputs may consume the limit before later inputs are reached.
- Zero in a financial bound means zero USD; omit the bound for an open range.
- `verifiedRevenue` and `verifiedTraffic` work only in Search mode. In URL mode, encode filters in `startUrls` and use full Flippa search or category browse URLs.
- `rank` is the position within a query or URL's results, not across the whole run. Detail requests can finish out of order, so dataset order is not search order.
- Optional financial, seller, and detail fields can be absent, including verification flags. Preserve absence as unknown rather than converting it to zero or `false`. Public search data can still be saved when a detail page is unavailable; no Flippa login is needed.
