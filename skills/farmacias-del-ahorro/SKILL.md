---
name: farmacias-del-ahorro
description: "Searches Farmacias del Ahorro products in Mexico and collects listed prices and catalog details. Use when an agent needs a pharmacy price snapshot, product discovery by keyword, or price comparisons across saved runs."
---

# Farmacias del Ahorro Scraper

Run the [Actor](https://apify.com/maximedupre/farmacias-del-ahorro?fpr=qn4m5w) with curl and an existing `APIFY_TOKEN` environment variable. Keep the token out of saved files and logs; turn off shell tracing before using it. Commands below also use `jq` and a writable working directory for run artifacts.

## Collect a product price snapshot

1. Choose specific product names or Spanish search phrases. Write this example to `input.json`, replacing the phrases and limit for the request:

   ```json
   {"keywords":["paracetamol","ibuprofeno"],"maxItems":20}
   ```

   The [input schema](https://apify.com/maximedupre/farmacias-del-ahorro/input-schema?fpr=qn4m5w) defines both fields: `keywords` is a required nonempty array of nonblank strings; `maxItems` is an optional nonnegative integer limiting unique products across all searches. Omit it or use `0` to remove that cap. Each keyword still covers at most 2,500 search positions. Exact duplicate keywords are searched once. For costs, consult [pricing](https://apify.com/maximedupre/farmacias-del-ahorro/pricing?fpr=qn4m5w); charges include run start and each saved product, so an empty result can still cost money.
2. Execute the shared **Run and retrieve results** procedure below. Continue only after recording the terminal status and saving the dataset.
3. Return matching `name`, `url`, `price`, and `currency` when supplied, with the input and collection time. Include `brand`, `sku`, `productId`, and listed stock details when useful. Review product names and pack sizes before comparing prices: keyword results can include related products. Report an empty dataset as no saved matches for that run.

## Compare prices across saved runs

1. Read [snapshot comparison](references/snapshot-comparison.md) when tracking changes; it defines product matching and missing-data handling.
2. Create a fresh working directory and write `input.json`, using the same phrases and limit as the baseline. Example:

   ```json
   {"keywords":["protector solar"],"maxItems":100}
   ```

3. Execute **Run and retrieve results**. Preserve `input.json`, `run.json`, `products.json`, and the collection time alongside the baseline snapshot.
4. Match products and calculate changes as described in the reference. Deliver old and new prices with currency and product links, plus unmatched products and run limitations. Finish with a comparison traceable to both snapshots.

## Run and retrieve results

1. Start an asynchronous run using the JSON input file:

   ```sh
   : "${APIFY_TOKEN:?APIFY_TOKEN must be set}"
   curl --fail-with-body --silent --show-error \
     -X POST 'https://api.apify.com/v2/acts/maximedupre~farmacias-del-ahorro/runs' \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H 'Content-Type: application/json' \
     --data-binary @input.json -o run.json
   run_id=$(jq -er '.data.id | select(type == "string" and length > 0)' run.json)
   ```

2. Poll until the run reaches a terminal status. These commands have no overall run deadline, so long runs remain supported:

   ```sh
   while :; do
     curl --fail-with-body --silent --show-error \
       "https://api.apify.com/v2/actor-runs/$run_id" \
       -H "Authorization: Bearer $APIFY_TOKEN" -o run.json || break
     status=$(jq -er '.data.status' run.json) || break
     case "$status" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 5
   done
   jq '{runId: .data.id, status: .data.status, message: .data.statusMessage}' run.json
   ```

   If a curl or JSON parsing command fails, stop and resolve that error before continuing. For a failed POST with an uncertain response, check whether a run was created before resubmitting to avoid duplicate charges. A polling error is not a terminal run status; resume GET polling with the same `run_id`. See the [API tab](https://apify.com/maximedupre/farmacias-del-ahorro/api?fpr=qn4m5w) for integration details.
3. After a terminal status, fetch the default dataset:

   ```sh
   dataset_id=$(jq -er '.data.defaultDatasetId | select(type == "string" and length > 0)' run.json)
   curl --fail-with-body --silent --show-error \
     "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o products.json
   jq 'length' products.json
   ```

   Validate that `products.json` is a JSON array. For large datasets, retrieve additional pages with `offset` and `limit` until a page is shorter than the requested limit, and combine them. Label results from `FAILED`, `ABORTED`, or `TIMED-OUT` runs as partial. Even on `SUCCEEDED`, review run warnings for incomplete searches, missing enrichment, saving failures, and page limits before claiming coverage.

## Gotchas

- Products are saved once across all keywords, using `productId`, then `sku`, then `url` for identity. The retained `keyword` and `rank` describe one match; they do not capture every matching phrase. Sort by `rank` within a keyword when search order matters; dataset order can differ and ranks can have gaps.
- Optional details stay absent when unavailable. Preserve missing `currency`, stock, and boolean flags as unknown. `previousPrice` can equal `price`; it does not automatically imply a discount.
- `stock.quantity` and `stock.availability` are separate catalog values and can disagree. Neither confirms branch inventory or delivery to an address. Searches cover the Mexico product catalog; there are no location, product-URL, or branch filters in the public input.
- A cap or the per-keyword page limit can exclude products. Narrow broad terms when the run reports the page limit; avoid calling any keyword search a complete catalog export.
