---
name: boardgameoracle
description: "Compares board game prices store by store from Board Game Oracle (US, GB, CA, AU, NZ) by running an Apify Actor. Use when the user asks where to buy a board game or expansion cheapest, whether a price is good, which board games have price drops or sell below their median price, or which expansions or base games a game has and what they cost."
---

# Board Game Oracle Scraper

Runs the Apify Actor [`maximedupre/boardgameoracle`](https://apify.com/maximedupre/boardgameoracle?fpr=qn4m5w). One dataset item is one board game or expansion, with its store offers, price facts, and game details. The run needs the `APIFY_TOKEN` environment variable and no Board Game Oracle account.

Every run costs money: a run start charge plus a charge per saved game ([pricing](https://apify.com/maximedupre/boardgameoracle/pricing?fpr=qn4m5w)). So bound every run with `maxItems` or `maxGamesPerName`.

## Run protocol

Every use case runs these steps with its own `input.json`.

1. Write the input to `input.json`. All input fields: [input schema](https://apify.com/maximedupre/boardgameoracle/input-schema?fpr=qn4m5w).
2. Start the run, wait for a terminal status, and fetch the items:

```bash
api=https://api.apify.com/v2
auth="Authorization: Bearer $APIFY_TOKEN"
die() { echo "$1" >&2; cat "$2" >&2; exit 1; }
curl -sS --fail-with-body --max-time 60 -o run.json -X POST "$api/acts/maximedupre~boardgameoracle/runs" \
  -H "$auth" -H 'Content-Type: application/json' -d @input.json || die "Run not started" run.json
run_id=$(jq -r .data.id run.json)
dataset_id=$(jq -r .data.defaultDatasetId run.json)
echo "run $run_id dataset $dataset_id"
while :; do
  curl -sS --fail-with-body --max-time 60 --retry 5 -o run.json "$api/actor-runs/$run_id" -H "$auth" \
    || die "Polling failed for run $run_id" run.json
  status=$(jq -r .data.status run.json)
  case $status in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
  sleep 5
done
echo "$status $(jq -r '.data.statusMessage // ""' run.json)"
curl -sS --fail-with-body --max-time 300 --retry 5 -o items.json "$api/datasets/$dataset_id/items?format=json" -H "$auth" \
  || die "Fetch failed for dataset $dataset_id" items.json
```

If the script stops after printing the run id, the run exists and may still be charging: repeat the poll and fetch with those ids, because starting again pays for a second run.

3. Read the run log for warnings: `curl -sS --fail-with-body --max-time 60 "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"`. A `SUCCEEDED` run can be partial, and the log says which results are missing. Tell the user when it is.

To cap the spend of one run, add `?maxTotalChargeUsd=<amount>` to the start URL. Endpoint details: [API tab](https://apify.com/maximedupre/boardgameoracle/api?fpr=qn4m5w).

## Compare store prices for named games

For "where is this game cheapest?" and "is this a good price?".

1. Write one `gameNames` entry per game. Pick the `market` of the user's country: `US` (default), `GB`, `CA`, `AU`, or `NZ`. It sets the stores and the currency.

```json
{
  "findGamesFrom": "nameSearch",
  "gameNames": ["Catan", "Wingspan"],
  "maxGamesPerName": 5,
  "market": "US"
}
```

2. Run the protocol.
3. Pick the item the user means for each name. A search also returns expansions and other editions, so match `name`, `gameType`, and `publicationYear`, not `rank` alone. If none match, raise `maxGamesPerName` and run again.
4. List the in-stock offers, cheapest first:

```bash
jq '.[] | {name, publicationYear, boardGameOracleUrl, priceStats,
  offers: [.offers[]? | select(.availability == "In stock" and .price)
    | {storeName, productName, price, currency, shippingTerms, pickupLocations, lastCheckedAt}]
    | sort_by(.price)}' items.json
```

5. Report the cheapest offers with store, price, currency, shipping terms, and check date. Check that `productName` is the same game and edition. To judge the price, compare it with `priceStats.thirtyDayLowPrice` and `priceStats.fiftyTwoWeekLowPrice`.

## Find board game deals

For "what is on sale?", gift ideas, and deals that fit a group.

1. Choose the list. `priceDrops`: prices that fell over the last day, then over the last week. `belowMedianPrice`: prices under the game's median price. Neither list takes a search term or a filter.
2. Set `maxItems`. The lists can be long, and you pay for every saved game, including those you filter out later.

```json
{
  "findGamesFrom": "belowMedianPrice",
  "market": "GB",
  "maxItems": 50
}
```

3. Run the protocol.
4. Filter to what the user wants and that is in stock. This example keeps games for 4 players that play in 60 minutes or less:

```bash
jq '[.[]
  | select(.minPlayers and .maxPlayTimeMinutes
      and .minPlayers <= 4 and .maxPlayers >= 4 and .maxPlayTimeMinutes <= 60)
  | .offers = [.offers[]? | select(.availability == "In stock" and .price)]
  | select(.offers != [])
  | {rank, name, gameType, bggAverageRating, boardGameOracleUrl, priceStats,
     best: (.offers | min_by(.price))}]
  | sort_by(.rank)' items.json
```

Keep the existence checks when you change the filter: `jq` sorts a missing value below every number, so it would pass a `<=` test.

5. Present the deals. For a "biggest discount" ranking, sort by `priceStats.discountFromMedianPercent` (larger is further below median) or `priceStats.weekPriceChangePercent` (negative is a drop).

## Find expansions or base games and price them

For "what expansions exist for my game, and what do they cost?" and "which game does this expansion need?".

1. Search the game:

```json
{
  "findGamesFrom": "nameSearch",
  "gameNames": ["Catan"],
  "maxGamesPerName": 5,
  "market": "US"
}
```

2. Run the protocol and pick the matching item.
3. Read `expansions` (for a base game) or `baseGames` (for an expansion). Each entry has `name` and `boardGameOracleUrl`, but no prices. Stop here if the user only wants the names.
4. For prices, choose the entries the user cares about (popular games list dozens) and search their names in a second run with the same `market`:

```json
{
  "findGamesFrom": "nameSearch",
  "gameNames": ["Catan: Seafarers", "Catan: Cities & Knights"],
  "maxGamesPerName": 3,
  "market": "US"
}
```

5. Match the second run's items to the entries by `boardGameOracleUrl`, then list their offers with the `jq` command from [Compare store prices for named games](#compare-store-prices-for-named-games). For an entry with no match, search it again with a higher `maxGamesPerName`.

## Gotchas

- A `SUCCEEDED` run with no items can mean invalid input, such as a name search without `gameNames`. `data.statusMessage` says why.
- `maxItems` caps the whole run and is not shared evenly between names. To cover every name, bound the run with `maxGamesPerName` and leave `maxItems` out.
- A game found by two names is saved once, with one of those names in `searchName`. Match by `name`, not only `searchName`.
- Items are not stored in `rank` order. Sort by `rank`, which restarts for each name.
- Only `rank`, `name`, and `boardGameOracleUrl` are always present (plus `searchName` in a name search). `offers`, `priceStats`, and `availability` can be missing.
- `lastCheckedAt` can be months old. Give the date and ask the user to confirm the price at the store.
- `price` and `shippingTerms` are separate. Do not present `price` as the delivered total.
