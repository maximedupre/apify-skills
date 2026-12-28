---
name: spothero-parking
description: "Gets SpotHero parking quotes with total price, availability, walking time, height limits, fees and booking links, using the Apify Actor maximedupre/spothero-parking. Use when the user wants to find or compare parking near a US address, airport, stadium, venue or city for given dates and times, check which garage fits a vehicle or offers EV charging or valet, track parking prices over time, or get data from SpotHero links."
---

# SpotHero parking quotes

Runs the Apify Actor [`maximedupre/spothero-parking`](https://apify.com/maximedupre/spothero-parking?fpr=qn4m5w). It returns one row per parking facility for each destination or SpotHero link. It reads listings only: the user books and pays on SpotHero through `bookingUrl`.

Needs `curl`, `jq` and an Apify API token in `APIFY_TOKEN`.

## Pick the use case

- The user wants parking for a visit, trip or event: [Compare parking for a visit](#compare-parking-for-a-visit).
- The user has a tall or large vehicle, or needs a feature such as EV charging: [Find parking that fits the vehicle](#find-parking-that-fits-the-vehicle).
- The user wants to know how price or availability changes: [Track price and availability](#track-price-and-availability).

If the user gives SpotHero links instead of places and times, read [references/links.md](references/links.md) and build the input from it.

## Run the Actor

Every use case runs these steps with its own `input.json`.

1. Start the run. `maxTotalChargeUsd` caps what the run can cost; set it to the user's budget.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~spothero-parking/runs?maxTotalChargeUsd=2" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json); DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED` or `TIMED-OUT`. `waitForFinish` makes each request wait up to 60 seconds.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN" | jq '.data | {status, statusMessage}'
   ```

3. Fetch the rows.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

4. Read the run log before you report. A `SUCCEEDED` run can still have skipped a search or lost rows, and only the log and `statusMessage` say why.

   ```bash
   curl -sS "https://api.apify.com/v2/logs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   On `FAILED` or `TIMED-OUT`, rows already saved are still usable; say that the set is partial, or run again later.

## Compare parking for a visit

1. Get the place (with city and state), and the start and end date and time, in local time at the destination.
2. Write `input.json`. Several places go in one `destinations` array.

   ```json
   {
     "searchMode": "destination",
     "destinations": ["Fenway Park, Boston, MA"],
     "startDate": "1 day",
     "startTime": "17:00",
     "endDate": "1 day",
     "endTime": "23:00",
     "maxDistanceFeet": 2640
   }
   ```

   Choose the result set by the question:
   - Cheapest or best value: set `maxDistanceFeet` (5280 is one mile) and omit both limits.
   - Closest: set `"sortBy": "distance"` and `maxItemsPerSearch`.
   - A quick shortlist: keep SpotHero's order and set `maxItemsPerSearch`.

3. [Run the Actor](#run-the-actor).
4. Shape the rows for the question. Cheapest or best value: rank by price.

   ```bash
   jq 'map(select(.isAvailable and .totalPrice != null)) | sort_by(.totalPrice) | .[:5]
     | map({destination, facilityName, totalPrice, currency, walkingTimeMinutes, averageRating, quotedParkingEndTime, additionalFees, bookingUrl})' items.json
   ```

   Closest or shortlist: keep the Actor's order, which `rank` holds within each destination.

   ```bash
   jq 'map(select(.isAvailable)) | sort_by(.destination, .rank) | group_by(.destination) | map(.[:5]) | add // []
     | map({destination, rank, facilityName, straightLineDistanceFeet, totalPrice, currency, walkingTimeMinutes, averageRating, quotedParkingEndTime, additionalFees, bookingUrl})' items.json
   ```

5. Report the options with distance (for closest), price, walking time, rating and `bookingUrl`. Add any `additionalFees`, because `totalPrice` may not cover them.

## Find parking that fits the vehicle

1. Get the place, times and the need: vehicle height in inches, a large vehicle, or a feature (EV charging, covered, valet, self park, wheelchair access).
2. Write `input.json` without limits.

   ```json
   {
     "searchMode": "destination",
     "destinations": ["81 W Lake St, Chicago, IL"],
     "startDate": "1 day",
     "startTime": "09:00",
     "endDate": "1 day",
     "endTime": "17:00",
     "maxDistanceFeet": 2640
   }
   ```

3. [Run the Actor](#run-the-actor).
4. For a height need, split rows into fits, unknown and too low (`need` is the vehicle height in inches):

   ```bash
   jq --argjson need 80 'map(select(.isAvailable)
       | . + {limit: ([.vehicleSizeLimits.heightClearanceInches, .vehicleSizeLimits.maxHeightInches] | map(select(. != null)) | min)})
     | group_by(if .limit == null then "unknown" elif .limit >= $need then "fits" else "tooLow" end)
     | map({group: (if .[0].limit == null then "unknown" elif .[0].limit >= $need then "fits" else "tooLow" end),
            rows: map({facilityName, limit, totalPrice, restrictions, bookingUrl})})' items.json
   ```

   For a feature, match `amenities` without case:

   ```bash
   jq 'map(select(.isAvailable and any(.amenities[]?; test("ev charging"; "i"))))
     | map({facilityName, totalPrice, amenities, bookingUrl})' items.json
   ```

5. For a large vehicle, report `oversizeVehiclePolicy`: quotes are for a standard vehicle, so its fee comes on top of `totalPrice`.
6. Report matches, then unknowns as "check with the facility". A missing field means SpotHero gave no data, not that the facility has no limit or feature. Read `restrictions` too, since some height rules appear only there.

## Track price and availability

1. Fix the search: the same destination or link, and absolute dates (`YYYY-MM-DD`). A relative date such as `1 day` moves with each run, so prices would compare different days.
2. Write `input.json`. Replace the dates with the user's future dates.

   ```json
   {
     "searchMode": "destination",
     "destinations": ["Los Angeles International Airport, CA"],
     "startDate": "2027-01-15",
     "startTime": "06:00",
     "endDate": "2027-01-18",
     "endTime": "20:00",
     "maxDistanceFeet": 10560,
     "includeUnavailable": true
   }
   ```

   `includeUnavailable` keeps sold-out facilities as rows, so a sell-out shows as a change.

3. [Run the Actor](#run-the-actor) and keep `items.json` as the snapshot, for example `old.json`.
4. Run the same input later as `new.json`. For repeated runs, the [API tab](https://apify.com/maximedupre/spothero-parking/api?fpr=qn4m5w) and Apify schedules can automate step 3.
5. Compare by destination and `facilityId`:

   ```bash
   jq -n --slurpfile old old.json --slurpfile new new.json '
     def key: "\(.destination // .searchPageUrl)|\(.facilityId)";
     ($old[0] | map({(key): .}) | add // {}) as $before
     | ($new[0] | map({(key): true}) | add // {}) as $after
     | {changed: ($new[0] | map($before[key] as $o
           | {destination, facilityName, isNew: ($o == null), oldPrice: $o.totalPrice, newPrice: .totalPrice, wasAvailable: $o.isAvailable, isAvailable})
           | map(select(.isNew or .oldPrice != .newPrice or .wasAvailable != .isAvailable))),
        gone: ($old[0] | map(select($after[key] | not) | {destination, facilityName, oldPrice: .totalPrice}))}'
   ```

6. Report `changed` and `gone`. A `gone` facility is no longer listed for this search, which is not proof that it sold out. If `new.json` is empty, check the run log before reporting changes.

## Gotchas

- `totalPrice` is for the quoted period, which can be longer than asked. Compare `quotedParkingEndTime` with `parkingEndTime` and tell the user.
- Compare users' costs with `totalPrice`, not `advertisedPrice`.
- Zero rows with `SUCCEEDED` often means bad input or no match, not that no parking exists.
- Relative dates count from the run's UTC date, which can be a day ahead of US local time. When the user names a day, send `YYYY-MM-DD`.
- The Actor cannot sort by price or filter by vehicle or feature, and limits apply before your own `jq`. A limit can cut off the cheapest or the only matching facility.
- `maxItems` caps the whole run, so one destination can use most of it. For an even comparison, use `maxItemsPerSearch`.
- Each saved facility is charged, plus a run start charge. Check the [pricing tab](https://apify.com/maximedupre/spothero-parking/pricing?fpr=qn4m5w) for cost questions. A run that reaches `maxTotalChargeUsd` returns a partial set.
- Monthly parking and event parking are not searched, and links that select them are skipped. For an event, use the venue as the destination with the event's times.
- Coverage is US places.

All input fields: [input schema tab](https://apify.com/maximedupre/spothero-parking/input-schema?fpr=qn4m5w).
