---
name: whop-scraper
description: "Searches public Whop marketplace products and collects written reviews and Content Rewards campaigns. Use when a user wants to compare Whop listings by rating, identify recurring customer feedback, or shortlist campaigns by remaining budget."
---

# Whop Scraper

Choose one workflow per run of [Whop Scraper](https://apify.com/maximedupre/whop-scraper?fpr=qn4m5w). Save its JSON input as `input.json` in a fresh working directory. Check the [input schema](https://apify.com/maximedupre/whop-scraper/input-schema?fpr=qn4m5w) for additional filters and [pricing](https://apify.com/maximedupre/whop-scraper/pricing?fpr=qn4m5w) before enabling paid extras.

## Compare products in a niche

1. Set `keywords` to the requested niche. The API skips Store form prefills, so this example supplies them explicitly.

   ```json
   {"resultType":"products","productDiscoveryMethod":"search","keywords":["trading"],"maxItems":4}
   ```

2. Follow **Run and fetch**.
3. If the run succeeds and returns rows, read [Products reporting](references/products.md) to compare ratings across the returned listings.

## Identify recurring customer feedback

1. Substitute a public product URL for feedback about one listing or a store URL for seller feedback.

   ```json
   {"resultType":"reviews","urls":[{"url":"https://whop.com/wealthgroup/wealthgroup/"}],"maxItems":30}
   ```

2. Follow **Run and fetch**.
3. If the run succeeds and returns rows, read [Reviews reporting](references/reviews.md) to summarize recurring themes with supporting citations.

## Shortlist Content Rewards campaigns

1. Set the target platform and minimum remaining budget in USD.

   ```json
   {"resultType":"contentRewards","campaignSocialPlatforms":["tiktok"],"campaignMinRemainingBudget":100,"campaignSortBy":"remainingBudget","maxItems":10}
   ```

2. Follow **Run and fetch**.
3. If the run succeeds and returns rows, read [Campaigns reporting](references/campaigns.md) to prepare a shortlist by remaining budget.

## Run and fetch

Use Bash with curl, jq, and an exported `APIFY_TOKEN`. Keep the run ID for [API troubleshooting](https://apify.com/maximedupre/whop-scraper/api?fpr=qn4m5w) so an interrupted poll can resume without starting another paid run.

```bash
(
  set -euo pipefail
  : "${APIFY_TOKEN:?Set APIFY_TOKEN}"
  api=https://api.apify.com/v2
  auth="Authorization: Bearer $APIFY_TOKEN"
  runId=$(curl -fsS -H "$auth" -H 'Content-Type: application/json' \
    -X POST --data-binary @input.json "$api/acts/maximedupre~whop-scraper/runs" |
    jq -er '.data.id')
  echo "Run $runId" >&2
  while true; do
    run=$(curl -fsS -H "$auth" "$api/actor-runs/$runId")
    status=$(jq -er '.data.status' <<<"$run")
    case "$status" in
      SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
      *) sleep 5 ;;
    esac
  done
  echo "$status" >&2
  dataset=$(jq -er '.data.defaultDatasetId' <<<"$run")
  curl -fsS -H "$auth" "$api/datasets/$dataset/items?format=json" -o items.json
  jq -e 'if type == "array" then length else error("Expected dataset array") end' items.json
  [[ "$status" == SUCCEEDED ]]
)
```

Read `items.json` after a successful run. For any other terminal status, report the status and run ID and label any saved rows as partial.

## Gotchas

- A missing or zero `maxItems` requests all available rows, so use a positive cap for samples.
- Only fields for the selected `resultType` apply. If the dataset is empty, check the search inputs and filters before concluding there are no matches.
- Whop may omit public values. Mark missing values as unavailable so they do not count as zeros in comparisons.
