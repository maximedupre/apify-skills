---
name: liga-pokemon
description: "Gets Pokémon TCG card and sealed product prices and seller listings from LigaPokemon (Liga Pokemon, Brazil) in BRL, with optional USD and EUR. Use when the user wants to price a Pokémon card, booster box or tin in Brazil, value a deck, binder, collection or wishlist, find Brazilian sellers by card language or condition, or track LigaPokemon price and listing changes. Not for tournament or league standings."
---

# LigaPokemon Pokémon prices

Run the Apify Actor [`maximedupre~liga-pokemon`](https://apify.com/maximedupre/liga-pokemon?fpr=qn4m5w). It needs `APIFY_TOKEN` in the environment. Each saved item is charged, plus a start fee per run: see [pricing](https://apify.com/maximedupre/liga-pokemon/pricing?fpr=qn4m5w) for cost questions.

## Run the Actor

Every use case below supplies the input and then follows these steps.

1. Write the input to `input.json`.
2. Start the run. `maxTotalChargeUsd` caps the spend; set it to the user's budget, or drop it when they gave none. A cap that is reached leaves the results partial.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~liga-pokemon/runs?maxTotalChargeUsd=1" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data-binary @input.json
   ```

   Keep `data.id` (the run id) and `data.defaultDatasetId`.

3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Read `data.statusMessage` and the log, even on `SUCCEEDED`. A rejected input succeeds with no rows and gives the reason in the status message. Missed names, skipped links, filtered items (including unchanged ones under [`watchlistChangesOnly`](#track-price-and-listing-changes)), and incomplete results appear only as log warnings.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. Fetch the rows:

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

On `FAILED`, retry later. On `ABORTED` or `TIMED-OUT`, the dataset holds only part of the results; say so.

All input fields are on the [input schema tab](https://apify.com/maximedupre/liga-pokemon/input-schema?fpr=qn4m5w). Calling the Actor from code: [API tab](https://apify.com/maximedupre/liga-pokemon/api?fpr=qn4m5w).

## Rows

One row is one single card (`itemType: "card"`) or one sealed product (`"sealedProduct"`). A field with no value is left out.

- Both: `name`, `url`, `priceBrl` `{lowest, average, highest}`, `listingCount`, `sellerCount`, `offers`, `salesSummary` `{unitsSoldRange, priceBrl}`, `searchInput`.
- Cards: `setName`, `setCode`, `collectorNumber`, `rarity`, `finishPrices` (price range per finish).
- Sealed products: `englishName`, `productKind`, `manufacturer`, `lastSaleDate`.

`priceBrl` covers listings for sale; `salesSummary` covers completed sales. Report which one you quote. On a card, `priceBrl` (and `priceUsd`, `priceEur`) is only the range LigaPokemon labels `Normal`; other finishes such as `Foil` have their own range in `finishPrices`. `offers` can be long: when you only need prices, add `&omit=offers,description` to the dataset URL.

## Price check for a card or sealed product

For "what is this card or box worth?" and comparing printings.

1. Build the input. Each name is a separate search.

   ```json
   {
     "findBy": "search",
     "searchQueries": ["Charizard"],
     "itemKind": "cards",
     "extraCurrencies": ["USD"],
     "maxResultsPerSearch": 10,
     "maxItems": 10
   }
   ```

   - `itemKind`: `cards`, `sealed`, or `all` (default).
   - Narrow with `setCodes` (exact LigaPokemon codes such as `BS`; leaves out sealed products), `minAveragePrice` / `maxAveragePrice` (BRL; drops items with no price), or `onlyForSale`.
   - When the user gave a LigaPokemon link (card, product, or search), send this input instead. It omits `itemKind`, because a link of the excluded kind saves no row.

     ```json
     {
       "findBy": "links",
       "urls": [{"url": "https://www.ligapokemon.com.br/?view=prod/view&pcode=136972"}],
       "maxResultsPerSearch": 10,
       "maxItems": 10
     }
     ```

2. [Run the Actor](#run-the-actor).
3. Report each item with its set and `collectorNumber`, the BRL range of each entry in `finishPrices` (of `priceBrl` for sealed products), and `listingCount`. A name search matches many printings, so keep them separate instead of averaging them.

## Value a deck, binder, collection, or wishlist

1. Build the input, one line per card: quantity, card name, collector number in parentheses. The quantity defaults to 1.

   ```json
   {
     "findBy": "cardList",
     "cardList": ["2 Charizard (4/102)", "4 Charizard ex (125/197)"],
     "maxItems": 0
   }
   ```

2. Merge lines for the same card and add their quantities. A repeated card yields one row with only one line's `quantity`, so the total would be too low.
3. [Run the Actor](#run-the-actor).
4. Read [references/card-list.md](references/card-list.md) to total the list and find the lines that have no price.

## Find sellers and listings to buy

For "who sells this card in Near Mint English, and for how much?"

1. Build the input. Use a card list line or a card link for one exact printing.

   ```json
   {
     "findBy": "cardList",
     "cardList": ["Charizard (4/102)"],
     "offerLanguages": ["Inglês", "Português"],
     "offerConditions": ["NM", "SP"]
   }
   ```

   For any other language or condition, take the exact value from [references/listings.md](references/listings.md#filter-values); a guessed value is rejected.

2. [Run the Actor](#run-the-actor).
3. Read [references/listings.md](references/listings.md) to rank the listings.

## Track price and listing changes

For repeat checks of the same cards or products.

1. Pick a stable `watchlistName`; the Actor remembers each item under it in the user's Apify account.

   ```json
   {
     "findBy": "cardList",
     "cardList": ["Charizard (4/102)"],
     "watchlistName": "vintage-binder",
     "watchlistChangesOnly": false
   }
   ```

2. [Run the Actor](#run-the-actor). The first run is the baseline: every row has `watchlist.status` `new`.
3. Run again later with the same name and items. Set `watchlistChangesOnly: true` to save (and pay for) only `new` and `changed` items. Each input whose items are all unchanged then logs `No results matched the selected options for "<input>".`, which is expected. Zero rows mean nothing changed only when the status message gives no rejection and the log has no warning other than that one or the exchange-rate one. Any other warning, such as a skipped card list line or link, means some input was not checked. With item filters set, that same "No results matched" warning can also mean the filters excluded the items.
4. Report `watchlist.status`, `previousPriceBrl` against `priceBrl`, and `addedListingCount` / `removedListingCount`.
5. For a recurring check, offer an Apify schedule with this input.

`changed` means `priceBrl` or the set of listings differs. On cards, a price move in another finish alone therefore reads `unchanged`. Only items this run looks at are compared, so keep the input and `maxItems` wide enough to cover them all.

## Gotchas

- Set `maxResultsPerSearch` and `maxItems` for name and search-link runs. Left out or `0`, they fetch every match (up to 800 cards and 800 sealed products per search).
- `maxItems` is shared by the whole run. Make it at least the number of names times `maxResultsPerSearch`, or some names get few or no rows. `maxResultsPerSearch` counts a name's cards and sealed products together.
- An item found by two inputs is saved once, under one `searchInput`.
- `offerLanguages` and `offerConditions` trim only `offers`. The item stays, and its price ranges, `listingCount`, and breakdowns ignore these two filters.
- `minAveragePrice` and `maxAveragePrice` test `priceBrl.average`.
- `priceUsd` and `priceEur` are reference-rate conversions from BRL (`exchangeRateDate`), not seller prices. If the rates are unavailable, the run returns BRL only.
