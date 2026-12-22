---
name: tiktok-shop-reviews-scraper
description: "Collects public TikTok Shop product reviews with ratings, text, photos, reviewer, verified-purchase, and variant details by running an Apify Actor with curl. Use when an agent needs TikTok Shop reviews for product links or IDs, a search keyword, or a seller shop, for review monitoring, complaint analysis, competitor research, or recent-review tracking."
---

# TikTok Shop Reviews Scraper

Runs the Apify Actor `maximedupre~tiktok-shop-reviews-scraper` and returns one dataset row per saved review. Store page: [TikTok Shop Reviews Scraper](https://apify.com/maximedupre/tiktok-shop-reviews-scraper?fpr=qn4m5w). Every input field is on the [input schema tab](https://apify.com/maximedupre/tiktok-shop-reviews-scraper/input-schema?fpr=qn4m5w); costs are on the [pricing tab](https://apify.com/maximedupre/tiktok-shop-reviews-scraper/pricing?fpr=qn4m5w); other API clients are on the [API tab](https://apify.com/maximedupre/tiktok-shop-reviews-scraper/api?fpr=qn4m5w).

## Run protocol

Every use case below uses these three steps. It needs only `curl`, `jq`, and an Apify API token in `APIFY_TOKEN`.

1. Start the run with the use case's input saved as `input.json`:
   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~tiktok-shop-reviews-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json); DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```
2. Poll every 15 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```bash
   while :; do
     STATUS=$(curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac; sleep 15
   done; echo "$STATUS"
   ```
3. Fetch the reviews. Large runs can hold thousands of rows, so page with `offset` and `limit` when needed:
   ```bash
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" -H "Authorization: Bearer $APIFY_TOKEN" > reviews.json
   ```

A run that ends `TIMED-OUT` or `ABORTED` still keeps the reviews it saved; fetch them and tell the user the collection may be partial.

Key row fields: `reviewId`, `rating`, `text`, `publishedAt`, `media[]`, `reviewer.{name,country}`, `purchase.{isVerifiedPurchase,isIncentivized}`, `variant.{name,attributes}`, `position`, `target`, and `product.{id,name,url,price,overallRating,ratingDistribution,matchingReviewCount,reviewCount,shop}`. Fields that TikTok Shop does not show are left out, so read them with defaults such as `.text // ""`.

## Use cases

### 1. Collect reviews for known products

Use when the user gives TikTok Shop product links or numeric product IDs (up to 500 per run).

1. Put the links or IDs in `productTargets`. A link's market wins; `storefront` sets the market for bare IDs.
2. Set `reviewLimit` per product (0 or omitted means all available) and `maxItems` for a total cap that bounds cost.
3. Run the protocol, then group rows by `product.id`.

```json
{"discoveryMethod": "products", "productTargets": ["https://shop.tiktok.com/us/pdp/1731515766353334569", "1732482358367851233"], "storefront": "US", "reviewLimit": 100, "maxItems": 500}
```

### 2. Analyze complaints and low ratings

Use when the user wants to know what buyers dislike, such as defects, sizing, or shipping issues.

1. Set `starRatingFilter` to `maximum-2` (or `maximum-3` for a wider net) and `reviewOrder` to `lowest-rated`.
2. Add `verifiedPurchaseOnly: true` when the user wants only confirmed buyers.
3. Run the protocol, then cluster `text` by theme and count rows per `variant.name` to find problem variants.

```json
{"discoveryMethod": "products", "productTargets": ["1731515766353334569"], "starRatingFilter": "maximum-2", "reviewOrder": "lowest-rated", "verifiedPurchaseOnly": true, "reviewLimit": 200}
```

### 3. Research a product category by keyword

Use when the user names a product type rather than specific products, for competitor or market research.

1. Set `discoveryMethod` to `keyword` and `searchKeyword` to one keyword. Keyword search covers the United States storefront only.
2. Set `productLimit` to the number of products to cover and a small `reviewLimit`, because cost grows with products times reviews.
3. Run the protocol, then compare products with `product.overallRating`, `product.ratingDistribution`, `product.soldCount`, and the review texts.

```json
{"discoveryMethod": "keyword", "searchKeyword": "cat water fountain", "productLimit": 10, "reviewLimit": 30}
```

### 4. Audit a seller's shop

Use when the user gives a TikTok Shop store link and wants reviews across that seller's catalog.

1. Set `discoveryMethod` to `shop` and `shopUrl` to a store link that ends with the numeric seller ID, such as `https://shop.tiktok.com/us/store/<store-name>/<seller-id>`. The link's market is used.
2. Set `productLimit` and `reviewLimit` to bound the run.
3. Run the protocol, then summarize per `product.id` and read shop facts from `product.shop`.

```json
{"discoveryMethod": "shop", "shopUrl": "https://shop.tiktok.com/us/store/example-store/7495123456789012345", "productLimit": 20, "reviewLimit": 50}
```

### 5. Track new reviews since a date

Use for recurring monitoring, such as a weekly check for new feedback.

1. Set `postedAfter` to an absolute UTC date such as `2026-12-01` or a relative period such as `7 days`. Reviews on that day and earlier are skipped.
2. Set `reviewOrder` to `newest`.
3. Run the protocol, then drop rows whose `reviewId` the user already has.

```json
{"discoveryMethod": "products", "productTargets": ["1732482358367851233"], "postedAfter": "7 days", "reviewOrder": "newest"}
```

### 6. Gather photo reviews

Use when the user needs customer photos, for example for user-generated content or visual defect checks.

1. Set `mediaFilter` to `photos`, or `photos-or-videos` to also allow video reviews.
2. Run the protocol, then read `media[].url` in `media[].position` order and `featuredImageUrl`.

```json
{"discoveryMethod": "products", "productTargets": ["1731515766353334569"], "mediaFilter": "photos", "starRatingFilter": "minimum-4", "reviewLimit": 50}
```

## Gotchas

- Fill only the fields of the chosen `discoveryMethod`. The Actor validates every filled field, even ones the run skips, so a leftover invalid `shopUrl` fails a product run.
- Fewer rows than `reviewLimit` is normal: TikTok Shop shows only part of a product's reviews, and filters shrink the pool further. `product.matchingReviewCount` shows how many reviews match when TikTok Shop gives it.
- `text` is the buyer's own words in the buyer's language and can be missing for rating-only reviews. Translate or filter by language yourself.
- Each saved review is a paid event, plus a one-time start charge. Set `reviewLimit` and `maxItems` before large keyword or shop runs, and check the pricing tab linked above for current prices.
- A resumed run (after a timeout) keeps reviews saved before the timeout, and they count toward each product's `reviewLimit`.
