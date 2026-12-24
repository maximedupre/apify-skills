---
name: cian-real-estate
description: "Finds and compares Cian (ЦИАН) real estate offers for sale, monthly rent, or daily rent and exports details from Cian links. Use when building a property shortlist by place, price, or area, or collecting photos and available contact numbers from saved Cian offers."
---

# Cian real estate

Choose a workflow below and save its adapted JSON as `input.json`. Set a positive `maxItems` for bounded requests because omission and zero allow all available offers. See the [Actor Store page](https://apify.com/maximedupre/cian-real-estate?fpr=qn4m5w), [input schema](https://apify.com/maximedupre/cian-real-estate/input-schema?fpr=qn4m5w) for all fields, and [pricing](https://apify.com/maximedupre/cian-real-estate/pricing?fpr=qn4m5w) for run start, saved offer, and building class charges.

## Run the Actor

1. Use Bash with `curl`, `jq`, and `APIFY_TOKEN` set in the environment. Run the block with `input.json` in the working directory. It starts the Actor once, prints the run ID to stderr, and polls until the run reaches a terminal status.
2. On success, read `offers.json`. On failure, report the status and run ID. If polling is interrupted, resume the status request using the printed run ID to avoid launching another paid run. See the [API tab](https://apify.com/maximedupre/cian-real-estate/api?fpr=qn4m5w) for troubleshooting.

```bash
(
  set +x
  set -euo pipefail
  : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
  api() {
    printf 'Authorization: Bearer %s\n' "$APIFY_TOKEN" |
      curl --silent --show-error --fail-with-body --header @- "$@"
  }

  run_id=$(api --request POST --header 'Content-Type: application/json' \
    --data-binary @input.json \
    'https://api.apify.com/v2/acts/maximedupre~cian-real-estate/runs' |
    jq -er '.data.id | strings | select(length > 0)')
  printf 'Run ID: %s\n' "$run_id" >&2

  while true; do
    run=$(api --retry 4 "https://api.apify.com/v2/actor-runs/$run_id")
    status=$(jq -er '.data.status | strings | select(length > 0)' <<< "$run")
    case "$status" in
      SUCCEEDED) break ;;
      FAILED|ABORTED|TIMED-OUT)
        printf 'Run %s ended with status %s\n' "$run_id" "$status" >&2
        exit 1
        ;;
      *) sleep 5 ;;
    esac
  done

  dataset_id=$(jq -er '.data.defaultDatasetId | strings | select(length > 0)' <<< "$run")
  api --retry 4 "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
    --output offers.json
)
```

## Compare offers against a housing brief

1. Set `findBy` to `search` and adapt the example to the housing brief. Use Cian’s Russian names for every city, region, district, metro station, and street, choosing names that resolve uniquely within the relevant search. The example collects two-room resale flats in Moscow under ₽20 million. Read [Housing comparisons](references/housing-comparisons.md) when setting price or area bounds, combining place filters, checking metro travel time or mode, or comparing rents or price per square meter.
2. Follow [Run the Actor](#run-the-actor) with the adapted input. Before interpreting an empty or partial dataset, check the Apify run log for place resolution warnings. A missing or ambiguous name skips the affected search. Identify skipped searches in the report and correct the names before rerunning them.
3. Verify combined place requirements and any metro travel time or mode requirements using the reference, then return a table with `url`, `address.full`, `price`, `currency`, and `totalArea` where present. Report the number of offers returned so the reader can interpret a capped sample.

```json
{
  "findBy": "search",
  "locations": ["Москва"],
  "dealType": "sale",
  "propertyType": "resaleFlat",
  "roomCounts": ["2"],
  "maxPrice": 20000000,
  "minArea": 40,
  "maxItems": 20
}
```

## Export details from saved Cian links

1. Set `findBy` to `links` and replace the example URL in `startUrls` with the supplied full HTTPS Cian links. For individual offer links, set `maxItems` to at least the number of distinct requested offer IDs. If a batch includes both individual offer links and search links, run the individual offer links separately so search matches cannot consume their budget. Set a separate cap for the search links, as in the example.
2. Read [Saved Cian links](references/saved-links.md) before running a search link or when checking coverage of individual offer links. Follow [Run the Actor](#run-the-actor) once per prepared input. Preserve each dataset separately if running both batches because the command writes to `offers.json`.
3. Export one row per `offerId` with the original offer `url` and requested details. Use `photos[].url` and `photos[].isLayout` for photo and floor plan references and `phoneNumbers` for available contacts. Leave unavailable details blank.

```json
{
  "findBy": "links",
  "startUrls": [
    {"url": "https://www.cian.ru/cat.php?deal_type=sale&offer_type=flat&region=1&room1=1"}
  ],
  "maxItems": 10
}
```

## Gotchas

- Use fields for the selected `findBy` mode because the Actor ignores fields from the other mode.
- `maxItemsPerSearch` counts repeated matches, while the dataset saves each offer once per run. Overlapping searches can therefore return fewer rows than the sum of their limits.
- The Actor preserves Cian's order. Sort by the actual dataset field when the brief calls for a numerical rank.
