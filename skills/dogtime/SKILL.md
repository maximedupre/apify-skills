---
name: dogtime
description: "Collects structured DogTime dog breed profiles via Apify. Use when comparing breeds by trait ratings, vital stats or care needs, or building a breed directory with source links."
---

# DogTime Dog Breed Profile Scraper

Choose a workflow and save its adapted JSON as `input.json`. Check [pricing](https://apify.com/maximedupre/dogtime/pricing?fpr=qn4m5w) for run start and saved profile charges. The [Store form](https://apify.com/maximedupre/dogtime?fpr=qn4m5w) prefills `maxProfiles` with 10. In API input, zero or omission requests all available matches.

## Compare selected breeds

1. Supply at least one breed name, slug or DogTime profile URL in `profiles`. Set the limit high enough to cover the list.

   ```json
   {"target":"specificProfiles","profiles":["Golden Retriever","https://dogtime.com/dog-breeds/beagle"],"maxProfiles":2}
   ```

2. Follow **Run and retrieve profiles** below. Match rows to requests by `name`, `slug` or `sourceUrl` and flag any missing breeds.
3. Build a table with one row per breed and cite each `sourceUrl`. Preserve units in fields such as `weight` and `lifeSpan`. For grooming needs, summarize `narrative.coatAndGrooming` when available. For numeric trait comparisons, read [ratings](references/ratings.md) before choosing columns.

## Build a breed directory

1. Choose a batch size. To begin after a known directory entry, add `startAfter` with its slug or profile URL.

   ```json
   {"target":"directory","maxProfiles":10}
   ```

2. Follow **Run and retrieve profiles** below for each batch. Use the progress marker under **Gotchas** to continue until the requested coverage is reached or the directory ends.
3. Merge rows by `slug`, order by `directoryPosition` when available and retain `name` and `sourceUrl`. Report the unique count and flag any gaps or early stop.

## Run and retrieve profiles

Use Bash with curl, jq and `APIFY_TOKEN` set in the environment. Run in a fresh directory for each batch to preserve earlier results. See the [input schema](https://apify.com/maximedupre/dogtime/input-schema?fpr=qn4m5w) for field options and the [API tab](https://apify.com/maximedupre/dogtime/api?fpr=qn4m5w) for endpoint details.

```bash
(
  set -eu
  : "${APIFY_TOKEN:?Set APIFY_TOKEN}"
  auth="Authorization: Bearer $APIFY_TOKEN"
  run=$(curl -fsS -X POST -H "$auth" -H 'Content-Type: application/json' \
    --data-binary @input.json https://api.apify.com/v2/acts/maximedupre~dogtime/runs)
  id=$(jq -er '.data.id' <<<"$run")
  echo "Run $id" >&2
  while true; do
    run=$(curl -fsS -H "$auth" "https://api.apify.com/v2/actor-runs/$id")
    status=$(jq -er '.data.status' <<<"$run")
    case "$status" in
      SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    esac
    sleep 5
  done
  echo "Run $id ended with $status" >&2
  dataset=$(jq -er '.data.defaultDatasetId' <<<"$run")
  curl -fsS -H "$auth" "https://api.apify.com/v2/datasets/$dataset/items?format=json" -o profiles.json
  jq 'length' profiles.json
  [ "$status" = SUCCEEDED ]
)
```

Inspect `profiles.json` for successfully retrieved profiles. Treat rows from a non-successful run as partial and report the run ID and status. If the array is empty, check the run log before drawing conclusions.

## Gotchas

- For a limited or interrupted run, copy the latest marker from the run log after `Saved directory progress at` or `Resume from`. Preserve the entire marker including any suffix, excluding sentence punctuation. Set `resumeFrom` on the same search, keep any profile list in order and remove `startAfter` because the directory rejects both together.
