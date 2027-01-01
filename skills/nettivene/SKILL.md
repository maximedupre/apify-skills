---
name: nettivene
description: "Collects boat ads and boat dealers from Nettivene, the Finnish boat marketplace, by running an Apify Actor. Use when the user wants to find used or new boats for sale in Finland (motor boats, sailboats, jet skis, boat engines), compare asking prices for a boat make or model, watch a Nettivene search for new ads, check particular Nettivene ads or a dealer's stock, or build a list of Finnish boat dealers with contact details."
---

# Nettivene boat ads and dealers

Runs the Apify Actor [maximedupre/nettivene](https://apify.com/maximedupre/nettivene?fpr=qn4m5w). It needs `APIFY_TOKEN` in the environment and no Nettivene account. Each run is charged to the token's Apify account per run start and per saved row, so set `maxItems` to what the task needs: empty or `0` collects everything that matches. Read the [pricing tab](https://apify.com/maximedupre/nettivene/pricing?fpr=qn4m5w) when the user asks about cost or before a large run.

Pick the use case, write its input to `input.json`, then follow [Run the Actor](#run-the-actor).

| The user wants | Use case |
| --- | --- |
| Boats that fit a budget or specs | [Find boats](#find-boats) |
| What a boat is worth or how prices compare | [Compare asking prices](#compare-asking-prices) |
| To hear about new ads | [Watch a search](#watch-a-search) |
| Particular ads, or what one dealer sells | [Check ads or a dealer's stock](#check-ads-or-a-dealers-stock) |
| Dealers and their contact details | [List boat dealers](#list-boat-dealers) |

## Run the Actor

1. Start the run and keep `data.id` (the run id) and `data.defaultDatasetId`:

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~nettivene/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED` or `TIMED-OUT`. `waitForFinish` holds each request open, so no separate sleep is needed:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the rows:

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Read the log before reporting, including after `SUCCEEDED`:

   ```bash
   curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   An input problem, such as an unlisted make, model, town or country, ends as `SUCCEEDED` with no rows and the reason in `data.statusMessage` and the log: correct the input and rerun. The log also warns about skipped links, ignored filters and missing results. Tell the user about any of these. After a non-successful status, fetch the rows anyway: saved rows remain.

The [API tab](https://apify.com/maximedupre/nettivene/api?fpr=qn4m5w) documents other ways to call the Actor.

## Find boats

1. Turn the user's needs into filters. Read [references/search-filters.md](references/search-filters.md) for field names and allowed values. If the user already has a Nettivene search page open, use its link instead:

   ```json
   {"resultType": "boatAds", "findAdsBy": "searchLinks", "searchLinks": [{"url": "https://www.nettivene.com/uusimmat"}], "maxItems": 20}
   ```

2. Write the input. Example: motor boats in Uusimaa up to 20,000 EUR with at least 50 hp and a chart plotter:

   ```json
   {
     "resultType": "boatAds",
     "findAdsBy": "filters",
     "boatTypes": ["Moottorivene"],
     "regions": ["Uusimaa"],
     "priceMax": 20000,
     "pricedOnly": true,
     "enginePowerMin": 50,
     "equipment": ["Karttaplotteri"],
     "sortBy": "newest",
     "maxItems": 30
   }
   ```

3. Run it.
4. Present a shortlist with title, `askingPrice`, `modelYear`, length, engine, town and `url`. Add `officeFee` to the price when present, and say which wanted details an ad does not state.

## Compare asking prices

1. Fix the comparison: one boat type, the make, the model and any year range. Read [references/search-filters.md](references/search-filters.md) for how to fill these and any other filters.
2. Write the input:

   ```json
   {
     "resultType": "boatAds",
     "boatTypes": ["Moottorivene"],
     "makes": ["Buster"],
     "models": ["XS"],
     "pricedOnly": true,
     "maxItems": 100
   }
   ```

3. Run it. To also see ads marked as sold, run the same input again with `"saleStatus": "sold"`.
4. Group by `modelYear` and report the count, median and range of `askingPrice`, with for-sale and sold ads apart. Compare engines too (`enginePowerHp`, `engineYear`, `engineHours`), because they move the price of otherwise equal boats.
5. Call every figure an asking price: a sold ad does not state what the buyer paid. If the row count equals `maxItems`, say the sample may be partial.

## Watch a search

1. Agree on the search and give the job its own `monitoringName`. Runs with the same name share one history of delivered ads.
2. Write the input:

   ```json
   {
     "resultType": "boatAds",
     "boatTypes": ["Purjevene"],
     "priceMax": 30000,
     "sortBy": "newest",
     "onlyNewAds": true,
     "monitoringName": "sailboats-under-30k",
     "maxItems": 0
   }
   ```

3. Run it. The first run delivers current matches as the baseline. Later runs with the same input and name deliver only ads not delivered before. Keep `maxItems` at `0` for a complete baseline, and narrow the search if the user wants a cheaper first run. With a limit, matches it cuts off stay undelivered and later runs return them as if new, even when they are old ads.
4. Report the new rows, or that there are none. To repeat on a timer, schedule the same input in Apify or in the user's own scheduler, one run at a time per name so that runs do not overwrite each other's history.

A price change on a delivered ad does not send it again. To track prices, run without `onlyNewAds` and compare rows by `adNumber`. Add `"resetMonitoringHistory": true` for one run to start a job over.

## Check ads or a dealer's stock

1. Collect the ad links or ad numbers, or the dealer page link or dealer number.
2. Write one of these inputs:

   ```json
   {"resultType": "boatAds", "findAdsBy": "ads", "ads": ["https://www.nettivene.com/purjevene/avance/1024115"]}
   ```

   ```json
   {"resultType": "boatAds", "findAdsBy": "dealerLinks", "dealers": ["https://www.nettivene.com/yritys/2538190"], "maxItems": 50}
   ```

3. Run it. Search filters do not apply to these two inputs, so filter the rows yourself.
4. Compare the requested ads side by side, or summarize the stock by boat type, make and price. Name any requested ad the log reports as unread or gone.

## List boat dealers

1. Choose the places (`regions`, `towns`) or dealer names (`dealerNames`). Region values are in [references/search-filters.md](references/search-filters.md). For dealers you already know, set `"findDealersBy": "dealers"` and list links or numbers in `dealers`.
2. Write the input:

   ```json
   {"resultType": "boatDealers", "findDealersBy": "search", "regions": ["Uusimaa", "Varsinais-Suomi"], "maxItems": 50}
   ```

3. Run it.
4. Deliver `name`, `town`, `region`, `streetAddress`, `phone`, `website`, `adCount` and `url`. Leave unstated values blank.

## Reading the rows

- `recordType` is `boatAd` or `boatDealer`. Optional fields appear only when Nettivene states them.
- Values such as boat type, fuel and equipment, and the ad text, are usually in Finnish. Translate them for the user and keep the originals in exports.
- A dealer ad carries the seller's contacts in `dealer`. Private seller names are not saved, and phone numbers and email addresses are removed from their text. Send the user to the ad `url` to contact a private seller.

## Gotchas

- Rows are not saved in list order. Sort by `rank` to restore Nettivene's order. Ads requested by number have no `rank`.
- With several `boatTypes`, each type is a separate search: `sortBy` orders within a type and `maxItems` is shared unevenly. For "cheapest" or "newest" questions, run one type at a time.
- `models` needs the matching make in `makes`.
- `searchLinks` takes pages that list ads. Put dealer pages in `dealers` and single ads in `ads`.
- The [input schema tab](https://apify.com/maximedupre/nettivene/input-schema?fpr=qn4m5w) lists every input field.
