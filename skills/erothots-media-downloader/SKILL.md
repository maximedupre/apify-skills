---
name: erothots-media-downloader
description: "Resolve public EroThots video URLs or IDs into direct highest-quality MP4 download links, expiry timestamps, and video metadata via the Apify API. Use when downloading EroThots videos, resolving erothots.co, erothots.is, or erothots1.com links or bare video IDs to MP4 URLs, batch-processing up to 1,000 video targets, or extracting titles, tags, durations, thumbnails, and MP4 quality options."
---

# EroThots Media Downloader

Resolve known public EroThots video page URLs (`erothots.co`, `erothots.is`, `erothots1.com`) or bare video IDs into direct source MP4 links in the highest quality found, along with video metadata and available MP4 options.

- Store page: [EroThots Media Downloader](https://apify.com/maximedupre/erothots-media-downloader?fpr=qn4m5w)
- Full input fields: [Input schema](https://apify.com/maximedupre/erothots-media-downloader/input-schema?fpr=qn4m5w)
- Cost breakdown: [Pricing](https://apify.com/maximedupre/erothots-media-downloader/pricing?fpr=qn4m5w)
- API reference: [API](https://apify.com/maximedupre/erothots-media-downloader/api?fpr=qn4m5w)

## Run protocol

Requires `APIFY_TOKEN` in the environment. Run the Actor `maximedupre~erothots-media-downloader` with plain `curl`:

1. Start the run and capture `runId` and `defaultDatasetId`:

```bash
RUN_JSON=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~erothots-media-downloader/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"videoTargets":["https://erothots.co/video/ahhuucgillf/hanacutiee/"]}')

RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_JSON" | jq -r '.data.defaultDatasetId')
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 3
done
```

3. Fetch dataset items once `STATUS` is `SUCCEEDED`:

```bash
curl -sS \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use cases

### 1. Resolve a single video URL or ID to a direct MP4 link

Use this when the user has one public EroThots video page URL or bare video ID and needs a direct MP4 link to play or download.

1. Build the input JSON with `videoTargets` containing the single URL or ID:

```json
{
  "videoTargets": [
    "https://erothots.is/video/ofbynkqexfxr/amber-cutie-amber-lynne-of/"
  ]
}
```

2. Start, poll, and fetch results using the Run protocol above.
3. Read `downloadUrl`, `selectedQuality`, and `downloadUrlExpiresAt` (when present) from the returned item.
4. If the user asked to download the file locally, fetch `downloadUrl` promptly before `downloadUrlExpiresAt` passes.

### 2. Batch-resolve up to 1,000 video targets for archiving or pipelines

Use this when the user has a list of EroThots URLs across `erothots.co`, `erothots.is`, `erothots1.com`, or bare video IDs to resolve in one run.

1. Combine up to 1,000 entries into `videoTargets`. Mixing domains and bare IDs is supported:

```json
{
  "videoTargets": [
    "https://erothots.co/video/ahhuucgillf/hanacutiee/",
    "https://erothots1.com/1treus8j8qkg-noey_yanisa-video-leaked-onlyfans",
    "ahhuucgillf"
  ]
}
```

2. If the user has more than 1,000 targets, split them into chunks of at most 1,000 per run.
3. Start, poll, and fetch results for each run using the Run protocol above.
4. Save the JSON array or extract `videoId`, `pageUrl`, `downloadUrl`, and `downloadUrlExpiresAt` for downstream downloading. Compare returned `videoId` values against the submitted list to report any skipped targets.

### 3. Audit video metadata, tags, and available MP4 quality options

Use this when the user wants structured catalog data (titles, descriptions, durations, dimensions, tags, thumbnails, and quality options) without downloading the MP4 files.

1. Submit the known public URLs or IDs in `videoTargets`:

```json
{
  "videoTargets": [
    "https://erothots.co/video/ahhuucgillf/hanacutiee/"
  ]
}
```

2. Start, poll, and fetch results using the Run protocol above.
3. Inspect the metadata fields on each item: `videoId`, `pageUrl`, `title`, `description`, `durationSeconds`, `width`, `height`, `tags`, `thumbnailUrl`, `selectedQuality`, and `availableOptions` (array of `{quality, width, height}`). Omit absent optional fields rather than assuming defaults, because the Actor omits fields EroThots does not provide.

## Gotchas

- **Expiring links**: `downloadUrl` points directly to the source CDN, not Apify storage. When EroThots sets an expiry time, `downloadUrlExpiresAt` reports it in ISO 8601 format; download or pass the URL downstream before it expires instead of storing it permanently.
- **Supported target formats only**: Accepted inputs are `erothots.co` and `erothots.is` `/video/<id>/<slug>/` URLs, `erothots1.com` `/video/<id>/<slug>/` or `/<id>-<slug>` URLs, and bare alphanumeric video IDs (3 to 32 characters). Profile, search, tag, or unsupported-host URLs are skipped with a warning and yield 0 rows, because the Actor does not crawl or search EroThots.
- **Automatic best quality**: There is no `quality` input field. The Actor always picks the tallest MP4 option for `downloadUrl` and lists every found option in `availableOptions`.
- **Automatic deduplication**: Repeating the same video ID in one run—even as a bare ID alongside a URL on another EroThots domain—keeps only the first occurrence and skips later duplicates.
- **Public videos only**: Private, removed, or account-only videos cannot be resolved and are skipped without creating dataset rows.
- **Pay-per-event billing**: Each run charges a start event ($0.005) plus $0.009 per saved video row. Skipped, invalid, duplicate, or unavailable targets are not charged as video events. Check [Pricing](https://apify.com/maximedupre/erothots-media-downloader/pricing?fpr=qn4m5w) for current rates.
