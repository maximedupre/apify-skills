---
name: pinterest-video-downloader
description: "Find Pinterest videos by keyword and get direct MP4 or image links from public Pinterest pins. Use when an agent needs to download media from a Pinterest pin URL, pin.it link, or numeric pin ID, or shortlist Pinterest videos by topic, country, or length."
---

# Pinterest Downloader

Choose a workflow and save its JSON input as `input.json`. Set `APIFY_TOKEN` in the environment.

## Run the Actor

Run this block in Bash with curl and jq. For a new run, leave `APIFY_RUN_ID` unset. If polling or result retrieval is interrupted, run the same block after setting `export APIFY_RUN_ID=your-saved-run-id` with the printed ID. This resumes polling and retrieves the dataset without starting a duplicate run.

```bash
(
  set +x
  set -euo pipefail
  : "${APIFY_TOKEN:?Set APIFY_TOKEN before running}"
  api=https://api.apify.com/v2

  apify() {
    printf 'Authorization: Bearer %s\n' "$APIFY_TOKEN" |
      curl --silent --show-error --fail --header @- "$@"
  }

  run_id=${APIFY_RUN_ID:-}
  if [[ -z "$run_id" ]]; then
    run=$(apify --request POST --header 'Content-Type: application/json' \
      --data-binary @input.json \
      "$api/acts/maximedupre~pinterest-video-downloader/runs")
    run_id=$(jq -er '.data.id' <<<"$run")
  fi
  printf 'Run ID: %s\n' "$run_id" >&2

  while true; do
    run=$(apify "$api/actor-runs/$run_id")
    status=$(jq -er '.data.status' <<<"$run")
    case "$status" in
      SUCCEEDED) break ;;
      FAILED|ABORTED|TIMED-OUT)
        printf 'Run %s ended with status %s\n' "$run_id" "$status" >&2
        exit 1
        ;;
    esac
    sleep 5
  done

  dataset_id=$(jq -er '.data.defaultDatasetId' <<<"$run")
  apify "$api/datasets/$dataset_id/items?format=json" > results.json
)
```

[Actor Store page](https://apify.com/maximedupre/pinterest-video-downloader?fpr=qn4m5w) · [Input schema](https://apify.com/maximedupre/pinterest-video-downloader/input-schema?fpr=qn4m5w) · [Pricing](https://apify.com/maximedupre/pinterest-video-downloader/pricing?fpr=qn4m5w) · [API](https://apify.com/maximedupre/pinterest-video-downloader/api?fpr=qn4m5w)

## Get files for known pins

1. Replace the targets with public pin URLs, `pin.it` links, or numeric pin IDs as strings. Pick `video` for MP4 files, `image` for images, or `both` for either kind.

   ```json
   {"findBy":"pins","pinterestTargets":["https://www.pinterest.com/pin/905364331356325440/"],"mediaType":"video","maxItems":1}
   ```

2. Follow [Run the Actor](#run-the-actor). Match rows to targets using `inputIndex`, which starts at 1. For a missing target, check the run log for skipped targets and check your filters and pin limit.
3. Read [File selection](references/file-selection.md) before choosing links if using `both`, choosing another image size, or looking up captions or Idea Pin videos. Otherwise, use `downloadUrl`.
4. Return `normalizedPinUrl` and any selected file links for each match. To save the file locally, fetch the selected link from Pinterest without the Apify authorization header.

## Shortlist videos by keyword

1. Set one search phrase per `keywords` entry. Use a two-letter uppercase `searchCountry` to choose a country and set `excludePromoted` to skip promoted pins. Add duration bounds in seconds when length matters.

   ```json
   {"findBy":"keywords","keywords":["beginner pottery wheel"],"searchCountry":"US","excludePromoted":true,"maxDurationSeconds":60,"maxItems":10}
   ```

2. Follow [Run the Actor](#run-the-actor). Build the shortlist from `searchKeyword`, `pinId`, and the available title, thumbnail, and `video.durationSeconds`.
3. Use `downloadUrl` for the MP4 when present. If the result has only an M3U8 link in `bestMediaUrl`, label it as a streaming playlist. If the user needs an MP4, follow [Get files for known pins](#get-files-for-known-pins) with a public pin URL if available or with `pinId` if it contains only digits. If neither is available or the lookup yields no MP4, report that the keyword result offers only a playlist.

## Gotchas

- Save any needed files from the returned Pinterest links because the Actor no longer stores media files in Apify.
- Video-only pin lookup skips pins that offer only playlists. Submit individual public pins because board, profile, and search URLs do not resolve to individual pins.
- `maxItems` caps returned pins. Omit it or use `0` for all available matches. Duration filters require a known video length. Images can still be returned in pin lookups that allow images.
- Treat missing pinner names, board names, and engagement counts as unavailable. Keep IDs and links when present. Use `board.url` as a full Pinterest URL when supplied.
