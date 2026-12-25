---
name: costco-data-scraper
description: "Extracts structured product data, prices, promotions, stock status, ratings, and specifications from Costco US (costco.com) and Costco Canada (costco.ca) via the Apify API. Use when searching Costco products by keyword, tracking prices or availability by item number, enriching Costco product URLs, comparing unit prices and active offers, or collecting English/French Costco Canada listings."
---

# Costco Data Scraper

Run the [Costco Scraper: Product Search, Details & Price API](https://apify.com/maximedupre/costco-data-scraper?fpr=qn4m5w) Actor (`maximedupre~costco-data-scraper`) over HTTP with `curl` and `APIFY_TOKEN` to collect structured Costco US and Costco Canada product datasets without a Costco login.

- Full input schema: [Input schema](https://apify.com/maximedupre/costco-data-scraper/input-schema?fpr=qn4m5w)
- Pay-per-event pricing: [Pricing](https://apify.com/maximedupre/costco-data-scraper/pricing?fpr=qn4m5w)
- REST API reference: [API](https://apify.com/maximedupre/costco-data-scraper/api?fpr=qn4m5w)
- Read [references/output-fields.md](references/output-fields.md) when mapping dataset fields to a downstream schema or filtering by optional attributes.

## Run Protocol

Every use case below follows this three-step `curl` protocol. Ensure `APIFY_TOKEN` is set in the environment before starting.

1. Start the run with a JSON input body and capture `runId` and `defaultDatasetId`:

```bash
RUN_JSON=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~costco-data-scraper/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>')
RUN_ID=$(printf '%s' "$RUN_JSON" | jq -r '.data.id')
DATASET_ID=$(printf '%s' "$RUN_JSON" | jq -r '.data.defaultDatasetId')
```

2. Poll the run until `data.status` reaches a terminal state (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 3
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items as JSON:

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use Cases

### 1. Search Costco Catalog by Keyword and Rank Position

Use this workflow to discover products for one or more search terms and capture their organic `searchPosition` and category placement.

1. Set `findProductsBy` to `"keyword"`, pass search terms in `keywords`, set `country` (`"us"` or `"ca"`), and set `maxItems` to cap run cost.
2. Start the run using the Run Protocol with input such as:

```json
{
  "findProductsBy": "keyword",
  "keywords": ["coffee", "espresso"],
  "country": "us",
  "maxItems": 20
}
```

3. Poll until `SUCCEEDED` and fetch the dataset items.
4. Read `keyword`, `searchPosition`, `name`, `itemNumber`, `brand`, `currentPrice`, `averageRating`, `reviewCount`, and `categoryPaths` from each item.

### 2. Track Prices, Discounts, and Stock by Item Number

Use this workflow to monitor a known watchlist of Costco item numbers for price changes, active promotions, and availability.

1. Collect digits-only Costco item numbers into `itemNumbers`. Set `findProductsBy` to `"itemNumber"` and choose `country` (`"us"` or `"ca"`).
2. Start the run using the Run Protocol with input such as:

```json
{
  "findProductsBy": "itemNumber",
  "itemNumbers": ["4054210", "1743519"],
  "country": "us"
}
```

3. Poll until `SUCCEEDED` and fetch the dataset items.
4. Compare `currentPrice` against `listPrice`, inspect `promotions` for active savings, and check `isInStock`, `isBuyable`, `isOnBackorder`, `isPriceShownOnlyInCart`, and `orderQuantityLimits`.

### 3. Enrich Costco Product URLs with Specs, Media, and Fulfillment Rules

Use this workflow when you already have `costco.com` or `costco.ca` product page links and need full specifications, images, and buying rules.

1. Wrap each product link as `{ "url": "..." }` inside `productUrls` and set `findProductsBy` to `"productUrl"`. Mixed US and Canada links work in a single run because the Actor detects the store from each link's domain.
2. Start the run using the Run Protocol with input such as:

```json
{
  "findProductsBy": "productUrl",
  "productUrls": [
    { "url": "https://www.costco.com/p/-/kirkland-signature-coffee-organic-summit-roast-k-cup-pod-120-count/4000147352" }
  ]
}
```

3. Poll until `SUCCEEDED` and fetch the dataset items.
4. Extract `attributes`, `featureHighlights`, `description`, `imageUrl`, `additionalImageUrls`, `fulfillmentPrograms`, `isMemberOnly`, and `isFsaEligible`.

### 4. Compare Unit Prices and Active Promotions Across Competing Products

Use this workflow to rank products in a category by per-unit cost and identify time-bound manufacturer savings.

1. Run a keyword search with `findProductsBy: "keyword"`, the target product term in `keywords`, and a `maxItems` limit large enough to cover the assortment.
2. Start the run using the Run Protocol with input such as:

```json
{
  "findProductsBy": "keyword",
  "keywords": ["olive oil"],
  "country": "us",
  "maxItems": 30
}
```

3. Poll until `SUCCEEDED` and fetch the dataset items.
4. Filter items that include `unitPrice` (`amount` and `unit`) to compare normalized costs, and inspect `promotions[].text`, `promotions[].details`, `promotions[].startDate`, and `promotions[].endDate` for active deal windows.

### 5. Collect Bilingual Costco Canada Listings in English or French

Use this workflow to extract Costco Canada (`costco.ca`) product data in French or English with `CAD` pricing.

1. Set `country` to `"ca"` and `language` to `"fr"` (or `"en"`). This works with `keyword`, `itemNumber`, and `productUrl` modes (for `productUrl`, `language` still controls `costco.ca` links).
2. Start the run using the Run Protocol with input such as:

```json
{
  "findProductsBy": "keyword",
  "keywords": ["cafe"],
  "country": "ca",
  "language": "fr",
  "maxItems": 15
}
```

3. Poll until `SUCCEEDED` and fetch the dataset items.
4. Verify `currency` is `"CAD"` and read localized `name`, `description`, `featureHighlights`, and `attributes`.

## Gotchas

- **Only the active mode's list is read**: Each run uses only the list matching `findProductsBy` (`keywords`, `itemNumbers`, or `productUrls`) and silently ignores the other two lists.
- **`productUrls` requires objects, not bare strings**: Each entry must be `{ "url": "https://www.costco.com/..." }` (Apify `requestListSources` format) and point to a `costco.com` or `costco.ca` product page ending in `.product.<digits>.html` or `/<digits>`.
- **`country` vs `language` in `productUrl` mode**: `country` is ignored for `productUrl` runs because each link's domain determines US vs Canada, whereas `language` (`"en"` or `"fr"`) still applies to `costco.ca` links and never affects `costco.com` links.
- **Product group IDs expand to multiple rows**: Passing a Costco product group number in `itemNumbers` or `productUrls` returns one dataset row per child item, each carrying the shared `productGroupId`.
- **Unbounded runs increase pay-per-event cost**: Omitting `maxItems` or setting it to `0` scrapes every matching product. Always set `maxItems` for bounded or exploratory runs; see [Pricing](https://apify.com/maximedupre/costco-data-scraper/pricing?fpr=qn4m5w) for per-product rates.
- **Fixed warehouse locations**: Stock and assortment always reflect Costco US postal code `98101` (warehouse `847`) or Costco Canada postal code `M5V3L9` (warehouse `894`). Custom ZIP codes or local warehouses are not supported.
- **Optional fields are omitted when absent**: Fields such as `promotions`, `unitPrice`, and `currentPrice` (when `isPriceShownOnlyInCart` is `true`) are omitted rather than `null`, and `keyword` / `searchPosition` appear only in `keyword` mode.
