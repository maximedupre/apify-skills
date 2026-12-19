---
name: shein-products-scraper
description: "Get SHEIN US product data with the Apify Actor maximedupre/shein-products-scraper: prices, promotions, ratings, sold counts, stock of each size, size charts, fit feedback, colors, images, and store. Use when a user wants to compare SHEIN prices for a type of product, find popular, new, or top rated SHEIN products, check the stock of a SHEIN product by size and color, track SHEIN prices or stock over time, study SHEIN sizing and fit, or turn us.shein.com product links or product IDs into structured product records."
---

# SHEIN Products Scraper

Run the Actor `maximedupre~shein-products-scraper` to get one dataset item (a **row**) per SHEIN product, from the SHEIN United States store. Pick a use case, build its input, then follow [Run the Actor](#run-the-actor).

| The user has | `findBy` | Field to fill in |
| --- | --- | --- |
| A type of product | `keyword` | `keywords`, with optional `category`, `minPrice`, `maxPrice`, `quickShipOnly`, `sortBy` |
| Product page links | `productLink` | `productUrls` |
| Product IDs | `productId` | `productIds` |

The run ignores the fields of the other two choices. `maxItems` works with all three: it caps the products of the whole run, and 0 or no value means no limit. Set `maxItems` on every keyword search to control the [cost](#cost). For every input field, see the [input schema](https://apify.com/maximedupre/shein-products-scraper/input-schema?fpr=qn4m5w).

## Run the Actor

Needs `curl`, `jq`, and an Apify API token in the `APIFY_TOKEN` environment variable.

1. Save the input as `input.json` and start the run. Keep both IDs that it prints.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~shein-products-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json | jq '{runId: .data.id, datasetId: .data.defaultDatasetId, error}'
   ```

   If `error` is not null, no run started. Correct the input from its message and start again.

2. Poll every 5 to 10 seconds until `status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. A run with many products takes longer than one shell call may allow, so repeat this call instead of starting a second, paid run.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>" \
     -H "Authorization: Bearer $APIFY_TOKEN" | jq '.data | {status, statusMessage}'
   ```

3. Get the rows. A run that did not succeed can still have saved rows: use them, and tell the user that the data is incomplete.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o rows.json
   jq length rows.json
   ```

4. If there are no rows, or fewer than you expected, read the run log. It names each keyword, link, or ID that gave no product, and why.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

## Use cases

### Compare prices for a type of product

Use this to set a price, or to see what SHEIN charges for a product type.

1. Run a keyword search with a category, so that other product types do not change the result:

   ```json
   {
     "findBy": "keyword",
     "keywords": ["summer dress"],
     "category": "Women Maxi Dresses",
     "sortBy": "mostPopular",
     "maxItems": 100
   }
   ```

   If you do not know the category name, first run the keyword alone with `maxItems` 10, and take a name from the `category` values in the rows. Leave out `minPrice` and `maxPrice`, unless the user wants one price band: they cut off the price range that you want to measure.

2. Calculate the price range and median:

   ```bash
   jq 'map(.currentPrice) | sort | {products: length, lowest: .[0], median: ((.[(length-1)/2|floor] + .[length/2|floor]) / 2), highest: .[-1]}' rows.json
   ```

3. For the discount of a product, compare `currentPrice` with `originalPrice`. Read `promotions[].endsAt` to see if a low price ends soon.
4. Report the range, the median, and the number of products, with links to some products near the user's price. Say which keyword, category, and sort order you used, because the result describes that sample and not all of SHEIN.

### Find popular, new, or top rated products

Use this for product research, such as what to sell or which styles are in demand.

1. Choose `sortBy`: `mostPopular` for demand now, `newArrivals` for new styles, or `topRated` for quality. For example:

   ```json
   {
     "findBy": "keyword",
     "keywords": ["crochet top"],
     "sortBy": "mostPopular",
     "maxItems": 50
   }
   ```

2. Sort by `rank`, and keep the demand signs:

   ```bash
   jq 'sort_by(.rank) | map({rank, name, currentPrice, rating, reviewCount, soldCount, listRanking, url})' rows.json
   ```

3. Judge each product on several signs together: `soldCount`, `reviewCount`, `rating`, and `listRanking` (its place in a SHEIN bestseller or top rated list). A high `rating` with few reviews is weak evidence. New products often have few of these signs.
4. To explain what the products have in common, count the repeated values in `attributes`, such as material, pattern, and style.

### Check stock by size and color

Use this to see which sizes and colors of a known product can be bought.

1. Look up the product by its ID, which is the number after `-p-` in its page link:

   ```json
   {
     "findBy": "productId",
     "productIds": ["357399023"]
   }
   ```

2. A row holds the sizes of one color only. To check the other colors, get their IDs and run again with all of them in `productIds`:

   ```bash
   jq '[.[].colorVariants[]?.productId | values] | unique' rows.json
   ```

3. Read `isInStock` for the whole product, then `sizeOptions` for each size:

   ```bash
   jq 'map({productId, isInStock, currentPrice, sizes: [.sizeOptions[]? | {size, stock}]})' rows.json
   ```

   Match `productId` with `colorVariants` from the first run to get the color name.

4. Report a size with `stock` 0 as sold out, and a size with no `stock` as unknown. Report other numbers as "at least", because SHEIN may limit the number that it shows.

### Track prices and stock over time

Use this to watch a fixed list of products, such as the products of a competitor. Each run has only the values of that moment, so tracking needs two or more runs.

1. Run the same products each time by ID. A keyword search gives different products from run to run, so a product that is missing there tells you nothing.

   ```json
   {
     "findBy": "productId",
     "productIds": ["357399023", "411583940", "403821627"]
   }
   ```

2. Save the rows of each run in their own file with the date in its name.
3. Compare two files by `productId`. Read [references/compare-runs.md](references/compare-runs.md) when you have both files: it has the command and explains how to read the result.
4. Report each price change with its old and new price, and each size that sold out or came back.

### Study sizing and fit

Use this to plan a size chart, or to tell a shopper which size to choose.

1. Look up known products by link or ID, or search a keyword with `sortBy` set to `mostPopular`, because products with many reviews have better fit data:

   ```json
   {
     "findBy": "keyword",
     "keywords": ["high waist jeans"],
     "sortBy": "mostPopular",
     "maxItems": 30
   }
   ```

2. Keep the products that have a size chart and fit feedback:

   ```bash
   jq 'map(select(.sizeChart and .fitFeedback) | {name, url, sizeChart, fitFeedback, sizeConversions, reviewerMeasurements, model})' rows.json
   ```

3. Read `fitFeedback` first. When `smallPercent` is much higher than `largePercent`, the product runs small: suggest the larger of two possible sizes. Do the opposite when `largePercent` is much higher.
4. Compare the shopper's body, or the user's own chart, with `sizeChart`. Its values are strings, and a value can be a range (`86-90`) or hold two lengths (`86.7/126.4`), so split them before any calculation.
5. Use `reviewerMeasurements` as a check: it shows the bodies of people who bought each size. Its list for a size can mix several reviewers, so `Height` can repeat.

### Turn product links into product records

Use this to fill a catalog or spreadsheet from SHEIN links.

1. Put the links in `productUrls`. For a public text or CSV file of links, use `requestsFromUrl` instead of `url`:

   ```json
   {
     "findBy": "productLink",
     "productUrls": [
       { "url": "https://us.shein.com/product-name-p-357399023.html" }
     ]
   }
   ```

2. Choose the fields that the user needs, such as `sku`, `name`, `brand`, `description`, `attributes`, `mainImageUrl`, `additionalImageUrls`, and `videoUrl`. For a spreadsheet, build flat columns:

   ```bash
   jq -r '["productId","sku","name","brand","category","currentPrice","currency","mainImageUrl","url"] as $c | $c, (.[] | [.[$c[]]]) | @csv' rows.json > products.csv
   ```

3. Compare the IDs in the links with the `productId` values in the rows, and list the links that gave no row.

## Gotchas

- **A missing field means that SHEIN gave no value.** It does not mean 0 or false. Use `?` or `// null` in `jq`, and do not report a missing `brand` or `rating` as a fact about the product.
- **`SUCCEEDED` can come with no rows.** An input problem, such as an unknown category, or links that are not SHEIN product pages, ends the run normally.
- **Keywords share `maxItems`, and the run searches them in order.** The first keyword can use the full limit. A product that two keywords find has a row for the first one only. To compare keywords, make one run for each.
- **`category` must be the exact SHEIN name, with the same capital letters, or a category ID.** Each keyword has its own categories. If several share the name, the log lists their IDs: use one of those.
- **Rows are not in the SHEIN order**, and `rank` can have gaps where products were outside the filters.
- **`maxPrice` 0 is a real limit.** Leave `maxPrice` out for no maximum.
- **`reviewCount`, `soldCount`, `store.followerCount`, and `store.productCount` are strings** that can be rounded, such as `1000+` or `3.3k+`. Convert them to numbers before you sort, and report them as approximate.
- **A product link from another SHEIN country site works, but the row has the US values.** Tell the user, because the price on their own site can differ.
- **SHEIN shows about 4,900 products at most for one search.** To get more, split the search by category or price range into separate runs.
- **There is no review text.** The rows have only the rating, review count, fit feedback, and reviewer body measurements.

## Cost

The user pays a small fee per run and a fee per saved product. Multiply the number of products by the price for the user's plan on the [pricing tab](https://apify.com/maximedupre/shein-products-scraper/pricing?fpr=qn4m5w), and tell the user the cost before a large run.

More: [Actor page](https://apify.com/maximedupre/shein-products-scraper?fpr=qn4m5w) for every output field, and [API tab](https://apify.com/maximedupre/shein-products-scraper/api?fpr=qn4m5w) for client code.
