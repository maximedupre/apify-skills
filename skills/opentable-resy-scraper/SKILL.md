---
name: opentable-resy-scraper
description: "Collects OpenTable and Resy restaurant profiles for local restaurant research, known-venue enrichment, and reservation availability checks. Use when an agent needs restaurant lists by city or coordinates, restaurant contact details and ratings, or dining availability for a date and party size."
---

# OpenTable + Resy Scraper

Run the [Actor](https://apify.com/maximedupre/opentable-resy-scraper?fpr=qn4m5w) to collect public restaurant profiles; it does not place reservations. Choose a workflow below, save its JSON as `input.json`, then follow **Run and retrieve results**.

Use the [input schema](https://apify.com/maximedupre/opentable-resy-scraper/input-schema?fpr=qn4m5w) for supported fields and constraints. Set `maxItems` explicitly for a bounded run: omitting it or using `0` collects all available restaurant rows across all input items and platforms. Check [pricing](https://apify.com/maximedupre/opentable-resy-scraper/pricing?fpr=qn4m5w) before estimating costs.

## 1. Build a local restaurant research list

1. Choose `targetType: "search"` and put each complete city name in `cities`. Add a state or region where needed. For example:

   ```json
   {
     "targetType": "search",
     "cities": ["Grand Rapids, MI"],
     "platform": "opentable",
     "cuisine": "Italian",
     "maxItems": 10
   }
   ```

2. Select `platform: "both"` when both sources are useful. Resy city search requires an exact Resy catalog city name; an unmatched city produces a warning and no Resy rows for that item. For a Resy city page, an area, an address, coordinates, or a name with city, read [location methods](references/location-methods.md) before constructing the input.
3. Run and retrieve results. Review `address`, `coordinates`, `neighborhood`, and `sourceUrl` to establish venue location; `inputItem` records the submitted search context. Keep unmatched or missing geography explicit in the report.
4. Return a table of restaurant name, platform, cuisine, price, rating, location, and profile link, with contact details where present.

## 2. Refresh known restaurant profiles

1. Choose `targetType: "direct"` and place known venue references in `restaurantTargets`. Complete URLs carry platform and city context:

   ```json
   {
     "targetType": "direct",
     "platform": "both",
     "restaurantTargets": [
       "https://www.opentable.com/r/le-b-new-york",
       "https://resy.com/cities/ny/venues/le-gratin"
     ],
     "maxItems": 2
   }
   ```

2. Use OpenTable slugs or numeric IDs written as strings when full URLs are unavailable. A Resy bare slug requires exactly one city in `cities`; prefer its complete venue URL to avoid ambiguous city context.
3. If the task needs OpenTable reviews or photo URLs, read [profile enrichment](references/profile-enrichment.md) before adding those options.
4. Run and retrieve results. Join profiles to existing records using the profile identity defined in the shared run protocol, retaining `sourceUrl` and `inputItem` for provenance. Return names, addresses, contact details, ratings, and menus where present.

## 3. Check reservation availability for a dining shortlist

1. Read [availability checks](references/availability.md) for platform differences and interpreting empty versus missing results.
2. Choose known venues or a location method, set the requested date and party size, and use this example as the input shape. Replace the calendar dates with the requested date:

   ```json
   {
     "targetType": "direct",
     "platform": "both",
     "restaurantTargets": [
       "https://www.opentable.com/r/le-b-new-york",
       "https://resy.com/cities/ny/venues/le-gratin"
     ],
     "reservationDate": "2030-06-15",
     "reservationTime": "19:00",
     "availabilityDate": "2030-06-15",
     "partySize": 2,
     "includeAvailability": true,
     "maxAvailabilitySlots": 5,
     "maxItems": 2
   }
   ```

3. Run and retrieve results, then interpret and report them as directed in the availability reference.

## Run and retrieve results

Use a shell with `curl`, `jq`, and `APIFY_TOKEN` already supplied through the environment. Keep the token out of saved files and shell tracing. The following commands start an asynchronous run and poll without a client-side run deadline. See the [API tab](https://apify.com/maximedupre/opentable-resy-scraper/api?fpr=qn4m5w) for API usage.

1. Save one workflow's input to `input.json` in a working directory, then start the run:

   ```sh
   set -eu
   : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
   curl --fail-with-body --silent --show-error \
     --request POST \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     --header 'Content-Type: application/json' \
     --data-binary @input.json \
     'https://api.apify.com/v2/acts/maximedupre~opentable-resy-scraper/runs' \
     > run.json
   run_id=$(jq -er '.data.id' run.json)
   ```

2. In the same shell, poll until a terminal status:

   ```sh
   while :; do
     curl --fail-with-body --silent --show-error \
       --header "Authorization: Bearer $APIFY_TOKEN" \
       "https://api.apify.com/v2/actor-runs/$run_id" > status.json
     status=$(jq -er '.data.status' status.json)
     case "$status" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 5
   done
   printf 'Run %s: %s\n' "$run_id" "$status"
   ```

3. Fetch the dataset even after a failed run to inspect any saved partial results:

   ```sh
   dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
   curl --fail-with-body --silent --show-error \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     > results.json
   jq 'length' results.json
   ```

4. Check terminal status, dataset contents, and run warnings before reporting completion. Use `(platform, sourceId)` as the profile identity: the same restaurant can appear separately on both platforms. For `FAILED`, `ABORTED`, or `TIMED-OUT`, label the saved rows as partial. On an HTTP error, inspect the response and retain the known run ID before deciding whether to retry; starting another run can incur another charge.

## Gotchas

- The legacy singular `city` field is absent from the current input schema and does not select the search city.
- Country is a profile filter, not a city selector. It excludes rows without a matching reported country. Price signs are platform bands, not dollar amounts; OpenTable supports `$$` through `$$$$`, while Resy also supports `$`.
- Input fields for inactive `targetType` methods are ignored.
- A successful run can contain warnings or fewer rows than `maxItems`. Check saved venue geography and coverage before treating a list as complete. Missing optional fields mean unknown source data, not a negative fact.
