---
name: vk-posts-scraper
description: "Collects public VK posts with text, authors, dates, and engagement counts through Apify. Use when tracking new posts from VK pages, comparing engagement or reading comments on known post links, or finding posts about a topic in public VK channels."
---

# VK Posts Scraper

Choose a workflow below and save its JSON input as `input.json`. Use the same run protocol for each workflow. See the [Store page](https://apify.com/maximedupre/vk-posts-scraper?fpr=qn4m5w), the [input schema](https://apify.com/maximedupre/vk-posts-scraper/input-schema?fpr=qn4m5w) for all fields, and the [API tab](https://apify.com/maximedupre/vk-posts-scraper/api?fpr=qn4m5w) for the Actor API.

## Run the Actor

Use Bash with `curl`, `jq`, and `APIFY_TOKEN` set in the environment. Keep the token out of files and command traces.

```bash
(
  set +x
  set -euo pipefail
  : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
  api=https://api.apify.com/v2
  apify() {
    printf 'header = "Authorization: Bearer %s"\n' "$APIFY_TOKEN" |
      curl --config - --fail-with-body --silent --show-error "$@"
  }
  run_id=""
  if [[ -z "$run_id" ]]; then
    run=$(apify -X POST "$api/acts/maximedupre~vk-posts-scraper/runs" \
      -H 'Content-Type: application/json' --data-binary @input.json)
    run_id=$(jq -er '.data.id' <<<"$run")
  fi
  printf 'Run ID %s\n' "$run_id" >&2

  while true; do
    run=$(apify "$api/actor-runs/$run_id")
    status=$(jq -er '.data.status' <<<"$run")
    case "$status" in
      SUCCEEDED) break ;;
      FAILED|ABORTED|TIMED-OUT)
        printf 'Run %s ended with status %s\n' "$run_id" "$status" >&2
        exit 1 ;;
    esac
    sleep 5
  done

  dataset_id=$(jq -er '.data.defaultDatasetId' <<<"$run")
  apify "$api/datasets/$dataset_id/items?format=json" > posts.json
)
```

If polling or the dataset download stops on an HTTP error, replace `run_id=""` in the block with `run_id="YOUR_RUN_ID"`, using the printed ID, and run the block again. This skips the POST. Starting another run can incur another charge. A successful run can return an empty array when targets are private, hidden, or have no matching posts.

## Track new posts from public VK pages

1. Replace the sample page with the pages to track. Choose a stable `monitoringName` for this feed. Set `recentDays` to cover the time between runs, including expected delays.
   ```json
   {"targets":["https://vk.com/durov"],"monitoringName":"vk-page-watch","recentDays":7,"maxItems":50,"includePinnedPosts":false}
   ```
2. Run the Actor. Reuse the same `monitoringName` on later runs so it skips posts already saved to this feed. Use a fresh name for an independent feed or backfill. Runs without a name share the default history.
3. Report each new post with `postedAt`, `text`, and `sourceUrl`. Use `postId` to match rows in an existing archive. If a batch reaches `maxItems`, report that the cap was reached.

## Compare engagement or read comments on known posts

1. Replace the sample with the public post links to compare. For a fresh snapshot, set `monitoringName` to a name unused by prior runs. Set `includeComments` to `true` only if the task needs the discussion text.
   ```json
   {"targets":["https://vk.com/wall-727032_380853"],"monitoringName":"vk-engagement-snapshot-001","maxItemsPerTarget":1,"includeComments":true,"commentsPerPost":5}
   ```
2. Run the Actor. For each requested link, compare its wall ID (such as `-727032_380853`) with both `postId` and `wallCopyId`. A joint post can have the requested ID in `wallCopyId` and the original ID in `postId`. Flag the link as missing only when neither field matches any row.
3. Report each post's `sourceUrl` and available `engagement` counts. Read [Engagement and comments](references/engagement.md) when comparing reaction breakdowns or using saved comments and replies.

## Find posts about a topic

1. Put each search phrase in a separate `keywords` entry. Choose a date window and a run cap. Use a fresh `monitoringName` for each independent search so earlier runs do not suppress matching posts.
   ```json
   {"discoveryMethod":"keywords","keywords":["музыка"],"monitoringName":"vk-music-search-001","recentDays":30,"maxItems":20}
   ```
2. Run the Actor. Review the returned `text` for relevance because keyword search can return related posts without the exact phrase.
3. Report relevant posts with their `sourceUrl` and `postedAt`. Describe the results as a sample from some public VK channels.

## Gotchas

- For a case-insensitive phrase match within specific VK pages or posts, use `targets` and `containsText`. The match checks each post's own text, so text inside an embedded original does not count.
- Set a positive `maxItems` to bound the number of saved posts. Omitting it or setting it to zero leaves the run uncapped. Check the [pricing tab](https://apify.com/maximedupre/vk-posts-scraper/pricing?fpr=qn4m5w) for start, post, and comment charges.
- A `media` item's `title` is the label as VK shows it, so a button title such as `Message community` can be in a different language from the post. Report it as given; do not treat it as post text or as a sign of the post's language.
