---
name: dewu-price
description: "Gets current Dewu (得物, POIZON) product data through an Apify Actor: lowest and highest ask in CNY, retail price, sizes, photos, and specifications, plus RUB offers by size and buyer reviews when POIZON Russia lists the product. Use when the user wants to check Dewu or POIZON prices for sneaker, clothing, or watch style codes, find products priced below retail, compare Dewu with POIZON Russia, choose a size from fit advice and reviews, collect product photos and specifications, track Dewu prices over time, or read a dewu.com, dw4.co, thepoizon.ru, or kr.poizon.com product link."
---

# Dewu Price

Run the Apify Actor [`maximedupre/dewu-price`](https://apify.com/maximedupre/dewu-price?fpr=qn4m5w). Each dataset row is one Dewu product. Each saved product is billed, so cap every search; see the [pricing tab](https://apify.com/maximedupre/dewu-price/pricing?fpr=qn4m5w) for cost questions.

## Run the Actor

Every use case below uses these steps with its own input. They need `curl`, `jq`, and the `APIFY_TOKEN` environment variable. If the token is missing, ask the user to set it.

1. Write the input to `input.json`, then start the run:

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~dewu-price/runs?timeout=3600" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json > run.json
   jq '{error, id: .data.id, dataset: .data.defaultDatasetId}' run.json
   ```

   Keep `timeout=3600` (seconds): the Actor's own default is short, and the run can wait many minutes when POIZON limits searches. Use a higher value for hundreds of entries.

   Fix the input and start again if `error` is not null.

2. Poll until `status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Each call waits up to 60 seconds; repeat it while the status is anything else. Keep polling the same run: a second run is billed again.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$(jq -r .data.id run.json)?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN" | jq '.data | {status, statusMessage}'
   ```

3. Fetch the rows, also after a run that did not succeed, because saved rows stay available:

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$(jq -r .data.defaultDatasetId run.json)/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   jq length items.json
   ```

   Read `items.json` with `jq` and select fields. One row can hold hundreds of reviews and image links, which would flood your context.

4. Read the log for entries that were not found and for a `The results are not complete` warning, which names the missing details:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$(jq -r .data.id run.json)/log" \
     -H "Authorization: Bearer $APIFY_TOKEN" > run.log
   grep -E 'No (Dewu )?products? |is not a |could not be|not complete|Add at least|spending limit' run.log
   ```

   Account for every input entry: it has a row, the log explains why not, or its product is in a row under another entry. Any other entry was **not checked**: the run stopped before it finished that entry, because of its status, the spending limit, or `maxItems`. Report it as "not checked", never as "not found".

   If the status is not `SUCCEEDED` or the log has the spending limit line, read [references/early-stop.md](references/early-stop.md) before you report or start another run.

   Keep "not loaded" apart from "does not exist", because a failed load also leaves a row or field out:
   - `could not be finished` or `could not be loaded` names an entry that failed. Report it as "could not be loaded".
   - `Products that could not be loaded or saved: N` gives only a count. Any entry without a row and without its own "not found" line can be one of them.
   - `Products with some details left out: N (...)` names the missing details but not the products. When a row lacks one of those details, report it as "missing or could not be loaded".
   - The two count lines appear only when the status is `SUCCEEDED`. After any other status, their absence proves nothing, so report every missing detail as "missing or could not be loaded".

## Choose the input

`findBy` is required and selects the one list that the run reads. The run ignores the other lists.

| The user has | `findBy` | List to fill |
| --- | --- | --- |
| Brand, model, or product type | `keyword` | `keywords` |
| Maker style codes | `styleCode` | `styleCodes` |
| Dewu links, product IDs, or app share texts | `dewuProduct` | `dewuProducts` |
| thepoizon.ru or kr.poizon.com links or IDs | `poizonProduct` | `poizonProducts` |

- `maxItemsPerSearch` caps each keyword or style code. It has no effect on links and IDs.
- `maxItems` caps the whole run, so a low value can leave later entries with no products.
- With neither limit, one broad keyword can return up to 1,200 products.

The [input schema tab](https://apify.com/maximedupre/dewu-price/input-schema?fpr=qn4m5w) describes every field.

## Use case 1: Check prices for a list of style codes

For a reseller or buying agent who decides whether to buy stock.

1. Put all codes in one run:

   ```json
   {
     "findBy": "styleCode",
     "styleCodes": ["DD1391-100", "FZ8606-200"],
     "maxItemsPerSearch": 3
   }
   ```

2. Run the Actor.
3. Match each requested code against the style codes of all rows:

   ```bash
   jq --slurpfile input input.json 'def plain: ascii_downcase | gsub("[\\s/-]"; "");
     def codes: [.styleCode, .additionalStyleCodes[]?] | map(strings | plain);
     def brief: {productId, title, styleCode, lowestAskPriceCny, lowestAskSize,
       highestAskPriceCny, askPriceIncludesTax, lowestAskPriceBeforeTaxCny,
       retailPriceCny, priceNotice, productUrl};
     . as $rows | $input[0].styleCodes | map(. as $code | ($code | plain) as $want
       | {code: $code,
          exact: [$rows[] | select(codes | index($want)) | brief],
          related: [$rows[] | select((.matchedInput | plain) == $want and (codes | index($want) | not)) | brief]})' items.json
   ```

4. Report one line for each requested code with an `exact` row: lowest ask and its size, highest ask, retail price, and the tax basis.
5. For each code with an empty `exact` list, use the log:
   - `No product with the exact style code "CODE"` or `No products were found for "CODE"`: report "no exact match". Offer `related` rows only as suggestions.
   - Another line about the code: report what it says, such as "could not be loaded".
   - No line about the code: report "not checked", or "could not be loaded" if the log counts products that could not be loaded.

## Use case 2: Find products priced below retail

For a buyer who looks for discounts in a brand or product type.

1. Search with specific phrases. Each list entry is one search, so keep a phrase in one entry:

   ```json
   {
     "findBy": "keyword",
     "keywords": ["Nike Dunk Low"],
     "maxItemsPerSearch": 50
   }
   ```

2. Run the Actor.
3. Rank the discounts:

   ```bash
   jq 'map(select(.lowestAskPriceCny and .retailPriceCny and .lowestAskPriceCny < .retailPriceCny)
     | {title, styleCode, lowestAskPriceCny, lowestAskSize, retailPriceCny, productUrl,
        discountPercent: ((1 - .lowestAskPriceCny / .retailPriceCny) * 100 | round)})
     | sort_by(-.discountPercent)' items.json
   ```

4. Report the discount together with `lowestAskSize`, because the lowest ask is often for an uncommon size. State how many products you checked and how many had no ask or no retail price.

## Use case 3: Compare Dewu with POIZON Russia

For a reseller who compares the yuan and ruble prices of one product.

1. Use the links or IDs that the user gives. For style codes, use the input of use case 1 and keep only its `exact` rows. Example with a POIZON link:

   ```json
   {
     "findBy": "poizonProduct",
     "poizonProducts": ["https://www.thepoizon.ru/product/8900006886327613"]
   }
   ```

2. Run the Actor.
3. Read [references/market-comparison.md](references/market-comparison.md) before you compare any prices. It has the size-matching command and the limits of a valid comparison.
4. Report both original prices, the size, the exchange rate with its source and date, and the difference. For a product without a `poizon` object, report "no POIZON Russia match" only when the status is `SUCCEEDED` and the log does not list `POIZON listing` as left out. Otherwise report "no match found, or the listing could not be loaded".

## Use case 4: Choose a size

For a shopper who wants to know how a product fits.

1. Look up the exact product:

   ```json
   {
     "findBy": "dewuProduct",
     "dewuProducts": ["https://fast.dewu.com/page/productDetail?spuId=1237613"]
   }
   ```

2. Run the Actor.
3. Read the fit evidence:

   ```bash
   jq '.[] | {title, fitAdvice: .poizon.fitAdvice,
     sizes: [.sizes[]? | {size, sizeRu, sizeEu, footLength, clothingMeasurements, suitableBodyMeasurements}],
     reviews: [.poizon.reviews[]? | select(.sizeFeeling)
       | {variantBought, sizeFeeling, footLength, height, weight}] | .[:40]}' items.json
   ```

4. Match the user's foot length to `sizes[].footLength`, or body measurements to `suitableBodyMeasurements`. Then adjust with `fitAdvice` and with reviewers of a similar build. Convert units first: size rows can use centimeters while reviews use millimeters.
5. Recommend one size and cite the evidence. All of this evidence comes from POIZON Russia. When it is absent, say that the data gives no fit evidence only when the status is `SUCCEEDED` and the log does not list `POIZON listing`, `size measurements`, or `buyer reviews` as left out. Otherwise say that the evidence is missing or could not be loaded.

## Use case 5: Build product sheets

For a seller or catalog team that needs photos, specifications, and sizes.

1. Look up the products by ID or link:

   ```json
   {
     "findBy": "dewuProduct",
     "dewuProducts": ["1237613"]
   }
   ```

2. Run the Actor.
3. If the user wants the other colorways too, read [references/colorways.md](references/colorways.md) and complete it before step 4.
4. Create the sheets:

   ```bash
   jq 'map({productId, styleCode, title, brand, category, releaseDate, retailPriceCny,
     specifications, sizes: ([.sizes[]?.size | strings] | unique),
     imageUrls, detailImageUrls, galleryVideoUrl, productUrl})' items.json > sheets.json
   ```

5. Translate the text if the user needs it, and keep the original style code, product ID, and units.

## Use case 6: Track prices over time

For a reseller who watches a fixed list. One run gives only current prices, so history comes from snapshots that you save.

1. Use Dewu product IDs, because search results change between runs. If the user has only style codes, run use case 1 once and take `productId` from the `exact` rows.

   ```json
   {
     "findBy": "dewuProduct",
     "dewuProducts": ["1237613", "33425209"]
   }
   ```

2. Run the Actor, then save the snapshot under its date and time:

   ```bash
   jq 'map({productId, title, lowestAskPriceCny, lowestAskSize, askPriceIncludesTax, priceNotice})' \
     items.json > "dewu-$(date -u +%Y%m%dT%H%M%SZ).json"
   ```

3. Compare with the previous snapshot. Replace `old.json` and `new.json` with the two file names:

   ```bash
   jq -n --slurpfile old old.json --slurpfile new new.json '
     ($old[0] | INDEX(.productId)) as $o | ($new[0] | INDEX(.productId)) as $n
     | ($o + $n | keys) | map({productId: ., title: ($n[.] // $o[.]).title,
         inOld: ($o[.] != null), inNew: ($n[.] != null),
         oldAskCny: $o[.].lowestAskPriceCny, newAskCny: $n[.].lowestAskPriceCny,
         oldSize: $o[.].lowestAskSize, newSize: $n[.].lowestAskSize,
         notice: $n[.].priceNotice})'
   ```

4. Report price changes and size changes together: a new lowest ask for another size is not the same offer. For `inNew: false`, report what the log says about that ID, or "not checked" when the log has no line for it. Do not report it as sold out.

## Gotchas

- **Dewu asks are not per size.** A row has the lowest ask with its size and the highest ask across all sizes. `sizes[].retailPriceCny` is the official price, not an ask.
- **`SUCCEEDED` with zero rows can mean bad input.** An empty list for the chosen `findBy` still ends as `SUCCEEDED`. Read `statusMessage` and the log before you report "not found".
- **Absent fields mean "no value given".** A missing `lowestAskPriceCny` means no current ask. `priceNotice` can give the reason, such as `暂时缺货` (out of stock) or `已下架` (removed from sale).
- **Keyword and style code searches miss Dewu-only products.** They find products that are also sold on POIZON. Use a Dewu link or ID for the others.
- **Many www.poizon.com links are not found.** Use the style code from that page instead.
- **A product is saved once per run.** `matchedInput` names only one of the entries that led to it.
- **Rows are not in search order.** Sort by `rank` when the order matters.
- **Text is not translated.** Dewu text is mostly Chinese and POIZON Russia text is mostly Russian.
- **`recentPurchases` has no price or date.** It cannot show what buyers paid.
