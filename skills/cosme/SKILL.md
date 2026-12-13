---
name: cosme
description: "Gets Japanese beauty product reviews from @cosme (cosme.net) with 7-point rating, full text, date, reviewer age and skin type, and product brand, price, category, and average rating, via the Apify Actor maximedupre~cosme. Use when the user wants @cosme reviews of ranking products, category rankings, or specific cosme.net product links, for Japanese cosmetics sentiment, competitor, or skin-type research."
---

# @cosme reviews

Runs the [Cosme Review Scraper](https://apify.com/maximedupre/cosme?fpr=qn4m5w) Actor. One dataset item is one review. Every input field is on the [input schema tab](https://apify.com/maximedupre/cosme/input-schema?fpr=qn4m5w). Costs are on the [pricing tab](https://apify.com/maximedupre/cosme/pricing?fpr=qn4m5w): a small start fee per run plus a fee per saved review, so set `maxItems` to what the user needs.

## Run protocol

Every use case below uses these steps. The token must be in the `APIFY_TOKEN` environment variable; never print it.

1. Start the run with the input JSON of the use case:
   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~cosme/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```
   Keep `data.id` (the run ID) and `data.defaultDatasetId`.
2. Poll every 10 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
3. If the status is not `SUCCEEDED`, report the status and stop. The run log is at `https://api.apify.com/v2/actor-runs/<runId>/log`.
4. Fetch the reviews:
   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

More API options are on the [API tab](https://apify.com/maximedupre/cosme/api?fpr=qn4m5w).

## Input

- `findBy`: `rankingPages` (default) or `productPages`. The run reads only the link list that matches this value.
- `rankingUrls`: list of `{"url": "..."}` objects, each a single ranking list, such as `https://www.cosme.net/ranking/products` (top 100 products) or a category ranking such as `https://www.cosme.net/categories/item/707/ranking/`.
- `productUrls`: list of `{"url": "..."}` objects, each a product page such as `https://www.cosme.net/products/12345/`.
- `maxItems`: total number of reviews for the whole run, across all products. Leave it out or set `0` for all reviews.

## Use case 1: Reviews of the top-ranked products

For "what do @cosme users say about the best-selling products".

1. Use this input. Raise `maxItems` to cover more products (see Gotchas).
   ```json
   {"findBy": "rankingPages", "rankingUrls": [{"url": "https://www.cosme.net/ranking/products"}], "maxItems": 200}
   ```
2. Follow the run protocol.
3. Group items by `rank` and `product.name`; summarize `rating` and `text` per product.

## Use case 2: Reviews of one product category

For a category such as face creams or sunscreens.

1. Get the category ranking link from the user, in the form `https://www.cosme.net/categories/item/<id>/ranking/`. The hub page `https://www.cosme.net/ranking/` is not a single list and is skipped.
2. Use this input:
   ```json
   {"findBy": "rankingPages", "rankingUrls": [{"url": "https://www.cosme.net/categories/item/707/ranking/"}], "maxItems": 300}
   ```
3. Follow the run protocol, then compare products by `product.averageRating`, `product.price`, and review themes.

## Use case 3: Reviews of specific products (own brand or rivals)

For brand monitoring or competitor comparison.

1. Collect the product page links. You can list many in one run.
   ```json
   {"findBy": "productPages", "productUrls": [{"url": "https://www.cosme.net/products/10278376/"}], "maxItems": 0}
   ```
2. Follow the run protocol.
3. To track new reviews over time, keep the `reviewId` values you already have and keep only new ones on the next run, or filter by `postedAt`.

## Use case 4: Ratings by skin type and age

For segment analysis of one or more products.

1. Get the reviews with use case 3 (or 1 for ranking products).
2. Group by `reviewer.skinType` and by age band from `reviewer.age`; compute the mean `rating` and count per group. Skip items where the field is missing, and report how many you skipped.
3. Show `reviewer.skinType` values in Japanese with an English gloss (for example `乾燥肌` = dry, `脂性肌` = oily, `混合肌` = combination, `普通肌` = normal, `敏感肌` = sensitive).

## Output fields

Each item has `reviewId`, `reviewUrl`, `text`, `rating`, `postedAt` (`YYYY-MM-DD`, Japan time), `isPurchased`, `reviewer` {`name`, `age`, `skinType`, `reviewCount`}, `product` {`id`, `url`, `name`, `brand`, `category`, `price`, `averageRating`, `reviewCount`}, and for ranking runs `rankingUrl` and `rank`.

## Gotchas

- `rating` uses a 1 to 7 scale, not 1 to 5. Say so when you report it, and do not convert it silently. It is missing when the reviewer gave no rating, so do not count it as 0.
- `maxItems` is a total for the run, not per product. A ranking run with a low limit can stop inside the first product, so pick a limit large enough for the products the user wants.
- Text, skin type, category, and price stay in Japanese. Translate in your answer if the user needs it; the data is not translated.
- `product.price` is display text (for example `15g・6,600円`), not a number. Parse it yourself if you need numbers.
- A link that is not a valid ranking list or product page is skipped with a warning in the run log. When no usable link remains, the run fails, so check the log before you retry.
- This Actor covers only cosme.net beauty reviews, not other sites named Cosme.
