---
name: blinkit-product-scraper
description: "Gets live Blinkit prices, MRP, stock, search rank, ads, ratings, and delivery times at chosen delivery locations in India by running an Apify Actor. Use when the user wants to compare Blinkit prices between areas or cities, check where a product is in stock, measure a brand's keyword rank or share of search, find Blinkit discounts, collect a Blinkit category or collection, or track Blinkit prices and stock over time. Also use for quick commerce or online grocery price research in India that includes Blinkit."
---

# Blinkit product scraper

Run the Apify Actor `maximedupre~blinkit-product-scraper`. Each **row** it saves is one product at one delivery location, found by one keyword or Blinkit link. Every keyword or link runs at every location.

## Run the Actor

Every use case below uses these steps. They need `curl`, `jq`, and an Apify API token in `APIFY_TOKEN`. If the token is missing, ask the user to set it from [Apify API settings](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the input of the use case to `input.json`. Always send `findProductsBy` and `deliveryLocations`, plus `keywords` for `"keyword"` or `blinkitLinks` for `"blinkitLink"`.
2. Estimate the largest number of rows: keywords or links × locations × `maxProductsPerSearch` (a product link counts as 1). Each saved row costs money, and so does each run start. Read the [pricing tab](https://apify.com/maximedupre/blinkit-product-scraper/pricing?fpr=qn4m5w) when the user asks about cost or the estimate is large.
3. Start the run. Keep the printed run ID and dataset ID. To cap the cost, add `?maxTotalChargeUsd=<amount>` to the URL.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~blinkit-product-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json | jq '{error, id: .data.id, defaultDatasetId: .data.defaultDatasetId}'
   ```

4. Poll until `status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Each call waits up to 60 seconds, so repeat it with no extra sleep.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN" | jq '.data | {status, statusMessage}'
   ```

5. Fetch the rows.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o items.json
   ```

6. Read the run log before you report, and decide whether the run is **incomplete**. It is incomplete when the status is not `SUCCEEDED`, or the log has a 🛑 line (the cost cap stopped the run) or a "results are not complete" warning. An incomplete run can miss rows that no log line names, so a missing row then says nothing about the product. Other warnings name each skipped location or link.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" \
     -H "Authorization: Bearer $APIFY_TOKEN" | grep -E '⚠️|ℹ️|🛑'
   ```

The dataset of an incomplete run still holds the rows saved so far. Report them as partial. For `FAILED`, try again later. For `TIMED-OUT`, split the locations over more runs or add `?timeout=<seconds>` to the start URL.

The [input schema tab](https://apify.com/maximedupre/blinkit-product-scraper/input-schema?fpr=qn4m5w) lists every input field, and the [API tab](https://apify.com/maximedupre/blinkit-product-scraper/api?fpr=qn4m5w) has client code for other languages. The [Store page](https://apify.com/maximedupre/blinkit-product-scraper?fpr=qn4m5w) describes every output field.

## Input building blocks

**Delivery location:** give `area` and `city`, or `latitude` and `longitude`. An entry with both pairs, or half a pair, is skipped.

**Blinkit link:** each entry is an object with `url`.

| Kind | Shape |
|---|---|
| Product | `https://blinkit.com/prn/<any-text>/prid/<productId>` |
| Category | `https://blinkit.com/cn/<name>/cid/<id>/<id>` (both IDs are needed) |
| Collection | `https://blinkit.com/dc/?collection_uuid=<uuid>` (keep `collection_group_id` when the link has it) |
| Search | `https://blinkit.com/s/?q=<keyword>` |

You can build a product link from a `productId`. Category and collection IDs must come from a real link, so ask the user for it, or use a keyword instead.

**Filters:** `inStockOnly`, `brands`, `minPrice`, and `maxPrice` apply to every kind of link and keyword. Removed products are not saved or charged.

## Compare prices between areas or cities

Use product links, because they give the same exact product and pack at each location.

1. If you have no product IDs, find them first: run the keyword at one location with `maxProductsPerSearch` of 10. Pick the rows where `name`, `brand`, and `packSize` match what the user wants, and keep each `productId`.
2. Run those products at every location:

   ```json
   {
     "findProductsBy": "blinkitLink",
     "blinkitLinks": [
       { "url": "https://blinkit.com/prn/x/prid/605732" }
     ],
     "deliveryLocations": [
       { "area": "Connaught Place", "city": "New Delhi" },
       { "area": "Koramangala", "city": "Bengaluru" },
       { "area": "Bandra West", "city": "Mumbai" }
     ]
   }
   ```

3. Put the prices side by side, cheapest location first:

   ```bash
   jq 'group_by(.productId) | map({
     productId: .[0].productId, name: .[0].name, packSize: .[0].packSize,
     locations: (map({locality: .deliveryLocation.locality, city: .deliveryLocation.city,
       sellingPrice, mrp, inStock, storeDeliveryTimeMinutes}) | sort_by(.sellingPrice // infinite))
   })' items.json
   ```

4. Report the cheapest and the most expensive location per product, and the difference in INR. List locations with no price separately.

To compare value between packs of one product, use `otherPackSizes` in the same rows. Only rows from product links have it.

## Check where products are in stock

1. Build product links for the products to check, as in the price comparison above.
2. Run them at every location with `inStockOnly` left at `false`, so out-of-stock products stay in the results:

   ```json
   {
     "findProductsBy": "blinkitLink",
     "blinkitLinks": [
       { "url": "https://blinkit.com/prn/x/prid/605732" },
       { "url": "https://blinkit.com/prn/x/prid/1425135" }
     ],
     "deliveryLocations": [
       { "area": "Connaught Place", "city": "New Delhi" },
       { "latitude": 12.9352, "longitude": 77.6245 }
     ],
     "inStockOnly": false
   }
   ```

3. Give every product and location pair one state:
   - `inStock` is `true`: in stock. Add `stockQuantity` when present.
   - `isComingSoon` is `true`: coming soon.
   - Both are `false`: out of stock.
   - No row, and the log says "Blinkit has no products" for that link and location: not listed.
   - No row, and the log says that the location or link was skipped: not checked. Give the reason from the log.
   - No row for any other reason, such as an incomplete run: unknown. Run that pair again.
4. Report the gaps first: products that are out of stock or not listed, by city.

## Measure keyword rank and share of search

1. Run the keywords with `relevance` order, because it is what shoppers see by default. Leave out every filter, so the rows include competitors:

   ```json
   {
     "findProductsBy": "keyword",
     "keywords": ["peanut butter", "protein bar"],
     "deliveryLocations": [
       { "area": "Koramangala", "city": "Bengaluru" },
       { "area": "Connaught Place", "city": "New Delhi" }
     ],
     "sortBy": "relevance",
     "maxProductsPerSearch": 20
   }
   ```

2. Summarize each brand per keyword and location, with ads apart from organic (not ad) products:

   ```bash
   jq 'group_by([.keywordOrLink, .deliveryLocation]) | map(
     (map(select(.isAd | not)) | length) as $organicTotal | length as $total | {
     keyword: .[0].keywordOrLink, location: .[0].deliveryLocation,
     products: $total, organicProducts: $organicTotal,
     brands: (group_by(.brand) | map(
       map(select(.isAd)) as $ads | map(select(.isAd | not)) as $organic | {
       brand: .[0].brand,
       bestOrganicRank: ($organic | map(.rank) | min), bestAdRank: ($ads | map(.rank) | min),
       organicProducts: ($organic | length), ads: ($ads | length),
       organicSharePercent: (if $organicTotal > 0 then (100 * ($organic | length) / $organicTotal | round) else null end),
       totalSharePercent: (100 * length / $total | round)
     }) | sort_by(.bestOrganicRank // infinite))
   })' items.json
   ```

   Both ranks are positions in the full list, so ads above a product push its `bestOrganicRank` down. `organicSharePercent` leaves ads out of both counts. `totalSharePercent` includes them. A `null` rank means that the brand has no product of that kind in the rows.

3. Report the target brand's `bestOrganicRank` as its search rank and `organicSharePercent` as its share of search, next to its main competitors. Report `bestAdRank` and `ads` separately as paid positions, and `totalSharePercent` as the share with ads included.

When the user wants only their own brand's positions, set `brands` to it. `rank` still counts the products that the filter removed. The limit then counts only that brand's products, so the run reads further down the results.

## Find discounts

1. Choose the source:
   - With a category or collection link, set `sortBy` to `discountHighToLow`.
   - With a keyword, keep `relevance`. Other orders change which products Blinkit matches, and sometimes none match.
2. Keep only products that the user can buy:

   ```json
   {
     "findProductsBy": "blinkitLink",
     "blinkitLinks": [
       { "url": "https://blinkit.com/cn/milk/cid/14/922" }
     ],
     "deliveryLocations": [
       { "area": "Connaught Place", "city": "New Delhi" }
     ],
     "sortBy": "discountHighToLow",
     "inStockOnly": true,
     "maxProductsPerSearch": 30
   }
   ```

3. Calculate the discount from the prices, because `offerText` is free text and can be missing:

   ```bash
   jq 'map(select(.mrp and .sellingPrice and .mrp > .sellingPrice)
     | {name, packSize, sellingPrice, mrp, locality: .deliveryLocation.locality, productUrl,
        discountPercent: (100 * (.mrp - .sellingPrice) / .mrp | round)})
     | sort_by(-.discountPercent)' items.json
   ```

4. Report the best deals with their price, MRP, discount, and location. For a keyword run, say that the list covers only the products collected.

## Collect a category or collection

1. Run the link with a small limit to check that it gives the right products:

   ```json
   {
     "findProductsBy": "blinkitLink",
     "blinkitLinks": [
       { "url": "https://blinkit.com/cn/milk/cid/14/922" }
     ],
     "deliveryLocations": [
       { "area": "Connaught Place", "city": "New Delhi" }
     ],
     "maxProductsPerSearch": 10
   }
   ```

2. Set `maxProductsPerSearch` to `0` to get every available product, and cap the cost on the start URL, since the number of rows is not known in advance.
3. Run it again and fetch the rows. Rows have details such as `brand`, `productType`, `packSize`, `rating`, and `imageUrls`.
4. Answer the user's question from the rows, such as the number of products and the price range per brand or `productType`. When the cost cap stopped the run, say that the list is partial.

## Track prices and stock over time

1. Make a folder for this tracking job that will still exist at the next check, and save the input there as `tracking-input.json`. To follow fixed products, use product links and no filters, as below. To watch for new products, use a keyword, category, or collection.

   ```json
   {
     "findProductsBy": "blinkitLink",
     "blinkitLinks": [
       { "url": "https://blinkit.com/prn/x/prid/605732" },
       { "url": "https://blinkit.com/prn/x/prid/1425135" }
     ],
     "deliveryLocations": [
       { "area": "Connaught Place", "city": "New Delhi" },
       { "area": "Koramangala", "city": "Bengaluru" }
     ],
     "inStockOnly": false
   }
   ```

2. Run it, and save the rows as `before.json`, the final status and `statusMessage` as `before-status.json`, and the full log as `before.log` in the same folder. The comparison needs all three, and the next check can be in a new session.
3. At the next check, run `tracking-input.json` unchanged. Save `after.json`, `after-status.json`, and `after.log` in the same way.
4. Read [references/compare-snapshots.md](references/compare-snapshots.md) when you have both snapshots. It has the command that lists the changes, and the way to read products that appear or disappear.

## Gotchas

- **Sample values are not defaults.** The web form fills in `milk`, Connaught Place, and a limit of 10. The API does not: without `maxProductsPerSearch`, a keyword, or a category, collection, or search link, returns every available product.
- **`SUCCEEDED` with no rows can be an input problem.** `statusMessage` then says what to fix, such as no usable link or a minimum price above the maximum price. With no message, the log says whether Blinkit had no match or the filters removed everything.
- **Location names can change.** Blinkit picks its best match for `area` and `city`, so `deliveryLocation` can show another name or the wrong area. The log warns when the names differ. When the area is wrong, run again with coordinates.
- **Fields with no value are left out of the row.** A missing `sellingPrice` means no price at that location, not a price of 0. `minPrice` and `maxPrice` remove such products.
- **The same product can have many rows.** It gets one for each keyword or link at each location. Remove duplicates by `productId` and `deliveryLocation` before you count products across keywords.
- **`brands` needs the full brand name** as Blinkit shows it. Capital letters do not matter. Copy it from `brand` in an earlier row.
- **There are two delivery times.** `deliveryTimeMinutes` is for the whole location. `storeDeliveryTimeMinutes` is for the store that offers the product. Use the second one for a question about one product.
