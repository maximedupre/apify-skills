---
name: intercars
description: "Gets car part data from Inter Cars' UK store IC24.UK: prices, stock, part numbers, barcodes, specs, images, alternatives and cross-reference codes. Use when looking up a car or auto part by name or number, checking IC24.UK price or availability, finding alternative parts, or building a parts catalog from IC24.UK category, manufacturer, search or product links."
---

# Intercars

Runs the Apify Actor [`maximedupre~intercars`](https://apify.com/maximedupre/intercars?fpr=qn4m5w), which reads public IC24.UK pages and saves one row per product. It needs `APIFY_TOKEN` in the environment. It only reads data: it places no orders and covers no other Inter Cars store.

## Run the Actor

Every use case runs these steps with its own input. Each saved product costs money ([pricing](https://apify.com/maximedupre/intercars/pricing?fpr=qn4m5w)), so set `maxItems` to what the task needs: leaving it out or setting 0 collects every available product.

1. Write the input to `input.json` and start the run. Keep `data.id` (the run id) and `data.defaultDatasetId` from the reply.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~intercars/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```

   To cap spend, add `?maxTotalChargeUsd=<amount>` to this URL.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. A large run can take hours, so keep polling while it is `READY` or `RUNNING`.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the rows. Rows are large, so name only the fields you need in `fields`, or drop that parameter for full rows. A run that did not succeed can still hold saved rows.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json&fields=url,name,brand,partNumber,prices,stock" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. If rows are missing, read `data.statusMessage` and the run log before you report a result. A run can be `SUCCEEDED` with no rows because of a rejected input, an unknown brand code, filters, or a page IC24.UK does not have. A `FAILED` run with no rows can mean the source pages could not be read. The log helps tell these apart.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

All input fields are on the [input schema tab](https://apify.com/maximedupre/intercars/input-schema?fpr=qn4m5w). API details are on the [API tab](https://apify.com/maximedupre/intercars/api?fpr=qn4m5w).

## Find a part by name or number

For "find this part" or "what does part X cost" when you have no IC24.UK link.

1. Put each name or part number in `searchTerms` and run the Actor:

   ```json
   { "discoveryMethod": "searchTerms", "searchTerms": ["oil filter"], "maxItems": 10 }
   ```

2. Fetch with `fields=url,name,brand,partNumber,barcode,crossReferences,prices,stock`, then check each row's `partNumber`, `barcode`, `crossReferences[].code`, and `name` against the request. Search results come from the source's search and can include other parts.
3. Report matches with `name`, `brand`, `partNumber`, `prices`, `stock`, and `url`. If none match, say so.

`maxItems` is shared by all terms, and rows do not say which term found them. When you need results per term, start one run per term.

## Check price and stock of known products

For a quote, a price comparison, or a recheck of products you already have links to.

1. Put the product links (`https://www.ic24.uk/products/...`) in `startUrls` and run the Actor:

   ```json
   {
     "discoveryMethod": "links",
     "startUrls": [
       { "url": "https://www.ic24.uk/products/g0umv9-engine-oil-10w60-5l-300v-le-mans-synthetic-300v-10w60-5l-110865" }
     ]
   }
   ```

2. Read `prices.net` (before tax), `prices.gross` (with tax), `prices.currency`, and `stock`.
3. Compare the returned `url` values with your links and report any product without a row.

Each run is a current snapshot. To track changes, save the rows with their date and compare runs yourself.

## Find alternatives for a part

For a part that is out of stock, too expensive, or needs a cross-reference.

1. Run the Actor for the original part, with its product link if you have one. Without a link, follow [Find a part by name or number](#find-a-part-by-name-or-number) and use the matching row.

   ```json
   {
     "discoveryMethod": "links",
     "startUrls": [
       { "url": "https://www.ic24.uk/products/g0umv9-engine-oil-10w60-5l-300v-le-mans-synthetic-300v-10w60-5l-110865" }
     ]
   }
   ```

   Fetch full rows (no `fields` parameter).
2. Read `equivalentProducts`: each has `url` and, when available, `name`, `brand`, `partNumber`, `prices`, and `stock`. These come inside the part's row, so you need no second run for them.
3. Read `crossReferences[]` (`code`, `system`, sometimes `manufacturer`) for other codes of the part, and `variants` for other sizes.
4. Rank the alternatives the user can buy by stock and price, and compare their details with the original. Call them source-listed alternatives: neither IC24.UK's list nor this Actor proves they fit the user's vehicle.

## Collect a catalog from listings

For all products, or a filtered set, from a category, manufacturer, filtered listing, or search-result page.

1. Copy the listing link from IC24.UK into `startUrls`.
2. Add filters if needed: `brands`, `inStockOnly`, `minimumStock`.
3. Set `maxItems`, then run the Actor:

   ```json
   {
     "discoveryMethod": "links",
     "startUrls": [{ "url": "https://www.ic24.uk/oils" }],
     "brands": ["MOTUL"],
     "inStockOnly": true,
     "maxItems": 100
   }
   ```

4. Fetch the rows without the `fields` parameter, so the catalog keeps specifications, images, and codes; name `fields` only when the user wants specific columns. Use `format=csv` in place of `format=json` when the user wants a spreadsheet.
5. If the row count equals `maxItems`, tell the user the catalog may be cut off.

## Gotchas

- `brands`, `inStockOnly`, and `minimumStock` apply to search and listing results only. Direct product links are always read.
- `brands` takes IC24.UK brand codes in capitals, such as `BOSCH` or `HANS PRIES`, and case matters. Find codes in the brand filter on an IC24.UK listing page. A listing link that already filters by brand keeps only brands present in both.
- Read `stock.quantity` with `stock.quantityRelation` (`exact`, `atLeast`, `moreThan`, `atMost`, `lessThan`): 9 with `moreThan` means more than 9. A missing quantity means unknown, not zero, and `minimumStock` excludes it.
- A field the source does not show is left out of the row.
- A product found by several terms or links is saved once.
- Some manufacturer links (`/manufacturers/...`) return nothing because IC24.UK does not show which product list is theirs. Use a filtered listing or search-result link.
- `imageUrls` can stop working at `imageUrlsExpiresAt`. Download needed images before then.
