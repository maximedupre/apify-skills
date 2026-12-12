---
name: allegro-scraper
description: "Collects public Allegro offers, seller profiles and product reviews. Use when an agent needs to compare prices across sellers, check a product or offer URL, match an EAN or GTIN, find published seller contacts or summarize buyer feedback on Allegro."
---

# Allegro Scraper

Choose one workflow per run. Adapt its JSON and save it as `input.json`. Check the [input schema](https://apify.com/maximedupre/allegro-scraper/input-schema?fpr=qn4m5w) for additional filters and the [pricing page](https://apify.com/maximedupre/allegro-scraper/pricing?fpr=qn4m5w) for row and seller contact charges.

Set `maxItems` per input and `maxTotalItems` across the run. Zero or an omitted limit leaves that scope uncapped.

## Run and fetch results

Run this Bash block with curl, jq and `APIFY_TOKEN` set in the environment. It starts [Allegro Scraper](https://apify.com/maximedupre/allegro-scraper?fpr=qn4m5w) once. Keep the run ID so you can resume polling after an interruption without paying for a second run. See the [API tab](https://apify.com/maximedupre/allegro-scraper/api?fpr=qn4m5w) for endpoint details.

```bash
set -eu
: "${APIFY_TOKEN:?Set APIFY_TOKEN}"
api=https://api.apify.com/v2
request() {
  curl -fsS -H "Authorization: Bearer $APIFY_TOKEN" "$@"
}
run=$(request -X POST -H 'Content-Type: application/json' \
  --data-binary @input.json https://api.apify.com/v2/acts/maximedupre~allegro-scraper/runs)
runId=$(jq -er '.data.id' <<<"$run")
echo "Run $runId" >&2
while true; do
  run=$(request "$api/actor-runs/$runId")
  status=$(jq -er '.data.status' <<<"$run")
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 5 ;;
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

If the run fails, report its ID and status. Treat any rows as partial. An empty dataset from a failed lookup tells you nothing about product availability.

## Compare prices from a search

1. Set the marketplace and one phrase per entry. For a saved category or search link, switch to `target: listingPages` and replace `searchTerms` with `listingUrls`.
2. Run and fetch results. Group comparable variants by `productId` when available and check the title and condition.
3. Rank prices within each currency. Show `sellerName`, `price`, `deliveryPrice` when available, and `url`. Label the cheapest offer as the lowest in the sample.

```json
{"resultType":"offers","target":"search","marketplace":"pl","searchTerms":["młynek do kawy"],"condition":"new","sort":"priceAsc","maxItems":20}
```

## Check sellers for a product or a specific offer

1. Preserve the full link in `offerUrls`. A product link can return several sellers. If the link selects an offer with `offerId`, only that offer can match.
2. Run and fetch results. For a selected offer, check the returned `offerId` against the request.
3. Report each offer's ID, price, currency and URL. Keep separate rows for different sellers of the same product.

```json
{"resultType":"offers","target":"offers","offerUrls":[{"url":"https://allegro.pl/produkt/kawa-ziarnista-mk-cafe-perfetto-1kg-100-arabica-2d058f31-7272-4ffb-b20f-e274412d334d"}],"maxItems":5}
```

## Match a catalog by EAN or GTIN

1. Send each full barcode as a string to preserve leading zeros.
2. Run and fetch results. Join offers to the catalog by exact `gtin`. The Actor skips candidates with missing or different codes.
3. Count distinct `offerId` values per code. Report codes without rows as having no verified match. Listing counts can include unrelated products.

```json
{"resultType":"offers","target":"barcodes","barcodes":["197192333709"],"marketplace":"pl","maxItems":5}
```

## Build a seller directory

1. Supply seller storefront links. If the user needs published contacts, read [seller contact options](references/contacts.md) before starting.
2. Run and fetch results. Group seller rows by `sellerId`.
3. Return `sellerUrl` with available company details, `sellerRating`, `sellerReviewCount` and requested contacts.

```json
{"resultType":"sellerProfiles","sellerMethod":"sellerStorefronts","sellerUrls":[{"url":"https://allegro.pl/uzytkownik/Allegro"}],"maxTotalItems":1}
```

## Summarize buyer feedback

1. Choose search terms and cap both products checked per search and reviews saved per product.
2. Run and fetch results. Group by `productId` and count distinct `reviewId` values.
3. Summarize recurring themes in `text`, `pros` and `cons` for each product. Give the sample size and `productUrl`. Attribute feedback to a seller only when `purchaseSeller` identifies one.

```json
{"resultType":"productReviews","reviewMethod":"search","marketplace":"pl","searchTerms":["kawa MK Cafe Perfetto"],"maxProductsPerSearch":3,"maxReviewsPerProduct":10,"maxTotalItems":30}
```

## Gotchas

- Links determine their own marketplace. Changing `marketplace` cannot move a linked offer to another country.
- The Actor saves each offer once per run. Use separate runs if you need independent counts for overlapping searches.
- Missing fields mean the value is unknown. In particular, a missing delivery price does not establish free delivery.
