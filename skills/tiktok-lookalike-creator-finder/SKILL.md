---
name: tiktok-lookalike-creator-finder
description: "Finds similar TikTok creators from public profiles and shows why they match. Use when building a creator shortlist by topic and reach, comparing TikTok Shop affiliates, or finding public emails for similar creators."
---

# TikTok Lookalike Finder

Choose a workflow and save its adapted JSON as `input.json`. Set `seeds` to 1–50 public usernames, @handles or TikTok profile URLs. Set a positive `maxItems` to cap distinct creators across the run. Zero or omission removes that cap.

Check the [Actor overview](https://apify.com/maximedupre/tiktok-lookalike-creator-finder?fpr=qn4m5w) for coverage, the [input schema](https://apify.com/maximedupre/tiktok-lookalike-creator-finder/input-schema?fpr=qn4m5w) for filters and [pricing](https://apify.com/maximedupre/tiktok-lookalike-creator-finder/pricing?fpr=qn4m5w) for charges per match and paid extras.

## Shortlist creators by topic and reach

1. Set the sample size needed to compare typical reach. Add known partners to `excludeCreators` if the list should contain only new prospects.

   ```json
   {"seeds":["@nba","@wnba"],"maxItems":10,"maxPerSeed":5,"minSamplePosts":3}
   ```

2. Run the Actor below. For each match, cite available evidence from `sharedHashtags`, `sharedCaptionTerms`, `matchingTopics`, `seedTagCount` or `seedRepostCount`.
3. List each creator with the evidence and `seedUsername`. Compare `medianViews` alongside `sampleSize` so a small sample is visible.

## Compare TikTok Shop affiliates

1. Set the minimum seven-day video sales in USD.

   ```json
   {"seeds":["@sephora"],"minShopSalesUsd":1,"maxItems":10}
   ```

2. Run the Actor below. For affiliate comparisons, read [Shop metrics](references/shop.md) to identify affiliates and comparable sales periods.
3. Rank comparable affiliates by `salesPerThousandUsd` descending and include `shopSalesUsd` and `salesThrough` beside each rate.

## Build a public email list

1. When paid email collection is requested, set a limit per creator. Each returned address costs extra.

   ```json
   {"seeds":["@nba"],"includeEmails":true,"emailFilter":"public","maxEmailsPerCreator":1,"maxItems":5}
   ```

2. Run the Actor below. Read [email checks](references/email.md) when selecting addresses or interpreting their checks.
3. Pair each creator with each returned `emails[].address` and its `locations`. Flag any failed checks.

## Run the Actor

Use Bash with curl, jq and an exported `APIFY_TOKEN`. Run this block once per input in a fresh working directory. Keep the run ID so you can resume polling after an interruption. See the [API tab](https://apify.com/maximedupre/tiktok-lookalike-creator-finder/api?fpr=qn4m5w) for request details.

```bash
(
  set -euo pipefail
  : "${APIFY_TOKEN:?Set APIFY_TOKEN}"
  apify_request() {
    printf 'Authorization: Bearer %s\n' "$APIFY_TOKEN" | curl -fsS -H @- "$@"
  }
  run_id=$(apify_request -X POST -H 'Content-Type: application/json' --data-binary @input.json \
    https://api.apify.com/v2/acts/maximedupre~tiktok-lookalike-creator-finder/runs | jq -er '.data.id')
  echo "$run_id" >&2
  while true; do
    run=$(apify_request "https://api.apify.com/v2/actor-runs/$run_id")
    status=$(jq -er '.data.status' <<<"$run")
    case "$status" in
      SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
      *) sleep 5 ;;
    esac
  done
  echo "$status" >&2
  dataset_id=$(jq -er '.data.defaultDatasetId' <<<"$run")
  apify_request "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" > items.json
  jq 'length' items.json
  test "$status" = SUCCEEDED
)
```

Use `items.json` only after a successful download. Report the run ID and terminal status for unsuccessful runs and label any rows as partial. For each result, give `username` and, when available, `profileUrl`. Mark missing metrics as unknown.

## Gotchas

- Starting accounts are excluded. Each match counts once toward the first qualifying starting account’s `maxPerSeed`. A row cannot establish that only one starting account matched.
- Similarity describes content or creator connections. It does not measure audience overlap or facial resemblance.
- If a successful run returns no rows, report that no matches were returned under the selected filters. Check whether the starting accounts have recurring hashtags or, for posts without hashtags, repeated caption words before widening the search.
