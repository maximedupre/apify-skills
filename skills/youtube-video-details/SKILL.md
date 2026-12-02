---
name: youtube-video-details
description: "Gets YouTube video stats and channel details from video links or IDs. Use when comparing views, likes, or comment counts over time, checking a batch of videos or Shorts, finding timestamps in captions, or reviewing public comments and replies."
---

# YouTube Video Details Scraper

Use the video links or IDs supplied for the task. The Actor returns one dataset row per saved video. See the [Actor Store page](https://apify.com/maximedupre/youtube-video-details?fpr=qn4m5w), [input schema](https://apify.com/maximedupre/youtube-video-details/input-schema?fpr=qn4m5w) for all fields and accepted values, and [pricing](https://apify.com/maximedupre/youtube-video-details/pricing?fpr=qn4m5w) for current charges.

## Run the Actor

Save the selected workflow's JSON input as `input.json`. Run the following in Bash with `APIFY_TOKEN` set and `jq` available. Keep shell tracing off to protect the token. For a new run, leave `APIFY_RUN_ID` unset. To resume polling or retry dataset retrieval, set `export APIFY_RUN_ID="the-printed-run-id"` and run the same block. It uses that ID and skips the POST.

```bash
(
  set -eu
  set +x
  : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
  api=https://api.apify.com/v2
  auth="Authorization: Bearer $APIFY_TOKEN"

  run_id=${APIFY_RUN_ID:-}
  if [[ -z "$run_id" ]]; then
    run=$(curl -fsS -X POST "$api/acts/maximedupre~youtube-video-details/runs" \
      -H @- -H 'Content-Type: application/json' --data-binary @input.json <<<"$auth")
    run_id=$(jq -er '.data.id' <<<"$run")
  fi
  printf 'Run ID: %s\n' "$run_id" >&2

  while true; do
    run=$(curl -fsS --retry 3 "$api/actor-runs/$run_id" -H @- <<<"$auth")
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
  curl -fsS --retry 3 "$api/datasets/$dataset_id/items?format=json" \
    -H @- -D dataset-headers.txt -o results.json <<<"$auth"
)
```

Use `results.json` only after the commands exit successfully. For large datasets, check the pagination response headers in `dataset-headers.txt` and retrieve remaining pages with `offset` and `limit` as needed. See the [Actor API tab](https://apify.com/maximedupre/youtube-video-details/api?fpr=qn4m5w) for endpoint details.

Match dataset rows to the requested videos by `videoId` because row order can differ from input order.

## Build a video performance report

1. Put the video links or IDs in `videos`. For a Shorts-only report use `"videoType":"shortsOnly"`. For a report excluding Shorts use `"videoType":"excludeShorts"`. Either filter skips videos with unknown Shorts status.
   ```json
   {"videos":["https://www.youtube.com/watch?v=jNQXAC9IVRw","dQw4w9WgXcQ"]}
   ```
2. Run the Actor.
3. Return a table with title, channel, views, likes, and publish date from `title`, `channel.name`, `viewCount`, `likeCount`, and `publishedAt`. List requested IDs with no row separately.

## Compare counts over time

1. Identify the requested baseline and endpoint and the time precision the user requested. Reuse a successful run under the same Apify account if it ran at the requested baseline and saved every video being compared. If the baseline is still upcoming, start the initial run at that time. If the baseline has passed without a matching run, report that the requested comparison is unavailable.
   ```json
   {"videos":["jNQXAC9IVRw"]}
   ```
2. Wait for the initial run to succeed and verify that its dataset contains every requested video. The Actor writes count history after saving the video row, so an overlapping run can miss the earlier counts. At the requested comparison time, start the later run with the same video IDs under the same Apify account.
3. Read [count comparisons](references/count-comparisons.md) when calculating changes from the later run. Report each metric’s change for the requested interval or explain why that comparison is unavailable.

## Find timestamps in captions

1. Submit the video links or IDs for the review.
   ```json
   {"videos":["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]}
   ```
2. Run the Actor and read [caption tracks](references/caption-tracks.md) when selecting a track and locating the requested passages.
3. Return each matching passage with its video ID, start time, and track language. Report unavailable captions for videos where the dataset supplies no usable segments.

## Review public comments and replies

1. Read [comment sampling](references/comment-sampling.md) when choosing the sample size and deciding whether to include replies. This example collects up to 20 comments and two direct replies per collected comment.
   ```json
   {"videos":["jNQXAC9IVRw"],"includeComments":true,"maxCommentsPerVideo":20,"includeReplies":true,"maxRepliesPerComment":2}
   ```
2. Run the Actor and read the comments and replies in each video row.
3. Summarize the themes by video and report the number of comments and replies you inspected so the reader knows the size of the sample.

## Gotchas

- The Actor looks up each distinct video ID once per run, even if several input links refer to it.
- Treat omitted counts as unavailable. If expected rows are missing, check the run's `data.statusMessage` and log for skipped videos, input problems, or a charge limit before starting another run.
- For a regional or display-language request, use the input schema codes for viewing `country` and the `language` of display labels. If the selected country is temporarily unavailable, the run can save no videos. Keep the requested country in the report so the result is interpreted in the right context.
