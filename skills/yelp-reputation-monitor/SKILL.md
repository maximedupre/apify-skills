---
name: yelp-reputation-monitor
description: "Tracks Yelp ratings and review counts across runs with Apify. Use when an agent needs to flag rating changes on a watchlist, compare competitors, find businesses by category and location, or investigate low-star review topics."
---

# Yelp Reputation Monitor

Choose a workflow and save its adapted JSON as `input.json`. Check [pricing](https://apify.com/maximedupre/yelp-reputation-monitor/pricing?fpr=qn4m5w) for run start, saved location and returned review charges. See the [Store listing](https://apify.com/maximedupre/yelp-reputation-monitor?fpr=qn4m5w) for scope and the [input schema](https://apify.com/maximedupre/yelp-reputation-monitor/input-schema?fpr=qn4m5w) for all fields.

## Track a watchlist and compare competitors

1. Put the anchor first in `businessUrls`. Add other managed locations there and optional rivals in `competitorUrls`. Allow room for both lists in the limit.

   ```json
   {
     "findBusinessesBy": "businessUrls",
     "businessUrls": [{"url":"https://www.yelp.com/biz/loro-austin"}],
     "competitorUrls": [{"url":"https://www.yelp.com/biz/hestia-austin"}],
     "maxLocations": 2
   }
   ```

2. Run the Actor below. Repeat with the same Apify account on later checks so the Actor can use its saved history.
3. Match rows by `yelpBusinessId`. Report dated rating movements from `monitoring.changes` and flag `attention.reasons` when present. Treat locations without earlier observations as baselines.
4. For rivals, verify `competitorComparison.role` and report each rating gap against the anchor alongside both review counts. Identify missing locations before drawing conclusions.

## Find local businesses for a watchlist

1. Send one category and one area per run. This example reproduces the Store form selection.

   ```json
   {"findBusinessesBy":"categoryLocation","category":"restaurants","location":"Austin, TX","includeReviewEvidence":false,"maxReviewsPerBusiness":10,"maxLocations":1}
   ```

2. Run the Actor below. Check each `location.displayAddress` against the requested area.
3. Return a shortlist with `businessName`, `rating`, `reviewCount` and `businessUrl`. Keep the URLs for repeat checks because discovery results can change.

## Investigate low-star review topics

1. Enable review evidence and set a per-business sample size.

   ```json
   {"findBusinessesBy":"businessUrls","businessUrls":[{"url":"https://www.yelp.com/biz/loro-austin"}],"maxLocations":1,"includeReviewEvidence":true,"maxReviewsPerBusiness":20}
   ```

2. Run the Actor below. For rows with review evidence, read [topic interpretation](references/topics.md) before ranking complaints.
3. Report the leading low-star topics per location with supporting review links and sample limitations. Flag any location without usable evidence.

## Run the Actor

Use Bash with curl, jq and an exported `APIFY_TOKEN` in a fresh working directory. Keep tracing off. The header goes through stdin to keep the token out of command arguments.

```bash
set -euo pipefail
: "${APIFY_TOKEN:?Set APIFY_TOKEN}"
api=https://api.apify.com/v2
apify_request() {
  printf 'Authorization: Bearer %s\n' "$APIFY_TOKEN" | curl -fsS -H @- "$@"
}
run_id=$(apify_request -X POST -H 'Content-Type: application/json' \
  --data-binary @input.json "$api/acts/maximedupre~yelp-reputation-monitor/runs" |
  jq -er '.data.id')
printf 'Run %s\n' "$run_id" >&2
while true; do
  run=$(apify_request "$api/actor-runs/$run_id")
  status=$(jq -er '.data.status' <<<"$run")
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 5 ;;
  esac
done
printf 'Status %s\n' "$status" >&2
dataset=$(jq -er '.data.defaultDatasetId' <<<"$run")
apify_request "$api/datasets/$dataset/items?format=json" > items.json
jq 'length' items.json
[[ "$status" == SUCCEEDED ]]
```

Read `items.json` as one row per distinct business. For any other terminal status report the run ID and status and label any rows partial. If polling fails, resume with the recorded ID to avoid a second paid run. Consult the [API tab](https://apify.com/maximedupre/yelp-reputation-monitor/api?fpr=qn4m5w) for request details.

## Gotchas

- The Actor ignores fields from the other search mode. For URL inputs use public Yelp links with a `/biz/` slug starting with an ASCII letter or digit and containing only ASCII letters, digits and hyphens.
- Form prefills only apply when sent. Omitting `maxLocations` removes the cap. Zero requests all available locations or reviews for the corresponding limit.
- An empty dataset means no locations were saved. It gives no evidence about rating stability.
