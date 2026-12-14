---
name: cashify
description: "Gets Cashify (India) refurbished phone, laptop, tablet, and smartwatch prices with grade, stock, and warranty, and Cashify buyback quotes for used devices by city or pincode, through the Apify Actor maximedupre~cashify. Use when someone asks what Cashify pays for an old device, compares refurbished prices by grade or storage, scrapes Cashify product or list pages, or tracks Cashify price changes between runs."
---

# Cashify Scraper

Runs the Apify Actor `maximedupre~cashify` with curl. One run returns one result type:

- `refurbished`: devices that Cashify sells, one row per product (`type: "refurbishedProduct"`).
- `buyback`: what Cashify pays for a used device, one row per device and place, with the highest price for each storage size (`type: "buybackQuote"`).

All prices are in INR. Every input field: [input schema](https://apify.com/maximedupre/cashify/input-schema?fpr=qn4m5w). Cost questions: [pricing](https://apify.com/maximedupre/cashify/pricing?fpr=qn4m5w). Store page: [Cashify Scraper](https://apify.com/maximedupre/cashify?fpr=qn4m5w). API details: [API tab](https://apify.com/maximedupre/cashify/api?fpr=qn4m5w).

## Run protocol

Every use case below uses these steps. `APIFY_TOKEN` must be set in the environment; get one in [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the use case's input JSON to `input.json`.
2. Start the run and keep `data.id` and `data.defaultDatasetId`:
   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~cashify/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data @input.json
   ```
3. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```sh
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
   Any status other than `SUCCEEDED` means the results can be partial or empty; report the status to the user.
4. Fetch the rows:
   ```sh
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

Always set `maxItems` unless the user wants everything: each row is billed, and an empty or `0` value returns all results.

## Use case 1: Value an old device (buyback quote)

For "how much will Cashify pay for my phone/laptop/tablet/watch".

1. Set `resultType` to `buyback`, `categories` to the device category, and `brands` and `models` to the device. Add the user's city or 6-digit pincode to `locations` when known, because local prices can differ from Cashify's default.
2. Run the [run protocol](#run-protocol). Example input:
   ```json
   {
     "resultType": "buyback",
     "categories": ["mobile"],
     "brands": ["Apple"],
     "models": ["iPhone 13"],
     "locations": ["Mumbai", "110001"],
     "maxItems": 10
   }
   ```
3. For each row, read `variants[].storage` and `variants[].maxPrice`, plus `screenRepairCost` when present. Report `maxPrice` as the "up to" price: the final offer depends on the device's condition.

## Use case 2: Compare refurbished prices for a model

For "cheapest refurbished iPhone 15", "price by grade", or "in-stock 256 GB options".

1. Set `resultType` to `refurbished`, `findProductsBy` to `search`, and `categories`, `brands`, `models`. Add filters the user asks for: `grades` (such as `Fair`, `Good`, `Superb`), `storages` (such as `128 GB`), `inStockOnly`, `minPrice`, `maxPrice`. Set `sortBy` to `price` for a cheapest-first list.
2. Run the [run protocol](#run-protocol). Example input:
   ```json
   {
     "resultType": "refurbished",
     "findProductsBy": "search",
     "categories": ["mobile"],
     "brands": ["Apple"],
     "models": ["iPhone 15"],
     "inStockOnly": true,
     "sortBy": "price",
     "sortOrder": "asc",
     "maxItems": 20
   }
   ```
3. Drop rows whose `name` is a different model than asked (see Gotchas). Compare `price`, `listPrice`, `grade`, `warrantyMonths`, and `inStock`; each entry in `variants[]` has its own `grade`, `storage`, `color`, `price`, and `inStock`.

## Use case 3: Scrape specific Cashify pages

For when the user gives Cashify refurbished product links or brand or category list links.

1. Set `resultType` to `refurbished`, `findProductsBy` to `links`, and `startUrls` to objects with a `url` key. The Actor reads every page of a list, so set `maxItems`. `categories`, `brands`, and `models` are ignored here.
2. Run the [run protocol](#run-protocol). Example input:
   ```json
   {
     "resultType": "refurbished",
     "findProductsBy": "links",
     "startUrls": [{ "url": "https://www.cashify.in/buy-refurbished-mobile-phones/all-mobile-phones" }],
     "maxItems": 50
   }
   ```
3. Read the rows as in use case 2. `specifications[]` (`group`, `name`, `value`) holds RAM, storage, screen, and battery details.

## Use case 4: Track price changes over time

For price drop alerts or buyback price watching across runs.

1. Take the input of use case 1, 2, or 3 and add `trackingListName`. Keep the same name and the same input on every run, because each run is compared with the last run that used that name.
2. Run the [run protocol](#run-protocol). Example input:
   ```json
   {
     "resultType": "buyback",
     "categories": ["mobile"],
     "brands": ["Samsung"],
     "models": ["Galaxy S23"],
     "locations": ["Bengaluru"],
     "trackingListName": "s23-bengaluru-buyback",
     "maxItems": 10
   }
   ```
3. Read `tracking.status` on each row and `variants[].tracking.status` on each variant: `new`, `priceChanged`, `unchanged`, `back`, or `removed`. On a change, refurbished rows show `tracking.previousPrice` and buyback variants show `tracking.previousMaxPrice`. The first run marks everything `new`.

## Gotchas

- `resultType` is required, and one run returns one type. To get a buyback quote and a refurbished price, start two runs.
- Console form prefills (`refurbished`, `mobile`, `Apple`, `maxItems: 20`) are not API defaults. Send every field you need.
- For refurbished search, `models` is search text, so similar models come back too. For buyback, each model is matched to Cashify's own model names.
- `grades`, `inStockOnly`, and `sortBy` apply only to refurbished products. Buyback rows are not sorted.
- For buyback, `minPrice` and `maxPrice` check each storage size's `maxPrice`.
- `locations` gives one set of buyback rows per place. Without it, `location` is missing on rows and prices are Cashify's default.
- `grades` and `storages` must match Cashify's text, such as `Superb` or `8 GB / 256 GB`.
