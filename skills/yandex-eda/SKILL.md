---
name: yandex-eda
description: "Scrapes Yandex Eda (Яндекс Еда, Yandex Eats) menu items with prices, discounts, portion sizes, and restaurant details (address, rating, cuisines, delivery cost) through the Apify Actor maximedupre~yandex-eda. Use when an agent needs Russian food delivery menus or prices from given restaurant links, one city, or all Yandex Eda cities."
---

# Yandex Eda menus and prices

This skill runs the Apify Actor [Yandex Eda Scraper](https://apify.com/maximedupre/yandex-eda?fpr=qn4m5w). Each dataset item is one menu item with a nested `restaurant` object. Every input field is described on the [input schema tab](https://apify.com/maximedupre/yandex-eda/input-schema?fpr=qn4m5w).

## Run protocol

The run needs the `APIFY_TOKEN` environment variable. Use plain curl, so no MCP setup is needed.

1. Write the input JSON of the use case to `input.json`.
2. Start the run:
   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~yandex-eda/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```
   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.
3. Poll every 15 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```sh
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
4. If the status is not `SUCCEEDED`, read the run log at `https://api.apify.com/v2/actor-runs/<runId>/log` and report the cause. Items saved before a failure are still in the dataset.
5. Fetch the items:
   ```sh
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

The Actor charges per saved menu item plus a small start fee. Set `maxItems` to control cost; see the [pricing tab](https://apify.com/maximedupre/yandex-eda/pricing?fpr=qn4m5w) for current prices. The [API tab](https://apify.com/maximedupre/yandex-eda/api?fpr=qn4m5w) shows other API clients.

## Use case 1: Get the full menu of known restaurants

Use this when the user gives Yandex Eda restaurant links, for example to check current prices or availability of dishes.

1. Collect the full restaurant page links, such as `https://eda.yandex.ru/moscow/r/restaurant-name`.
2. Run with this input. Leave out `maxItems` to get every menu item.
   ```json
   {
     "findBy": "restaurantUrls",
     "restaurantUrls": [{ "url": "https://eda.yandex.ru/moscow/r/restaurant-name" }]
   }
   ```
3. Group items by `restaurant.url`, then by `category` (the menu section). Use `isAvailable` to show what can be ordered now.

## Use case 2: Compare dish prices across restaurants in one city

Use this for price research, such as the price of a dish type or the price per gram across a city.

1. Get the city name as Yandex Eda shows it, usually in Russian (`Москва`, `Санкт-Петербург`).
2. Run with limits that fit the question:
   ```json
   {
     "findBy": "city",
     "city": "Москва",
     "maxRestaurants": 50,
     "maxItems": 2000
   }
   ```
3. Filter items by `name` or `category`. Compute price per unit as `price / portionSize` only when `portionUnit` is the same (`g` or `ml`).
4. Items with `oldPrice` have a discount; the discount is `oldPrice - price`.

## Use case 3: Build a restaurant list for a city

Use this when the user wants restaurants with rating, cuisines, address, minimum order, and delivery cost, not the menus.

1. Run with one item per restaurant, because restaurant details repeat on every item:
   ```json
   {
     "findBy": "city",
     "city": "Санкт-Петербург",
     "maxItemsPerRestaurant": 1
   }
   ```
2. Take the `restaurant` object of each item and remove duplicates by `restaurant.id` or `restaurant.url`.

## Use case 4: Survey restaurants across all cities

Use this for market studies of price levels, minimum orders, or cuisines across Russia.

1. Always set limits. Without limits the run is very long, because Yandex Eda covers thousands of places.
   ```json
   {
     "findBy": "allCities",
     "maxRestaurants": 500,
     "maxItemsPerRestaurant": 1
   }
   ```
2. Group the `restaurant` objects by `restaurant.city` and compare `priceLevel`, `minOrderAmount`, and `deliveryCostFrom`.

## Gotchas

- Only the fields of the selected `findBy` choice are used. `city` is ignored with `restaurantUrls`, and the reverse.
- `city` must match the Yandex Eda city name exactly. If it does not match, the run stops with a message in the log; retry with the Russian name.
- With `findBy: "city"`, a few restaurants can be in a nearby town. Filter on `restaurant.city` when the user needs strict city limits.
- `maxRestaurants`, `maxItemsPerRestaurant`, and `maxItems` set to `0` or left out mean no limit.
- Links that are not Yandex Eda restaurant pages, or pages that no longer exist, are skipped with a warning in the log, so fewer restaurants than requested can appear.
- A field is left out when Yandex Eda does not show it. Only `name`, `price`, `currency`, `restaurant.name`, and `restaurant.url` are always present.
- Money fields (`price`, `oldPrice`, `restaurant.minOrderAmount`, `restaurant.deliveryCostFrom`) use the `currency` of the item, usually `RUB`.
