---
name: product-hunt-scraper
description: "Collect Product Hunt launches and products with the Apify Product Hunt Scraper. Use when tracking leaderboard launches, finding products by category, topic, or keyword, or researching specific Product Hunt products and launches."
---

# Product Hunt Scraper

Choose a workflow below and save its JSON input as `input.json`. Set a positive `maxNbItemsToScrape` for a bounded run. Check the [input schema](https://apify.com/maximedupre/product-hunt-scraper/input-schema?fpr=qn4m5w) for all fields and the [pricing tab](https://apify.com/maximedupre/product-hunt-scraper/pricing?fpr=qn4m5w) before estimating costs. Optional data can add charges per saved row.

## Run the Actor

Run this in Bash with curl, jq, and `APIFY_TOKEN` set in the environment. It writes the default dataset to `results.json` after the run succeeds.

```bash
(
  set -euo pipefail
  : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
  api=https://api.apify.com/v2
  apify() {
    curl --silent --show-error --fail \
      --header "Authorization: Bearer $APIFY_TOKEN" "$@"
  }

  run_id=${APIFY_RUN_ID:-}
  if [[ -z "$run_id" ]]; then
    run=$(apify --request POST --header 'Content-Type: application/json' \
      --data-binary @input.json "$api/acts/maximedupre~product-hunt-scraper/runs")
    run_id=$(jq -er '.data.id' <<< "$run")
  fi
  printf 'Apify run ID: %s\n' "$run_id" >&2

  while true; do
    run=$(apify "$api/actor-runs/$run_id")
    status=$(jq -er '.data.status' <<< "$run")
    case "$status" in
      SUCCEEDED) break ;;
      FAILED|ABORTED|TIMED-OUT)
        printf 'Run %s ended with status %s\n' "$run_id" "$status" >&2
        exit 1
        ;;
    esac
    sleep 5
  done

  dataset_id=$(jq -er '.data.defaultDatasetId' <<< "$run")
  apify "$api/datasets/$dataset_id/items?format=json" --output results.json
)
```

For a new run, leave `APIFY_RUN_ID` unset. If polling stops, set it to the printed ID (for example, `export APIFY_RUN_ID='your-run-id'`) and rerun the Bash block. It will poll that run and download its dataset after success. Clear the variable with `unset APIFY_RUN_ID` before starting a new run. See the [API tab](https://apify.com/maximedupre/product-hunt-scraper/api?fpr=qn4m5w) for API details.

## Track top launches from a leaderboard

1. Choose the leaderboard period. For yesterday's top 20, use this input:

   ```json
   {"target":"daily","startDate":"1","sortBy":"ranking","maxNbItemsToScrape":20}
   ```

2. Read [leaderboard input](references/leaderboard-input.md) for a fixed date or a weekly, monthly, or yearly leaderboard. Then run the Actor.
3. Report `name`, `url`, `launchDate`, the rank for the selected period (`dayRank`, `weekRank`, `monthRank`, or `yearRank`), and `upvotesCount`. Read [launch text and dates](references/launch-fields.md) when quoting descriptions or comparing launch dates with creation or update dates.

## Find products for a shortlist

1. Choose a Product Hunt keyword, such as:

   ```json
   {"target":"keyword","searchKeywords":["notion"],"maxNbItemsToScrape":15}
   ```

2. Read [shortlist input](references/shortlist-input.md) to use a category or topic instead of a keyword. Then run the Actor.
3. Review `name`, `tagline`, `description`, and `url` against the user's criteria. Keyword results return the latest public launch per matching product, in Product Hunt search order. Check `recordType` before using launch fields. Read [launch text and dates](references/launch-fields.md) when quoting a description or interpreting launch dates.

## Research a known product or launch

1. Use a product URL or slug for a product row, or a full launch URL for a specific launch row. This example looks up a launch and requests team data:

   ```json
   {"target":"pageUrls","productHuntPageUrls":[{"url":"https://www.producthunt.com/products/iconjar/launches/iconjar-3"}],"shouldIncludeTeam":true,"maxTeamMembersPerProduct":5,"maxNbItemsToScrape":1}
   ```

2. Read [lookup input](references/lookup-input.md) when the report needs launch history or reviews. Then run the Actor.
3. Confirm the returned `url` and `recordType`. Cite the row URL for launch or product claims and use `team` for the public launch team when present. Read [launch text and dates](references/launch-fields.md) when quoting a description or interpreting launch dates. If the dataset is empty, report that the lookup returned no rows.

## Gotchas

- Leave `sortBy` unset for category, topic, keyword, and direct product or launch lookups. Sorting is for leaderboards and is incompatible with including promoted listings. When sorting a URL list, the Actor skips product and launch entries in that list.
- Rank data for a period that has not ended is provisional. Product Hunt hides `dayRank` and vote counts from 00:00 to 04:00 Pacific time, so the Actor leaves those fields out then. An `awards` badge can appear before its day, week, month, or year ends, and its rank can still change. Run after the period ends when the user needs final ranks.
- `launchesCount` is Product Hunt's own count and can be `0` or lower than `launchNumber`. Use `launchNumber` for a launch's place in the product history, and set `shouldIncludeLaunches` to `true` when the user needs the actual launch list.
- Treat empty fields as unavailable. When joining runs, use `url` to identify a launch because several launches can share a `productId`.

[Actor Store page](https://apify.com/maximedupre/product-hunt-scraper?fpr=qn4m5w)
