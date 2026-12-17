---
name: etsy-products-and-shops
description: "Gets Etsy product listings with price, sale price, shipping cost, rating, badges, full details, shop stats, and optional buyer reviews, from keywords or Etsy search, category, market, shop, or listing links. Use when researching Etsy products or niches, comparing Etsy prices across shops or regions, auditing an Etsy shop, reading specific Etsy listings, or mining Etsy buyer reviews."
---

# Etsy Products and Shops

This skill runs the Apify Actor [Etsy Scraper](https://apify.com/maximedupre/etsy-products-and-shops?fpr=qn4m5w) (Actor id `maximedupre~etsy-products-and-shops`). Each dataset item is one Etsy listing with its shop. All input fields are on the [input schema tab](https://apify.com/maximedupre/etsy-products-and-shops/input-schema?fpr=qn4m5w). For output fields, read [references/output-fields.md](references/output-fields.md) when you need a field that the use cases below do not name.

## Run protocol

Every use case runs the Actor in the same way. The runs need the `APIFY_TOKEN` environment variable. If it is not set, tell the user to get a token in [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the input JSON to `input.json`.
2. Start the run and keep the run id and dataset id:

   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~etsy-products-and-shops/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json); DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```

3. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```sh
   while :; do
     STATUS=$(curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done; echo "$STATUS"
   ```

4. Fetch the items:

   ```sh
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

5. If the status is not `SUCCEEDED`, read the run log at `https://api.apify.com/v2/actor-runs/$RUN_ID/log` (same header) and report the cause. Items saved before a failure are still in the dataset.

The [API tab](https://apify.com/maximedupre/etsy-products-and-shops/api?fpr=qn4m5w) shows other API clients.

## Cost

Each run costs a start fee, a fee per listing, and a fee per buyer review when reviews are on. Prices are on the [pricing tab](https://apify.com/maximedupre/etsy-products-and-shops/pricing?fpr=qn4m5w). Always set `maxItemsPerSearch`: an empty value or `0` gets every listing Etsy shows for each keyword or link, which can be thousands.

## Use cases

### 1. Research a product idea or niche

Find what sells for a keyword: top-ranked listings, their prices, and their shops.

1. Put one keyword per search in `keywords`. Add `minPrice`, `maxPrice`, `onSaleOnly`, or `freeShippingOnly` only when the user asks for them.
2. Set `excludeSponsored: true` when the user wants organic ranking, because ads take top places.
3. Run the [run protocol](#run-protocol) with this input:

   ```json
   {
     "findBy": "keywords",
     "keywords": ["soy candle", "beeswax candle"],
     "excludeSponsored": true,
     "maxItemsPerSearch": 50
   }
   ```

4. Group items by `searchInput`, sort by `rank`, and report per keyword: price range (`price`), median `reviewCount`, share of `isBestseller` and `badge`, and the shops (`shop.name`, `shop.salesCount`) that appear most.

### 2. Compare prices across shops or regions

1. Search the product with keywords, or paste one search link in `startUrls`.
2. Set `currency` so all prices share one currency. Set `marketplace` for the buyer's region, because `shippingCost` is for the region of the marketplace.
3. Run the [run protocol](#run-protocol) with this input:

   ```json
   {
     "findBy": "keywords",
     "keywords": ["linen apron"],
     "marketplace": "en-GB",
     "currency": "GBP",
     "maxItemsPerSearch": 100
   }
   ```

4. For each item, compute the delivered price as `price + shippingCost`. Show `originalPrice` next to `price` for listings on sale, and `minPrice`–`maxPrice` when the listing has options.
5. For more regions, run again with another `marketplace` and the same `currency`, then join the runs on `listingId`.

### 3. Get full details of specific listings

1. Set `findBy: "links"` and put each listing link in `startUrls` as `{"url": "..."}`.
2. Run the [run protocol](#run-protocol) with this input:

   ```json
   {
     "findBy": "links",
     "startUrls": [
       {"url": "https://www.etsy.com/listing/998245076"}
     ]
   }
   ```

3. Report `title`, `price`, `description`, `materials`, `variations`, `inStock`, `quantity`, `deliveryEstimate`, and `shipsFrom`. `rank` is empty for listing links.

### 4. Audit an Etsy shop

1. Set `findBy: "links"` and put the shop link in `startUrls`, such as `https://www.etsy.com/shop/SeedGeeks`.
2. Run the [run protocol](#run-protocol) with this input:

   ```json
   {
     "findBy": "links",
     "startUrls": [{"url": "https://www.etsy.com/shop/SeedGeeks"}],
     "maxItemsPerSearch": 200
   }
   ```

3. Take shop facts once from any item: `shop.salesCount`, `shop.reviewCount`, `shop.faqs`, `isStarSeller`.
4. Across items, report the catalog: count, price range, top `categoryPath` values, the listings with the highest `reviewCount`, and listings on sale or with a `badge`.

### 5. Mine buyer reviews

Learn what buyers like and dislike in a product type or in competitor listings.

1. Choose the listings with keywords or links, as in use case 1 or 3.
2. Set `includeReviews: true` and `maxReviewsPerListing`. Each review is charged, so keep the limit low (10 to 50) unless the user wants all reviews (`0`).
3. Run the [run protocol](#run-protocol) with this input:

   ```json
   {
     "findBy": "keywords",
     "keywords": ["leather wallet"],
     "maxItemsPerSearch": 20,
     "includeReviews": true,
     "maxReviewsPerListing": 25
   }
   ```

4. Read `recentReviews[].text` and `recentReviews[].rating` across items. Group the low ratings (1 to 3) and the high ratings (4 to 5) into themes, and cite the `title` and `url` of each source listing.

## Gotchas

- `minPrice`, `maxPrice`, `onSaleOnly`, and `freeShippingOnly` apply only to keyword searches. A search link keeps the filters that are in the link, so build the filters into the link instead.
- Only the fields of the chosen `findBy` are used: `keywords` is ignored when `findBy` is `links`, and `startUrls` is ignored when it is `keywords`.
- `startUrls` items are objects with a `url` key, not plain strings.
- The price filters use the chosen `currency`, and are whole numbers.
- `marketplace` changes the language of listing titles. Translate before you compare titles from different marketplaces.
- A run saves each listing once. A listing that an earlier keyword or link already found does not appear again under a later one, so a later `searchInput` can have fewer items than `maxItemsPerSearch` and gaps in `rank`. To get a full ranking per keyword, run each keyword in its own run.
- `rank` counts sponsored listings too. With `excludeSponsored: true`, the ranks of the kept listings have gaps where ads were.
- Many fields can be `null` when Etsy does not show them. Treat `null` as unknown, not as `false` or `0`.
