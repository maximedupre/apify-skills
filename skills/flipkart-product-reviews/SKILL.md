---
name: flipkart-product-reviews
description: "Scrapes Flipkart product reviews (text, star rating, date, reviewer city, votes, photos, variant) plus each product's average rating and star breakdown, through an Apify Actor called with curl. Use when a user wants Flipkart customer reviews, negative reviews of a rival product, the latest reviews of a listing, or a rating comparison of Flipkart products."
---

# Flipkart Product Reviews

This skill runs the Apify Actor `maximedupre~flipkart-product-reviews`. It takes Flipkart product links and returns one dataset item per written review. Store page: [Flipkart Product Reviews Scraper](https://apify.com/maximedupre/flipkart-product-reviews?fpr=qn4m5w).

## Run protocol

Every use case uses these steps. The `APIFY_TOKEN` environment variable must be set; get a token in [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Start the run with the use case input in `input.json`:

   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~flipkart-product-reviews/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json); DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

   ```bash
   while :; do
     STATUS=$(curl -s -H "Authorization: Bearer $APIFY_TOKEN" \
       "https://api.apify.com/v2/actor-runs/$RUN_ID" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done
   ```

3. Fetch the reviews:

   ```bash
   curl -s -H "Authorization: Bearer $APIFY_TOKEN" \
     "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" > reviews.json
   ```

4. If the status is not `SUCCEEDED`, or `reviews.json` is empty, read the run log at `https://api.apify.com/v2/actor-runs/$RUN_ID/log` (same header). It names each skipped link.

## Input

| Field | Meaning |
|---|---|
| `productUrls` | Required. Array of `{"url": "..."}`. Each URL is a Flipkart product page (`/p/itm...?pid=...`) or a product reviews page (`/product-reviews/itm...?pid=...`). |
| `sortOrder` | `MOST_HELPFUL` (default), `MOST_RECENT`, `POSITIVE_FIRST`, or `NEGATIVE_FIRST`. It decides which reviews come first, so it matters when `maxItems` is set. |
| `maxItems` | Most reviews for the whole run, across all products. Omit it or use `0` for all available reviews. |

Full field docs: [input schema](https://apify.com/maximedupre/flipkart-product-reviews/input-schema?fpr=qn4m5w).

Each item has `rating`, `reviewTitle`, `reviewText`, `reviewDate`, `reviewerName`, `reviewerCity`, `reviewerState`, `isCertifiedPurchase`, `helpfulVotes`, `unhelpfulVotes`, `photoUrls`, `variantDetails` (`name`/`value`), `reviewId`, `reviewUrl`, `rank`, `productName`, `pageProductId`, `reviewedProductId`, `listingId`, `productAverageRating`, `productRatingCount`, and `productRatingBreakdown` (`oneStar` to `fiveStar`).

## Use case 1: Summarize what buyers like and dislike about a product

1. Put the product link in `productUrls`. Leave out `maxItems` to read every listed review, or set it to cap cost.

   ```json
   {
     "productUrls": [{"url": "https://www.flipkart.com/apple-iphone-15-black-128-gb/p/itm6ac6485515ae4?pid=MOBGTAGPTB3VS24W"}],
     "sortOrder": "MOST_HELPFUL"
   }
   ```

2. Follow the run protocol.
3. Group `reviewText` by `rating` (1–2 stars for complaints, 4–5 for praise) and name the themes that repeat. Weight by `helpfulVotes`, because highly voted reviews show views that many buyers share.
4. Report the themes with short quotes, plus `productAverageRating` and `productRatingBreakdown` from any item.

## Use case 2: Find the weak points of a rival product

1. Use `NEGATIVE_FIRST` with a `maxItems` limit so the run saves the worst reviews first:

   ```json
   {
     "productUrls": [{"url": "https://www.flipkart.com/apple-iphone-15-black-128-gb/p/itm6ac6485515ae4?pid=MOBGTAGPTB3VS24W"}],
     "sortOrder": "NEGATIVE_FIRST",
     "maxItems": 100
   }
   ```

2. Follow the run protocol.
3. Keep items with `rating` ≤ 2: `jq '[.[] | select(.rating <= 2)]' reviews.json`. Prefer `isCertifiedPurchase: true` reviews, because they come from real buyers.
4. List the top complaints (defects, delivery, fit, battery, and so on) with counts and example quotes. Use `variantDetails` to tell if a problem is tied to one color or size.

## Use case 3: Watch the newest reviews for new problems

1. Use `MOST_RECENT` and a small `maxItems`, so each check is cheap:

   ```json
   {
     "productUrls": [{"url": "https://www.flipkart.com/apple-iphone-15-black-128-gb/p/itm6ac6485515ae4?pid=MOBGTAGPTB3VS24W"}],
     "sortOrder": "MOST_RECENT",
     "maxItems": 30
   }
   ```

2. Follow the run protocol.
3. Compare `reviewId` values with the previous check to find new reviews. Do not rely on `reviewDate` for that: it is free text such as `Sep, 2024` or `5 months ago`.
4. Flag new low ratings and any complaint that repeats across them.

## Use case 4: Compare ratings of several products

1. Put all products in one run, one `{"url": ...}` object per product (add the user's other links to the example below). A small `maxItems` is enough, because every item carries its product's rating summary. `maxItems` counts across all products, so set it to at least the number of links.

   ```json
   {
     "productUrls": [
       {"url": "https://www.flipkart.com/apple-iphone-15-black-128-gb/p/itm6ac6485515ae4?pid=MOBGTAGPTB3VS24W"}
     ],
     "maxItems": 20
   }
   ```

2. Follow the run protocol.
3. Build one row per product:

   ```bash
   jq 'group_by(.pageProductId) | map(.[0] | {productName, pageProductId, productAverageRating, productRatingCount, productRatingBreakdown})' reviews.json
   ```

4. Present a table and note the share of 1-star ratings, which an average hides.

## Gotchas

- Keep the `pid` query part of each link. Without it Flipkart picks the variant for the page, which may not be the one the user means.
- Fewer reviews than Flipkart's count is normal: that count includes ratings with no text, and the Actor saves only written reviews.
- `rank` is missing on reviews found outside the chosen `sortOrder`. Treat missing `rank` as "not in that order", not as an error.
- `reviewedProductId` can differ from `pageProductId` when the review is for another variant. Group by `pageProductId` for per-link results.
- A bad or removed link is skipped with a log warning and the run still succeeds, so check that each input product appears in the results.
- `sortOrder` replaces any sort or page number already in a link.
- Each review is saved once per run, even if two links point to the same product.

## Cost

The Actor charges a small start fee per run and a fee per saved review. Use `maxItems` to cap spend. Current prices: [pricing](https://apify.com/maximedupre/flipkart-product-reviews/pricing?fpr=qn4m5w). API details: [API tab](https://apify.com/maximedupre/flipkart-product-reviews/api?fpr=qn4m5w).
