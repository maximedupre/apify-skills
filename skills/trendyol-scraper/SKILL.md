---
name: trendyol-scraper
description: "The Trendyol Scraper Actor collects public Trendyol listings, prices, sellers, seller business emails, product images, reviews, and answered questions across Trendyol storefronts. Use when comparing Trendyol seller offers, exporting a product catalog, tracking listing changes, finding Trendyol seller contact details, or collecting customer review text for known products."
---

# Trendyol Scraper

Choose a workflow below and save its JSON input as `input.json` in the task's working directory. Use the [input schema](https://apify.com/maximedupre/trendyol-scraper/input-schema?fpr=qn4m5w) for field choices and bounds. Check [pricing](https://apify.com/maximedupre/trendyol-scraper/pricing?fpr=qn4m5w) before running when cost matters. Product rows, reviews, answered questions, seller websites, and seller emails have separate charges.

## Run the Actor

Use plain curl and jq. Run the block in Bash with `APIFY_TOKEN` set in the environment. Keep the token out of files and reports. For a new run, leave `run_id` empty in the block. To resume polling or download after an interruption, paste the previously printed run ID into `run_id=''` and rerun the block. With an existing run ID, the block skips the POST, needs no input file, and downloads from the first page after the run succeeds.

```bash
(
  set -euo pipefail
  : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
  api=https://api.apify.com/v2
  auth="Authorization: Bearer $APIFY_TOKEN"
  run_id=''

  if [[ -z "$run_id" ]]; then
    run=$(curl -fsS -H "$auth" -H 'Content-Type: application/json' \
      --data-binary @input.json \
      -X POST "$api/acts/maximedupre~trendyol-scraper/runs")
    run_id=$(jq -er '.data.id' <<< "$run")
  fi
  printf 'Apify run ID: %s\n' "$run_id" >&2

  while true; do
    run=$(curl -fsS -H "$auth" "$api/actor-runs/$run_id")
    status=$(jq -er '.data.status' <<< "$run")
    case "$status" in
      SUCCEEDED) break ;;
      FAILED|ABORTED|TIMED-OUT)
        printf 'Run %s ended with status %s\n' "$run_id" "$status" >&2
        exit 1 ;;
      *) sleep 10 ;;
    esac
  done

  dataset_id=$(jq -er '.data.defaultDatasetId' <<< "$run")
  rows=$(mktemp .trendyol-rows.XXXXXX)
  output="$rows.json"
  trap 'rm -f -- "$rows" "$output"' EXIT
  offset=0
  while true; do
    page=$(curl -fsS -H "$auth" \
      "$api/datasets/$dataset_id/items?format=json&limit=100&offset=$offset")
    count=$(jq -er 'if type == "array" then length else error("Expected a JSON array") end' <<< "$page")
    if (( count == 0 )); then
      break
    fi
    jq -c '.[]' <<< "$page" >> "$rows"
    offset=$((offset + count))
  done
  jq -s '.' "$rows" > "$output"
  mv -- "$output" items.json
)
```

The download advances by the number of rows returned and stops at an empty page. See the [API tab](https://apify.com/maximedupre/trendyol-scraper/api?fpr=qn4m5w).

## Compare offers or export a catalog search

1. Set the search terms and the `storefront` list for the markets the user wants. Use `maxProductsPerMarket` to cap rows for each storefront. Set `maxItems` for the total row limit and `maxProductsPerSource` for each search term. This example samples Turkish best sellers.

   ```json
   {"resultType":"products","target":"search","searchQueries":["koşu bandı"],"storefront":["turkey"],"sort":"best_seller","maxProductsPerSource":15,"maxItems":15}
   ```

2. Follow **Run the Actor**.
3. Select rows with `recordType: "product"`. For a seller comparison, include `name`, `productUrl`, `sellerName`, `price`, and `currency` when present. For a catalog export, write one row per listing in the requested format and keep `productId` and `productUrl` so the entries can be traced to Trendyol. Keep separate listings for the same `productId` so distinct offers remain visible. If the export includes `images`, apply the placeholder correction in [Gotchas](#gotchas) before writing it.

## Track changes in a search

1. Read [listing change tracking](references/listing-changes.md) when planning repeated checks or interpreting their results. Set the search and storefront. Use this input for a small check of Turkish exercise-bike listings.

   ```json
   {"resultType":"products","target":"search","searchQueries":["kondisyon bisikleti"],"storefront":["turkey"],"sort":"best_seller","maxItems":15,"changesOnly":true}
   ```

2. Follow **Run the Actor** for the first check and again at each requested check.
3. Report the listing and `changeType` for each tracked change. For `changed` rows, include `changedFields` and the current values when present. If the dataset is empty, report that the run reported no tracked changes. If the dataset reaches `maxItems`, say that the run reached the row limit and some listings may still need checking, including listings that may be missing.

## Collect reviews for known products

1. Replace the example ID with the Trendyol product IDs the user wants. Set `maxItems` to cap review rows across the run.

   ```json
   {"resultType":"customer_reviews","reviewTarget":"product_ids","productIds":["145294935"],"storefront":["turkey"],"reviewOrder":"newest","maxItems":20}
   ```

2. Follow **Run the Actor**.
3. Use rows with `recordType: "review"` and group them by `productId`. Include the review rating, text, and shown date when available. For newest-first results, Trendyol orders reviews by the time they were last changed.

## Find seller contact details

1. Set a search, category, or store source for the sellers the user wants. Turn on `sellerContactEmails`, and `sellerWebsites` when the user also wants the website link. Each added email and website has its own charge, so keep `maxItems` small.

   ```json
   {"resultType":"products","target":"search","searchQueries":["el yapımı sabun"],"storefront":["turkey"],"maxItems":10,"sellerWebsites":{"enabled":true},"sellerContactEmails":{"enabled":true,"maxPerProduct":3}}
   ```

2. Follow **Run the Actor**.
3. Group product rows by `sellerName`. Report `sellerWebsite`, `sellerContactEmails`, `sellerAddress`, `sellerCity`, and `sellerCountry` when present. Many sellers have no website, so an empty email field is a normal result and not a run failure.

## Gotchas

- The Actor skips Trendyol's standard placeholder when it reads a product. For an image export that includes older datasets or `removed` rows, exclude the exact URL `https://cdn.dsmcdn.com/sfweb-pdp/images/product-placeholder-v2.jpeg` because those rows can carry an older image list. Keep the remaining URLs in order.
- A row limit caps output. The source can run out before the limit, and overlapping inputs can find the same listing. Only the first match can produce a row, even if change tracking skips it.
- `storefront` is a list, such as `["turkey"]`. A plain text value makes the run save no rows.
- In Products mode, enable `reviews` or `questionsAndAnswers` only when the user needs the extra data. Set each enabled option's `maxPerProduct` to cap those nested results.

[Trendyol Scraper Store page](https://apify.com/maximedupre/trendyol-scraper?fpr=qn4m5w)
