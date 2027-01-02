---
name: yespornplease-downloader
description: "Extract direct source-hosted MP4 links, quality variants, and video metadata from public YesPornPlease scene URLs using the YesPornPlease Downloader Apify Actor. Use when downloading YesPornPlease videos, resolving direct MP4 URLs, batch-extracting scene metadata and tags, or refreshing expired YesPornPlease media links."
---

# YesPornPlease Downloader

Runs the public [YesPornPlease Downloader](https://apify.com/maximedupre/yespornplease-downloader?fpr=qn4m5w) Actor (`maximedupre~yespornplease-downloader`) on Apify to resolve direct source-hosted MP4 links and metadata from public `yespornplease.com` scene URLs.

- **Input schema**: [Input tab](https://apify.com/maximedupre/yespornplease-downloader/input-schema?fpr=qn4m5w) — requires `videoUrls` (1 to 100 public scene URLs).
- **Pricing**: [Pricing tab](https://apify.com/maximedupre/yespornplease-downloader/pricing?fpr=qn4m5w) — pay-per-event (one-time run start plus per resolved video; skipped URLs are not charged as resolved videos).
- **API reference**: [API tab](https://apify.com/maximedupre/yespornplease-downloader/api?fpr=qn4m5w).

## Prerequisites

- `APIFY_TOKEN` environment variable set to a valid Apify API token.
- `curl` and `jq` available in the shell.

## Shared Run Protocol

Every use case runs the Actor with plain `curl` so it works without MCP setup or request timeouts.

1. Start the run with a JSON input body:

```bash
RUN_ID=$(curl -sS --fail-with-body \
  -X POST "https://api.apify.com/v2/acts/maximedupre~yespornplease-downloader/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d "$INPUT_JSON" | jq -r '.data.id')
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  RUN_INFO=$(curl -sS --fail-with-body \
    "https://api.apify.com/v2/actor-runs/${RUN_ID}" \
    -H "Authorization: Bearer $APIFY_TOKEN")
  STATUS=$(printf '%s' "$RUN_INFO" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 3
done
```

3. Verify `STATUS` is `SUCCEEDED`, then fetch the dataset items:

```bash
DATASET_ID=$(printf '%s' "$RUN_INFO" | jq -r '.data.defaultDatasetId')
curl -sS --fail-with-body \
  "https://api.apify.com/v2/datasets/${DATASET_ID}/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" > items.json
```

## Use Case 1: Resolve Direct MP4 Links and Pick a Quality Variant

Use this when you have one or more public YesPornPlease scene URLs and need direct MP4 download URLs—either a specific quality (such as `720p`) or the highest available resolution.

1. Build `INPUT_JSON` with the target scene URLs:

```bash
INPUT_JSON='{
  "videoUrls": [
    {"url": "https://www.yespornplease.com/scene/11498067"},
    {"url": "https://www.yespornplease.com/scene/11495279"}
  ]
}'
```

2. Execute the **Shared Run Protocol** to save results to `items.json`.
3. Select the desired variant per video. Set `TARGET_QUALITY` (for example `720p`) to match a specific label, or leave it empty to pick the highest-resolution variant by `height`:

```bash
TARGET_QUALITY="${TARGET_QUALITY:-}"
jq --arg quality "$TARGET_QUALITY" '
  map({
    videoId,
    sourceUrl,
    title,
    selectedVariant: (
      if $quality != "" then
        (.mediaVariants | map(select(.quality == $quality)) | first)
      else
        (.mediaVariants | sort_by(.height // 0) | last)
      end
    )
  })
' items.json > selected-variants.json
```

4. Use `selectedVariant.mediaUrl` to download the MP4 while the link is fresh (check `selectedVariant.mediaUrlExpiresAt` when present):

```bash
jq -r '.[] | select(.selectedVariant != null) | [.videoId // "video", .selectedVariant.mediaUrl] | @tsv' selected-variants.json |
while IFS=$'\t' read -r id url; do
  curl -sS -L -o "${id}.mp4" "$url"
done
```

## Use Case 2: Batch-Extract Scene Metadata and Audit Skipped URLs

Use this when cataloging a batch of public YesPornPlease scenes (up to 100 per run) with titles, durations, uploaders, publish dates, tags, and available resolutions, and you need to know which input URLs were skipped.

1. Build `INPUT_JSON` with up to 100 scene URLs (split larger lists into chunks of 100):

```bash
INPUT_JSON='{
  "videoUrls": [
    {"url": "https://www.yespornplease.com/scene/11492837"},
    {"url": "https://www.yespornplease.com/scene/11495279"},
    {"url": "https://www.yespornplease.com/scene/11496763"}
  ]
}'
```

2. Execute the **Shared Run Protocol** to save results to `items.json`.
3. Export a flat catalog summary (set `MIN_DURATION` to filter by minimum length in seconds, or leave empty to include all rows):

```bash
MIN_DURATION="${MIN_DURATION:-}"
jq --arg minDur "$MIN_DURATION" '
  map(
    select($minDur == "" or ((.durationSeconds // 0) >= ($minDur | tonumber)))
    | {
        videoId,
        sourceUrl,
        title,
        uploaderName,
        durationSeconds,
        publishedAt,
        tags,
        qualities: [.mediaVariants[].quality | select(. != null)]
      }
  )
' items.json > catalog.json
```

4. Compare requested scene IDs against resolved `sourceUrl` values to list any skipped URLs:

```bash
jq -n --argjson input "$INPUT_JSON" --slurpfile items items.json '
  ($items[0] | map(.sourceUrl)) as $resolved
  | $input.videoUrls
  | map(.url)
  | map(select(. as $u | ($resolved | any(. as $r | $u == $r or ($u | startswith($r + "/")))) | not))
'
```

## Use Case 3: Refresh Expired Media Links from Saved Results

Use this when `mediaVariants[].mediaUrl` links from an earlier export have expired (`mediaUrlExpiresAt` has passed or downloads return HTTP 403/410).

1. Extract the saved `sourceUrl` values from the previous dataset file (`previous-items.json`) into a new `INPUT_JSON`:

```bash
INPUT_JSON=$(jq '{videoUrls: [.[].sourceUrl | {url: .}]}' previous-items.json)
```

2. Execute the **Shared Run Protocol** to save fresh results to `items.json`.
3. Verify that `items.json` contains updated `mediaVariants[].mediaUrl` values and use them immediately.

## Gotchas

- **Only `yespornplease.com` scene URLs are accepted**: URLs must be on `yespornplease.com` (or a subdomain) and contain `/scene/<numeric-id>`. Lookalike domains (such as `yespornpleasexxx.com`) and non-scene pages (`/models/...`) are silently skipped because the Actor only resolves public scene pages.
- **Maximum 100 URLs per run**: `videoUrls` enforces `maxItems: 100`. Split larger lists into multiple runs of up to 100 URLs so the API does not reject the input.
- **Success-only dataset rows**: Invalid, removed, private, or no-media scenes produce no row in the dataset. Always compare output `sourceUrl` values against your input if you need a failure report.
- **Duplicate URLs are deduplicated**: Submitting multiple URLs that normalize to the same `https://www.yespornplease.com/scene/<id>` produces one dataset row.
- **No quality filter in input**: The Actor always returns all detected variants in `mediaVariants`. Filter by `quality` or `height` after fetching `items.json`.
- **Direct links, not Apify storage**: The Actor returns source-hosted URLs rather than downloading files into Apify storage. Signed links include `mediaUrlExpiresAt`; download promptly or rerun with `sourceUrl` to refresh them.
