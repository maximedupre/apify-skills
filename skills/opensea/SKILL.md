---
name: opensea
description: "Collects public OpenSea NFT collection data: floor price, volume and owner stats, NFT listings with rarity and traits, sales and transfer activity, and offers. Use when an agent needs to compare NFT collections, shortlist NFTs to buy, review recent NFT sales, or gauge buyer offer demand from an OpenSea link, slug, or contract address, without an OpenSea account or API key."
---

# OpenSea NFT Collection Scraper

Pick the workflow below, adapt its JSON, save it as `input.json`, then run the block in [Run and fetch results](#run-and-fetch-results).

`collectionReferences` takes OpenSea collection links, slugs, or `chain/contractAddress` strings such as `ethereum/0xbd3531da5cf5857e7cfaa92426877b022e612cf8`. The limits `maxItems`, `maxActivityEvents` and `maxOffers` apply to each collection. An omitted or zero limit fetches everything, which can mean thousands of charged rows, so set the limit for your `target`.

Check the [input schema](https://apify.com/maximedupre/opensea/input-schema?fpr=qn4m5w) for every field and the [pricing page](https://apify.com/maximedupre/opensea/pricing?fpr=qn4m5w) for the run start, row and trait summary charges.

## Run and fetch results

Run this Bash block with curl, jq and `APIFY_TOKEN` set in the environment. It starts [OpenSea NFT Collection Scraper](https://apify.com/maximedupre/opensea?fpr=qn4m5w) once. Keep the run ID so you can resume polling after an interruption without paying for a second run. To cap spending, append `?maxTotalChargeUsd=1` (your amount) to the start URL; a run that reaches the cap stops saving rows. See the [API tab](https://apify.com/maximedupre/opensea/api?fpr=qn4m5w) for endpoint details.

```bash
set -eu
: "${APIFY_TOKEN:?Set APIFY_TOKEN}"
api=https://api.apify.com/v2
request() {
  curl -fsS -H "Authorization: Bearer $APIFY_TOKEN" "$@"
}
run=$(request -X POST -H 'Content-Type: application/json' \
  --data-binary @input.json https://api.apify.com/v2/acts/maximedupre~opensea/runs)
runId=$(jq -er '.data.id' <<<"$run")
echo "Run $runId" >&2
while true; do
  run=$(request "$api/actor-runs/$runId")
  status=$(jq -er '.data.status' <<<"$run")
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 5 ;;
  esac
done
echo "$runId $status" >&2
dataset=$(jq -er '.data.defaultDatasetId' <<<"$run")
request "$api/datasets/$dataset/items?format=json" > "$runId.json"
jq -r 'group_by(.collectionReference)[] | "\(.[0].collectionReference): \(length) rows"' "$runId.json"
if [ "$status" != SUCCEEDED ]; then
  jq '.data | {status, statusMessage}' <<<"$run" >&2
  exit 1
fi
```

The results are in `<runId>.json`. If the run does not succeed, report its ID and status and treat any rows as partial. Before answering, compare the printed row counts with your input, because a `SUCCEEDED` run can miss a collection (see [Gotchas](#gotchas)).

## Compare collections

For floor price, volume, sales, owners, supply and listed count side by side.

1. Put every collection in `collectionReferences`.
2. Run and fetch results. Each `collectionOverview` row holds its figures under `market`.
3. Compare across chains with `market.floorPrice.usd` and `market.totalVolume.usd`. Report `verificationStatus` so an unverified lookalike is not mistaken for the real collection.

```json
{"target":"collectionOverview","collectionReferences":["pudgypenguins","https://opensea.io/collection/claynosaurz"]}
```

## Shortlist NFTs to buy

For the cheapest NFTs of a collection with their rarity, traits, last sale and best offer.

1. Set `maxItems`. Rows come cheapest first, so a small limit covers the low end of the collection only. Turn on `includeTraitSummaries` if you need to know how common each trait value is (`maxTraitSummaries: 0` gets all trait types; the default is 10).
2. Run and fetch results. Keep rows with `market.listing` for NFTs that are for sale, then filter on `attributes[]` or `rarity.rank` (a lower rank is rarer). The input has no price or trait filter.
3. Report `name`, `market.listing.price`, `rarity.rank`, `market.lastSale.price`, `market.bestOffer.price` and `url`. Say how many NFTs you checked.

```json
{"target":"nftItems","collectionReferences":["pudgypenguins"],"maxItems":50,"includeTraitSummaries":true,"maxTraitSummaries":0}
```

Trait counts are in `collection.traitSummaries[].values[]` as `value` and `itemCount`.

## Review sales and other activity

For sale prices, new listings, transfers and offers in a collection's activity feed.

1. Choose `activityTypes` from `sales`, `listings`, `transfers`, `collectionOffers`, `traitOffers`. Omitting it selects all five, so ask for `sales` alone when analyzing prices. Set `maxActivityEvents`.
2. Run and fetch results. Sort by `occurredAt`. There is no date filter, so check the oldest row; if it does not reach the period you need, rerun with a larger limit.
3. Summarize prices by count, median and range of `payment.amount`, separately for each `payment.currency`, because amounts in different tokens cannot be mixed. For one combined figure, use `payment.usd` instead. State how many rows lack the value you summarized and the time span the rows cover. `accounts.from` is the seller in sales and listings and the bidder in offers; `accounts.to` is the buyer in sales. Link `item.url` for notable trades.

```json
{"target":"activity","collectionReferences":["pudgypenguins"],"activityTypes":["sales"],"maxActivityEvents":100}
```

## Gauge offer demand

For what buyers are offering right now.

1. Choose the view:
   - `offerPriceLevels`: collection offers grouped by US dollar price, highest first. Use it for the top offer and market depth.
   - `activeOffers`: single open offers with bidder wallet and expiry, collection-wide offers first, then trait offers. Use it for trait offers or bidder analysis.
2. Run and fetch results.
3. For levels, report `priceUsd`, `offerCount`, `bidderCount` and `totalValueUsd`. For offers, group by `traits` (absent on collection-wide offers) and compare `price.amount` within one `price.currency`. `price.amount` is per NFT and `unfilledQuantity` is how many NFTs the offer still wants.

```json
{"target":"offerPriceLevels","collectionReferences":["pudgypenguins"],"maxOffers":10}
```

```json
{"target":"activeOffers","collectionReferences":["claynosaurz"],"maxOffers":200}
```

Do not treat a limited `activeOffers` sample as the highest offers: it is not ranked by price and may stop before the trait offers. Omit `maxOffers` when you need the complete book, after checking the cost.

## Gotchas

- A misspelled or missing collection, or one that could not be read while others were, only logs a warning. The run still succeeds, so report any input with no rows as not retrieved rather than as having no sales or offers. A spending cap can also leave later collections without rows, and a read error partway can leave one collection incomplete. The same collection listed twice (link and slug) is saved once, under one `collectionReference`.
- Overview rows keep collection fields at the top level. Every other row nests them under `collection`, repeated on each row; select the fields you need with jq before reading a large result.
- `target: "combined"` returns overview, NFT and activity rows in one dataset, without offers. Split them by `recordType`. `maxItems` and `maxActivityEvents` both apply.
- A missing field means OpenSea gave no value. A US dollar value (`usd`) can be absent from any price, and is normally absent on trait offers and many other offers, so do not treat it as zero.
- The Actor reads public collection data. Wallet portfolios, private data, trading and minting are outside its scope.
