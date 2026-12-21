---
name: pornhub-downloader
description: "Collects public Pornhub video data and a saved video file download link with the Apify Actor maximedupre~pornhub-downloader, from video URLs, listing page URLs, or search terms. Use when an agent must download a Pornhub video, get its title, duration, views, likes, tags, categories, performers, channel, thumbnail, or HLS links, or list videos for a search or listing page with production and duration filters."
---

# Pornhub Downloader

Runs the Apify Actor [Pornhub Downloader](https://apify.com/maximedupre/pornhub-downloader?fpr=qn4m5w) with plain `curl`. Each dataset item is one public video that the Actor read and saved: `viewKey`, `title`, `pageUrl`, `downloadUrl` (always present), plus `description`, `durationSeconds`, `uploadDate`, `thumbnailUrl`, `engagement`, `taxonomy`, `channel`, `media`, `discovery`, and `nextVideo` when Pornhub shows them.

Every field and its limits are on the [input schema tab](https://apify.com/maximedupre/pornhub-downloader/input-schema?fpr=qn4m5w). Costs are on the [pricing tab](https://apify.com/maximedupre/pornhub-downloader/pricing?fpr=qn4m5w): a run start charge plus one charge per saved video. Set `maxItems` to control cost.

## Run protocol

Every use case uses these steps. `APIFY_TOKEN` must be set in the environment.

1. Start the run with the use case input in `input.json`:
   ```sh
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~pornhub-downloader/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```
   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.
2. Poll the run every 10 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```sh
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
   Saving a video file takes time, often minutes per video, so do not stop polling early.
3. Fetch the items:
   ```sh
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```
4. If the status is not `SUCCEEDED`, read `data.statusMessage` from step 2 and the run log at `GET https://api.apify.com/v2/actor-runs/<runId>/log`. Fetch the dataset anyway, because a run can save some videos before it stops.

More API options are on the [API tab](https://apify.com/maximedupre/pornhub-downloader/api?fpr=qn4m5w).

## Use case 1: Download or inspect specific videos

Use this when the user gives one or more video page URLs (`view_video.php?viewkey=...`).

1. Set `findBy` to `videoUrls` and put each URL in `videoUrls` as an object with a `url` key (1 to 500 URLs).
2. Run the protocol.
3. Give the user `downloadUrl` for the video file, and the fields they asked for. Match items to URLs by `viewKey`, because item order and the URL form can differ.

```json
{
  "findBy": "videoUrls",
  "videoUrls": [{ "url": "https://www.pornhub.com/view_video.php?viewkey=671bec5c59729" }]
}
```

## Use case 2: Find videos by search term

Use this when the user wants videos about a topic.

1. Set `findBy` to `searchTerms` and list the terms in `searchTerms`.
2. Add filters if the user asks: `production` (`all`, `professional`, `homemade`), `minDuration` and `maxDuration` (`none`, `10`, `20`, `30` minutes). `minDuration` must not be longer than `maxDuration`, or the run stops.
3. Set `maxItems` to the number of videos the user needs. The limit counts for the whole run.
4. Run the protocol. `discovery.query` and `discovery.rank` tell which term found each video and where.

```json
{
  "findBy": "searchTerms",
  "searchTerms": ["music video"],
  "production": "professional",
  "minDuration": "10",
  "maxDuration": "30",
  "maxItems": 20
}
```

## Use case 3: Collect videos from listing pages

Use this when the user gives a channel, category, model, or search results page URL.

1. Set `findBy` to `listingUrls` and put each page in `listingUrls` as an object with a `url` key.
2. Set the same filters and `maxItems` as in use case 2 if needed.
3. Run the protocol. `discovery.listingUrl` tells which page found each video.

```json
{
  "findBy": "listingUrls",
  "listingUrls": [{ "url": "https://www.pornhub.com/video/search?search=music+video" }],
  "maxItems": 50
}
```

## Gotchas

- Only the list that matches `findBy` is used. The default `findBy` is `searchTerms`, so input with only `videoUrls` and no `findBy` ignores the URLs and stops with "Add at least one search term to start." Always set `findBy`.
- There is no `targets` field. Unknown fields are ignored, so check field names against the input schema tab.
- `production`, `minDuration`, and `maxDuration` do nothing for video URLs.
- A video that cannot be read or saved is left out with a log warning, and the run continues. When no video is saved because pages or files failed to load, the run ends `FAILED` with a status message that says to try again later. Retry later once before you tell the user the video is not available; check that the URL opens a public video.
- `downloadUrl` works only while Apify keeps the run's key-value store. The `media` HLS links come from Pornhub and can expire, so run again for fresh links.
- Each saved video is charged. Without `maxItems` (or with `0`), search terms and listing URLs can save many videos.
