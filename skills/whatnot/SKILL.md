---
name: whatnot
description: "Gets public Whatnot data by running the Whatnot Scraper Actor on Apify. Use when the user wants Whatnot listing asking prices, a seller's shop, profile or reviews, live, scheduled or past shows, top sellers in a category, or alerts for new listings and price or bid changes."
---

# Whatnot Scraper

Runs the Apify Actor `maximedupre~whatnot` ([Store page](https://apify.com/maximedupre/whatnot?fpr=qn4m5w)). It reads public Whatnot data and needs only `APIFY_TOKEN` in the environment, no Whatnot account.

Every run is charged per saved row, and extras such as reviews or show listings are charged per item ([pricing](https://apify.com/maximedupre/whatnot/pricing?fpr=qn4m5w)). Start small with `maxItems`, then raise it.

## Run the Actor

1. Write the input of the matching use case below to `input.json`.
2. Start the run. Add `?maxTotalChargeUsd=<usd>` to the URL when the user gives a budget, and `timeout=<seconds>` (such as `3600`) for a large or uncapped run.

   ```sh
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~whatnot/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId`.
3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```sh
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the rows:

   ```sh
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. Read the log for warning lines (`⚠️`), which name values or filters that gave nothing or could not be read:

   ```sh
   curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   Report those gaps to the user with the results.

Every input field is on the [input schema tab](https://apify.com/maximedupre/whatnot/input-schema?fpr=qn4m5w), and raw API details are on the [API tab](https://apify.com/maximedupre/whatnot/api?fpr=qn4m5w).

## Compare listing asking prices

For pricing an item, sourcing stock, or surveying what is for sale.

1. Pick `findBy`: `keywords` with `keywords`; `category` with `category` (name or slug); `searchUrl` with `searchUrls`; or `directUrl` with `directUrls` (listing, shop, show, category, or tag links). Link lists take objects: `[{"url": "https://www.whatnot.com/..."}]`.
2. When the user narrows by format, price, condition, grading, seller, or country, read [listing filters](references/listing-filters.md).
3. Run:

   ```json
   {"resultType": "listings", "findBy": "keywords", "keywords": ["charizard psa 10"], "maxItems": 50}
   ```

4. Summarize `price.amount` per `price.currency` (do not mix currencies), with `title`, `condition`, `grade`, `seller.username`, and `sourceUrl`. These are asking prices, not sold prices, so say so.

## Vet a seller

For judging a seller before buying or partnering, or studying a competitor's shop.

1. Put usernames (or seller IDs) in `sellerUsernames`.
2. Turn on only the extras the question needs. Each is off by default and capped at 10 per seller (`0` means all): `includeReviews`/`maxReviewsPerSeller`, `includeShopListings`/`maxShopListingsPerSeller`, `includeShowHistory`/`maxShowsPerSeller`, `includeVideoClips`/`maxVideoClipsPerSeller`. `minReviewRating` keeps only reviews with at least that many stars.
3. Run:

   ```json
   {"resultType": "sellerProfiles", "findSellersBy": "sellerUsername", "sellerUsernames": ["tagteamtrading"], "includeReviews": true, "maxReviewsPerSeller": 20, "includeShopListings": true}
   ```

4. Report `rating`, `reviewCount`, `soldCount`, `followerCount`, `isVerified`, `isPremierShop`, `averageShippingDays`, and patterns in `reviews.items`.

To list the whole shop as one row per listing instead, use `"resultType": "listings", "findBy": "sellerUsername"`. There, `keywords` entries are joined into one search inside the shop, so leave `keywords` out to get every listing.

## Find sellers in a niche

For building a shortlist of sellers or competitors.

1. Pick the source. It decides which filters work:

   | `findSellersBy` | Finds | Filters that apply |
   |---|---|---|
   | `category` (with `category`) | the category leaderboard | `minFollowers`, `minItemsSold`, `liveSellersOnly`, `leaderboardPeriod` (`currentDay`, `currentWeek`, `live`) |
   | `productKeywords` (with `keywords`) | sellers of matching listings | the [listing filters](references/listing-filters.md) |
   | `keywords` (with `keywords`) | user profiles matching the words | `minFollowers`, `minItemsSold`, `liveSellersOnly` |

2. Run:

   ```json
   {"resultType": "sellerProfiles", "findSellersBy": "category", "category": "trading_card_games", "leaderboardPeriod": "currentWeek", "minFollowers": 1000, "maxItems": 20}
   ```

3. Rank by what the user cares about (`rank`, `soldCount`, `rating`, `followerCount`) and give each `sourceUrl`.

## Find live, scheduled, or past shows

For planning what to watch, scouting show times and audiences, or finding giveaways.

1. Pick `findShowsBy`: `category`, `directUrl` (show, seller, tag, or category links), or `sellerUsername`. Keywords cannot find shows.
2. For a category, set `showStatuses` to `["live"]`, `["scheduled"]`, or leave it out for both. `categoryShowOrder: "viewerCount"` puts the biggest audiences first. `minWatchlistCount` narrows category shows, and `showStartsAfter` and `showStartsBefore` (`YYYY-MM-DD`, UTC) narrow the scheduled ones.
3. For what a show offers, add `includeShowListings` or `includeGiveaways` (10 per show by default).
4. Run:

   ```json
   {"resultType": "liveShows", "findShowsBy": "category", "category": "trading_card_games", "showStatuses": ["live"], "categoryShowOrder": "viewerCount", "includeGiveaways": true, "maxItems": 10}
   ```

5. Report `title`, `status`, `startTime`, `viewerCount`, `watchlistCount`, `seller.username`, and `sourceUrl`.

A seller gives past shows only, so leave `showStatuses` out with `sellerUsername`.

## Watch a search or shop for changes

For new-listing and price or bid alerts. Works with `listings` and `mixedSearch`.

1. Set `monitorChanges: true` and `maxItems: 0`. The first view is saved as the baseline only when the whole result is read, so a row cap or budget that is reached prevents it. Because of that, watch a seller shop or a narrow search to keep cost low.

   ```json
   {"resultType": "listings", "findBy": "sellerUsername", "sellerUsernames": ["tagteamtrading"], "monitorChanges": true, "maxItems": 0}
   ```

2. Run it once for the baseline: it returns every listing, without `monitoring.changeTypes`.
3. Run the same input later, on the user's schedule. Only new or changed listings are returned, so zero rows with no warnings means no change.
4. Report `monitoring.changeTypes` (`newListing`, `askingPriceChanged`, `bidChanged`) with `monitoring.previousPrice` or `monitoring.previousBid` against `price` or `currentBid`.

The baseline is kept per submitted value in the user's Apify account. Keep the values and filters identical between runs, because a changed filter can make old listings look new.

## Gotchas

- `SUCCEEDED` with zero rows does not prove that nothing exists. The input may have been refused (read `data.statusMessage`) or a value may not have been read (read the log). A "Could not process" warning means unknown, so retry that value before telling the user there are no results.
- Fields that belong to another result type or search choice are ignored without a warning. Check the search choice field: `findBy` is for listings only; the others are `findShowsBy`, `findSellersBy`, `findCategoriesBy`, and `findMixedBy`.
- `maxItems` caps rows for the whole run, not per submitted value. Raise it when you submit many values.
- An item found through two values is saved once, under the first `inputValue`.
