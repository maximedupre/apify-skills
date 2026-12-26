---
name: coupon-deals-scraper
description: "Gets Groupon deals with current and original prices, merchant details, locations, and merchant reviews by running an Apify Actor. Use when the user wants to find or compare Groupon offers and discounts by city, keyword, or category, check the prices behind Groupon links, build a list of local merchants that run deals, or analyze Groupon merchant reviews in the US, Canada, Europe, or Australia."
---

# Groupon Scraper

Runs the Apify Actor [`maximedupre~coupon-deals-scraper`](https://apify.com/maximedupre/coupon-deals-scraper?fpr=qn4m5w). It returns one dataset item per deal. It returns deals and prices, not coupon or promo codes.

Needs `APIFY_TOKEN` in the environment, plus `curl` and `jq`. Runs are paid: each run start, saved deal, and saved merchant review is charged. Read the [pricing tab](https://apify.com/maximedupre/coupon-deals-scraper/pricing?fpr=qn4m5w) when the user asks about cost or the run is large.

## Run the Actor

Every use case runs these steps with its own `input.json`. Run the commands in one shell session, because later steps reuse the variables.

1. Set `maxItems` in `input.json` to what the user needs. Omitting it, or `0`, gets every available deal. To cap spend, add `?maxTotalChargeUsd=<amount>` to the start URL; the run then stops at the cap with fewer deals or reviews.
2. Start the run:

   ```bash
   RUN=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~coupon-deals-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json)
   RUN_ID=$(echo "$RUN" | jq -r .data.id)
   ```

   If `RUN_ID` is `null`, print `$RUN` and fix the reported error.
3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Large runs take long, so keep polling instead of starting a second run, which charges again.

   ```bash
   while :; do
     RUN=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" \
       -H "Authorization: Bearer $APIFY_TOKEN")
     STATUS=$(echo "$RUN" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
     sleep 5
   done
   echo "$RUN" | jq '.data | {status, statusMessage, defaultDatasetId}'
   ```

4. Fetch the deals, including after a run that did not succeed, because deals saved before it stopped stay in the dataset:

   ```bash
   DATASET_ID=$(echo "$RUN" | jq -r .data.defaultDatasetId)
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > deals.json
   ```

5. If `deals.json` is empty or smaller than expected, read `statusMessage` and the log before changing the input. A rejected input can still end as `SUCCEEDED`, and an unknown city or category appears only as a warning in the log:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

See the [input schema tab](https://apify.com/maximedupre/coupon-deals-scraper/input-schema?fpr=qn4m5w) for every input field and the [API tab](https://apify.com/maximedupre/coupon-deals-scraper/api?fpr=qn4m5w) for other ways to call the Actor. Fields Groupon does not provide are left out of an item, so handle missing keys.

## Find and compare local deals

For "what are the best massage deals in Chicago" or comparing discounts across offers.

1. Write `input.json`:

   ```json
   {
     "findDealsBy": "search",
     "country": "US",
     "cities": ["Chicago"],
     "searchQuery": "massage",
     "maxItems": 30
   }
   ```

   `searchQuery` and `category` are both optional. For `category`, `language`, several cities, or a country other than the US, read [references/search.md](references/search.md) first.
2. Run the Actor.
3. Rank by discount. `price` is the current price, and some deals have no `originalPrice`:

   ```bash
   jq '[.[] | select((.originalPrice // 0) > .price)
        | {title, url, price, originalPrice, currency,
           discountPercent: ((1 - .price / .originalPrice) * 100 | round),
           merchant: .merchant.name, rating: .merchant.rating, ratingCount: .merchant.ratingCount}]
       | sort_by(-.discountPercent)' deals.json
   ```

4. Report the matches with link and price. Check `purchaseOptions` before comparing two deals: the headline price can be for a smaller package.

## Check the deals behind Groupon links

For price checks on known deals, or when the user pastes a deal, city, category, or search link.

1. Write `input.json`, one object per link:

   ```json
   {
     "findDealsBy": "links",
     "links": [
       { "url": "https://www.groupon.com/local/chicago/massage" }
     ],
     "maxItems": 30
   }
   ```

   A deal link has the form `https://www.groupon.com/deals/<deal-slug>`. Each link sets its own country, so `country`, `cities`, `searchQuery`, and `category` are ignored. In a search link only the search words and category apply; other filters and sorting are dropped. For a long list of links, `{ "requestsFromUrl": "<url of a text file>" }` replaces the `url` object.
2. Set `maxItems` at least to the number of deal links, or omit it when every link is a deal link.
3. Run the Actor.
4. Match items to the request: items from a city, category, or search link carry that link in `cityOrLink`; items from a deal link have no `cityOrLink`, so match them on `url`. The log warns about links that were not found or could not be read.
5. For price tracking, keep `id`, `price`, `originalPrice`, `currency`, and `purchaseOptions` with the date, and compare on `id` in later runs.

## Build a list of merchants that run deals

For sales outreach, partner research, or competitor research in a service or area.

1. Write `input.json`:

   ```json
   {
     "findDealsBy": "search",
     "country": "US",
     "cities": ["Austin"],
     "category": "beauty-and-spas",
     "maxItems": 100
   }
   ```

   For other category names, several cities, or other countries, read [references/search.md](references/search.md) first.
2. Run the Actor.
3. Group deals into one row per merchant:

   ```bash
   jq '[.[] | select(.merchant.name)] | group_by(.merchant.name) | map({
         merchant: .[0].merchant.name,
         website: .[0].merchant.website,
         rating: .[0].merchant.rating,
         ratingCount: .[0].merchant.ratingCount,
         locations: ([.[].locations[]? | {streetAddress, city, region, postalCode, phone}] | unique),
         deals: map({title, url, price, currency, unitsSold})
       })' deals.json
   ```

4. Deliver the rows, and say how many lack a website or phone: Groupon lists them only for some merchants. Merchants with the same name are merged, so split a row whose locations clearly belong to different businesses.

## Analyze merchant reviews

For what customers praise or complain about, or for vetting a merchant.

1. Write `input.json`. To vet known merchants, use `"findDealsBy": "links"` with their deal links instead of the search fields. For `category`, `language`, several cities, or a country other than the US, read [references/search.md](references/search.md) first.

   ```json
   {
     "findDealsBy": "search",
     "country": "US",
     "cities": ["Chicago"],
     "searchQuery": "massage",
     "includeMerchantReviews": true,
     "maxMerchantReviewsPerDeal": 20,
     "maxItems": 5
   }
   ```

   Review count drives the cost here. `maxMerchantReviewsPerDeal` defaults to `10`; `0` gets all available reviews, which can be very many, so use it only when the user asks for all.
2. Run the Actor.
3. Flatten the reviews:

   ```bash
   jq '[.[] | .merchant.name as $merchant | .url as $deal | .merchant.reviews[]?
        | {merchant: $merchant, deal: $deal, rating, date, text, merchantReply}]' deals.json
   ```

4. Summarize themes per merchant, quoting review text. Reviews belong to the merchant, so they can be about other deals, and two deals from one merchant can repeat them: remove duplicates before counting. Use `merchant.ratingBreakdown` for the overall star distribution, since the fetched reviews are only a sample.

## Gotchas

- `maxItems` is one cap for the whole run, filled list by list, so the first city or link can use all of it. To compare cities, run once per city, each with its own `maxItems`.
- A deal found in two lists is saved once, under the first list that saved it.
- `rank` is the position within one city or link list, not across the run.
- A `FAILED` run saying Groupon could not be accessed is temporary: retry later.
