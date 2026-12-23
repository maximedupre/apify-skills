---
name: jumia-product-scraper
description: "Scrapes Jumia product prices, discounts, SKUs, sellers, stock, ratings, and reviews from the Nigeria, Kenya, Egypt, Ghana, Morocco, Côte d'Ivoire, Senegal, and Uganda stores, by keyword or Jumia link. Use when the user wants Jumia data: researching or comparing product prices and sellers, checking specific product, category, brand, or search links, reading buyer reviews, or tracking price changes, stock changes, and new products."
---

# Jumia Product Scraper

Runs the Apify Actor [`maximedupre/jumia-product-scraper`](https://apify.com/maximedupre/jumia-product-scraper?fpr=qn4m5w). It reads public Jumia pages, so no Jumia account is needed. Each run is charged to the user's Apify account; read the [pricing tab](https://apify.com/maximedupre/jumia-product-scraper/pricing?fpr=qn4m5w) for cost questions.

Pick the use case, build its input, then follow [Run the Actor](#run-the-actor):

- [Research products by keyword](#research-products-by-keyword): find offers, prices, and sellers for a search.
- [Check products or pages by link](#check-products-or-pages-by-link): the user has Jumia URLs.
- [Read buyer reviews](#read-buyer-reviews): find complaints and praise.
- [Track changes over time](#track-changes-over-time): price changes, stock changes, new products.

Set `maxItems` on every run unless the user wants everything: omitted or `0` means all products found, and each saved product is charged. Every field is on the [input schema tab](https://apify.com/maximedupre/jumia-product-scraper/input-schema?fpr=qn4m5w).

## Run the Actor

Requires `APIFY_TOKEN` in the environment.

1. Write the use case input to `input.json`.
2. Start the run. Keep `data.id` (the run id) and `data.defaultDatasetId` from the response.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~jumia-product-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data-binary @input.json
   ```

   To cap spend, add `?maxTotalChargeUsd=<dollars>` to this URL. The run stops at the cap with fewer results.
3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. `waitForFinish` makes each request wait up to 60 seconds. Large runs take many polls; keep polling.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the results, one item per product. For their fields, read [references/output.md](references/output.md).

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. Read the run log before reporting, because a `SUCCEEDED` run can be empty or incomplete. Lines with ⚠️ name rejected input, links or searches that returned nothing, and unread products or reviews. Tell the user about them.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

To call the API from code instead, see the [API tab](https://apify.com/maximedupre/jumia-product-scraper/api?fpr=qn4m5w).

## Research products by keyword

For price lists, competitor offers, and seller comparison.

1. Pick the store: `country` is `ng` (default), `ke`, `eg`, `gh`, `ma`, `ci`, `sn`, or `ug`. One run searches one store; to compare countries, run once per store.
2. Add one search per entry in `keywords`.
3. Narrow with filters where the user's question allows, since filtered-out products are not charged:
   - `minPrice`, `maxPrice`: whole numbers in the store's currency.
   - `minRating` (0 to 5; above 0 also drops unrated products), `minDiscountPercent` (0 to 100).
   - `brands`: names as Jumia shows them, any letter case.
   - `officialStoreOnly`, `expressOnly`: booleans.
   - `excludedWords`: drops products whose names contain these whole words, useful to remove accessories from a device search.
4. [Run the Actor](#run-the-actor).
5. Compare `price`, `previousPrice`, `seller`, `rating`, and `ratingCount`, and report the `currency` with every price.

```json
{
  "findBy": "keyword",
  "keywords": ["samsung galaxy"],
  "country": "ng",
  "minPrice": 50000,
  "excludedWords": ["case", "cover", "protector"],
  "officialStoreOnly": true,
  "maxItems": 50
}
```

## Check products or pages by link

For current price, stock, and seller of known products, or everything in a category, brand page, or search.

1. Set `findBy` to `link`. Without it the run expects keywords and ignores `startUrls`.
2. Add each URL to `startUrls` as `{"url": "..."}`. Product, category, brand, and search links from any of the eight stores work, mixed in one run. A store home page is not accepted.
3. Set `maxItems` to cover the links: it is one total for the whole run. The filters of [keyword research](#research-products-by-keyword) also apply.
4. [Run the Actor](#run-the-actor).
5. Match results to the request by `url`. A linked product with no item was not found, not read, filtered out, or cut off by `maxItems` or the spend cap; the log names the first three.

```json
{
  "findBy": "link",
  "startUrls": [
    { "url": "https://www.jumia.co.ke/besundy-10000mah-power-bank-22.5w-fast-charge-power-bank-type-c-dual-output-power-bank-type-c-micro-usb-qc-fast-charging-led-display-with-flashlight-326726539.html" },
    { "url": "https://www.jumia.com.ng/samsung/" }
  ],
  "maxItems": 20
}
```

## Read buyer reviews

For product quality research: recurring complaints, fake or weak products, what buyers like.

1. Choose the products by [link](#check-products-or-pages-by-link) or [keyword](#research-products-by-keyword).
2. Set `includeReviews` to `true`.
3. Set `maxReviewsPerProduct` (default `10`, newest first; `0` means all available). Each saved review is charged on top of its product, so keep `maxItems` small.
4. [Run the Actor](#run-the-actor).
5. Read the `reviews` array inside each product; it is absent when none were saved. Summarize themes, and say how many reviews the summary rests on compared with `ratingCount`.

```json
{
  "findBy": "keyword",
  "keywords": ["power bank"],
  "country": "ke",
  "includeReviews": true,
  "maxReviewsPerProduct": 30,
  "maxItems": 5
}
```

## Track changes over time

For repeated runs that save only new products, price changes, or stock changes.

1. Read [references/monitoring.md](references/monitoring.md) before the first monitoring run; it explains what each run compares and saves.
2. Choose `monitorFor` from `newProducts`, `priceChanges`, `stockChanges`.
3. Choose a `watchListName` for this set of products and keep the same input on every later run.
4. [Run the Actor](#run-the-actor), then repeat on the user's cadence.
5. Report each item by its `changes`. An empty result means no chosen change, unless the log shows warnings.

```json
{
  "findBy": "keyword",
  "keywords": ["air fryer"],
  "country": "eg",
  "monitorFor": ["newProducts", "priceChanges", "stockChanges"],
  "watchListName": "eg-air-fryers",
  "maxItems": 0
}
```

## Gotchas

- Invalid input, such as no keywords or `minPrice` above `maxPrice`, still ends `SUCCEEDED` with no items. `data.statusMessage` and the log hold the reason; fix the input and run again.
- A `FAILED` run that says Jumia could not be read is a source outage for that run. Try again later.
- One search or list reaches about 2,000 products at most (about 40 per page, 50 pages). For wider coverage, use narrower keywords or several category links.
- A product found by several keywords or links in one store is saved once, so per-keyword counts can be lower than expected.
- Prices are in each store's currency. Convert before comparing across countries.
