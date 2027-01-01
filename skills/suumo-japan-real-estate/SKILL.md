---
name: suumo-japan-real-estate
description: "Collects SUUMO (suumo.jp) Japan property listings (rentals, condos, houses, land) with yen prices, sizes, stations, photos, and agency details. Use when the user wants to find an apartment to rent in Japan, shortlist homes or land to buy, compare Japanese real estate prices by prefecture, ward, or SUUMO search, or read and translate SUUMO listing links."
---

# SUUMO Japan real estate

Runs the [SUUMO Japan Real Estate Scraper](https://apify.com/maximedupre/suumo-japan-real-estate?fpr=qn4m5w) on Apify. One dataset item is one listing. Needs `APIFY_TOKEN`, `curl`, and `jq`.

Pick the use case, build its input, then follow [Run the Actor](#run-the-actor):

- [Find a home to rent](#find-a-home-to-rent)
- [Shortlist condos and houses to buy](#shortlist-condos-and-houses-to-buy)
- [Screen land for building](#screen-land-for-building)
- [Compare asking prices across areas](#compare-asking-prices-across-areas)
- [Read specific SUUMO links](#read-specific-suumo-links)

## Choose where to search

`findBy` selects one of two modes, and each mode ignores the other mode's fields.

| Need | Input |
| --- | --- |
| Whole prefectures | `findBy: "prefecture"` with `prefectures` (lowercase names such as `tokyo`, or `all`) and `propertyTypes` (`rent`, `usedCondo`, `newCondo`, `usedHouse`, `newHouse`, `land`, or `all`) |
| A ward or city, or filters such as budget, floor plan, or station | `findBy: "links"` with `startUrls: [{"url": "..."}]` |

Prefecture search has no price, size, or city filters. To narrow at the source, which also avoids paying for listings you would discard, use links:

- Ward or city page: `https://suumo.jp/<section>/<prefecture>/sc_<ward>/`, where `<section>` is `chintai` (rentals), `ms/chuko` (used condos), `ms/shinchiku` (new condos), `chukoikkodate` (used houses), `ikkodate` (new houses), or `tochi` (land). Example: `https://suumo.jp/chintai/tokyo/sc_shibuya/`.
- Filtered search: ask the user to set filters on the desktop site and paste the resulting link. The filters are kept.

Always set `maxItems` on a first run. It caps the whole run, and leaving it out or `0` collects every match, which can be very large and costly for a big area.

Searches in one run share that cap unevenly. When the user wants a sample from each area or property type, start one run per area and type.

[Input schema](https://apify.com/maximedupre/suumo-japan-real-estate/input-schema?fpr=qn4m5w) lists every field.

## Run the Actor

1. Save the use case input to `input.json`.
2. Start the run. To cap spend, append `?maxTotalChargeUsd=<dollars>` to the URL. Charges are per run start and per saved listing; see [pricing](https://apify.com/maximedupre/suumo-japan-real-estate/pricing?fpr=qn4m5w).

   ```bash
   run=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~suumo-japan-real-estate/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json)
   RUN_ID=$(jq -r .data.id <<<"$run"); DATASET_ID=$(jq -r .data.defaultDatasetId <<<"$run")
   ```

   If `RUN_ID` is `null`, print `$run`: it holds the API error.

3. Poll until the status is terminal.

   ```bash
   while :; do
     run=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" -H "Authorization: Bearer $APIFY_TOKEN")
     status=$(jq -r .data.status <<<"$run")
     case "$status" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT|null) break ;; esac
     sleep 5
   done
   jq '.data | {status, statusMessage}' <<<"$run"
   ```

4. Fetch the items. A run that did not succeed can still hold saved, paid-for listings, so fetch before you retry.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o items.json
   ```

The run log explains skipped, lost, and capped listings:

```bash
curl -sS "https://api.apify.com/v2/logs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN"
```

For other ways to call the Actor, see the [API tab](https://apify.com/maximedupre/suumo-japan-real-estate/api?fpr=qn4m5w).

## Find a home to rent

1. Get the area, monthly budget, floor plan, and needs (pets, second occupant, walk time). Prefer a ward page or the user's filtered link.
2. Run with input like:

   ```json
   {"findBy": "links", "startUrls": [{"url": "https://suumo.jp/chintai/tokyo/sc_shibuya/"}], "maxItems": 100}
   ```

3. Read [rental costs and needs](references/rent.md) once the items are fetched, and rank them by real monthly cost within the user's limits into `shortlist.json`.
4. Filter `shortlist.json` on walk time (see [Gotchas](#gotchas)) and on the other needs, using the Japanese terms in that reference.
5. Report a shortlist in the user's language with each `url` and the other move-in costs that reference lists.

## Shortlist condos and houses to buy

1. Get the area, budget, property types, and minimum size.
2. Run with input like:

   ```json
   {"findBy": "prefecture", "prefectures": ["osaka"], "propertyTypes": ["usedCondo"], "maxItems": 100}
   ```

3. Read [comparing homes for sale](references/buy.md) once the items are fetched, and write the listings within the user's budget, size, floor plan, build date, and walk-time limits to `candidates.json`. Apply the range and walk-time rules in [Gotchas](#gotchas).
4. Compute price per m² on `candidates.json` with that reference.
5. Report the shortlist with each `url` and the facts that reference lists.

## Screen land for building

1. Get the area, budget, lot size, and the size of building the user wants.
2. Run with input like:

   ```json
   {"findBy": "links", "startUrls": [{"url": "https://suumo.jp/tochi/tokyo/sc_setagaya/"}], "maxItems": 100}
   ```

3. Read [building size and lot risks](references/land.md) once the items are fetched, and write the affordable, large-enough lots with their building ceilings to `lots.json`.
4. Filter `lots.json` by `zoningDistricts` and walk time, and compare the building the user wants with the ceilings.
5. Report the fitting lots with each `url` and the risks that reference says to flag.

## Compare asking prices across areas

1. Get the areas and the property types to compare.
2. Start one run per area and type, all with the same `maxItems`, and save each result to its own file. Input like:

   ```json
   {"findBy": "prefecture", "prefectures": ["osaka"], "propertyTypes": ["usedCondo"], "maxItems": 200}
   ```

   For a ward or a filtered SUUMO search, use its link in links mode.

3. Read [median asking price per m²](references/compare.md) once the items are fetched, and compute the count and median for each file.
4. Report one row per area and type with the median and count. Say that it compares a sample of current asking prices in SUUMO's order, not a random sample or sale prices.

## Read specific SUUMO links

Use it when the user pastes links to translate, check, or compare.

1. Split the links. A listing link has an `nc_`, `jnc_`, or `bc_` ID; any other is a search or area link.
2. Put all listing links into one run without `maxItems`. Property types can be mixed.

   ```json
   {"findBy": "links", "startUrls": [{"url": "https://suumo.jp/ms/shinchiku/tokyo/sc_itabashi/nc_67734880/"}]}
   ```

3. Put search and area links into a separate run with `maxItems`, so that their results cannot use up the cap before the pasted listings are saved.
4. In the listing run, match items to links by the ID in `url`, because the Actor normalizes links. A link with no item was skipped, gone, unreadable, or cut by a spend cap: read the run log and tell the user which ones are missing and why.
5. Present the facts side by side, translated, with `url` and `agency` (name, phone, website) so the user can contact the lister.

## Gotchas

- `SUCCEEDED` with an empty dataset can mean bad input. Read `statusMessage` and the run log. Prefecture search needs `prefectures`; leaving out `propertyTypes` searches all six types.
- Only `suumo.jp` desktop links are read. Mobile, shortened, and other-site links are skipped with a warning.
- Text values stay as SUUMO writes them, mostly Japanese. Translate for the user and keep URLs unchanged.
- A missing field means the listing states no value. Treat it as unknown, not as zero. A missing `depositYen` or `keyMoneyYen` often means none, so the rental ranking counts it as 0; tell the user to confirm with the agency. `parkingFeeYen: 0` does mean free.
- A range puts the lowest value in `priceYen`, `floorAreaSqm`, and `landAreaSqm`, and the highest in `priceMaxYen`, `floorAreaMaxSqm`, and `landAreaMaxSqm`. Test a minimum size against the highest, for example `(.floorAreaMaxSqm // .floorAreaSqm) >= 60`, and a budget against the lowest. Tell the user that the larger size can cost more than the lowest price.
- A station entry with `busMinutes` gives `walkMinutes` to the bus stop, not to the station. Filter walk time like this: `any(.stationAccess[]?; .walkMinutes and .walkMinutes <= 10 and (.busMinutes | not))`.
- The same home can appear as several listings from different agencies. Group by `address`, `floorAreaSqm`, `floorPlan`, and `unitFloor` before you count or shortlist.
- `rank` is the position within one search, not a quality score.
- Prices are in yen. If you convert, state the exchange rate and its date.
