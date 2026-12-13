---
name: facebook-page-video-downloader
description: "Exports public videos and Reels from Facebook Pages or direct video links with the Apify Actor maximedupre~facebook-page-video-downloader: MP4 and M4A download links, captions, transcripts, publish times, views, reactions, shares, Page details, and optional comments. Use when an agent needs Facebook Page video data, a Facebook video or Reel download link, Page Reels stats, or comments on Facebook videos."
---

# Facebook Page Video Downloader

Runs the Apify Actor [Facebook Page Video Downloader](https://apify.com/maximedupre/facebook-page-video-downloader?fpr=qn4m5w) over plain HTTP. It reads only public content: no personal profiles, groups, private videos, or keyword search.

## Run protocol

Every use case below uses these three calls. `APIFY_TOKEN` must be set in the environment; the token stays out of the request body and the output.

1. Start the run with the use case input saved in `input.json`:

   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~facebook-page-video-downloader/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the reply.
2. Poll every 10 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```sh
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the items:

   ```sh
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

The run is done when step 3 returns. A status other than `SUCCEEDED` means the items can be incomplete; report the status to the user. Every input field is listed on the [input schema tab](https://apify.com/maximedupre/facebook-page-video-downloader/input-schema?fpr=qn4m5w). For the meaning of each output field, read [references/output-fields.md](references/output-fields.md) when you must pick or explain fields.

## Use case 1: Export the videos and Reels of a Page

For content audits, competitor research, and performance tables.

1. Put 1 to 50 Pages in `pageTargets`. A Page URL, Videos or Reels tab URL, handle, numeric profile ID, or delegate Page ID all work.
2. Set `pageTabs`: `videos`, `reels`, `both`, or `auto` (a tab URL picks that tab, other entries use Videos).
3. Set `maxResults` to cap cost; `0` or no value gets all available videos.
4. Run the protocol. Each item has `page`, `videoId`, `videoUrl`, `listingTab`, `rank`, `publishedAt`, `playCount`, `reactionCount`, and `shareCount`.

```json
{"findBy": "pages", "pageTargets": ["https://www.facebook.com/facebook"], "pageTabs": "both", "maxResults": 50}
```

## Use case 2: Recent or popular videos only

For tracking new uploads or finding top performers.

1. Build the use case 1 input.
2. Add `publishedFrom` (`YYYY-MM-DD`, start of that day in UTC) to skip older videos, and `minViews` to skip videos with fewer plays. `minViews` also skips videos with no known play count.
3. Run the protocol. Sort the items by `playCount` or `publishedAt` as the user asks.

```json
{"pageTargets": ["https://www.facebook.com/Meta"], "pageTabs": "reels", "publishedFrom": "2026-11-01", "minViews": 10000, "maxResults": 100}
```

## Use case 3: Details and download links for specific videos

For a user who pastes Facebook video or Reel links.

1. Set `findBy` to `links` and put 1 to 50 links in `videoUrls` as `{"url": "..."}` objects.
2. Set `downloadFormat` to `mp4`, `m4a`, or `both` to have the Actor check each file and add `media.fileSizeBytes` and `media.quality`. Keep `none` when only the links are needed. `videoQuality` (`HD` or `SD`) picks the preferred MP4; `maxFileSizeMB` and `maxTotalSizeMB` skip large files.
3. Run the protocol. Give the user `media.hdUrl` or `media.sdUrl` for video and `media.audioFileUrl` for audio. Download them soon: they expire at the matching `...ExpiresAt` time.

```json
{"findBy": "links", "videoUrls": [{"url": "https://www.facebook.com/reel/1765474204639221"}], "downloadFormat": "both", "videoQuality": "HD"}
```

## Use case 4: Collect comments on videos

For sentiment or audience research.

1. Build the input of use case 1 or 3.
2. Set `includeComments` to `true` and `maxCommentsPerVideo` (`0` gets all available comments; the default is 10).
3. Run the protocol. Comments are in each item's `comments` array.

```json
{"pageTargets": ["https://www.facebook.com/WhatsApp"], "maxResults": 10, "includeComments": true, "maxCommentsPerVideo": 50}
```

## Cost

The Actor charges per saved video and per saved comment, plus a small start fee. Before a large run, check the [pricing tab](https://apify.com/maximedupre/facebook-page-video-downloader/pricing?fpr=qn4m5w) and set `maxResults` and `maxCommentsPerVideo` so the user gets no surprise bill.

## Gotchas

- `maxResults` counts unique videos across the whole run, not per Page. A video found through two targets is saved once, under the first target.
- Missing fields are left out of an item, not set to zero. Facebook does not give every count for every video, so check that a field exists before you sum it.
- For a Page whose address has the form `/people/{name}/{id}/`, `page.handle` is the decoded name part of that address, not a short vanity handle. Use `page.id` to match Pages across runs.
- `media.*Url` links expire. Store `videoId` to identify a video, and run the Actor again for fresh links.
- The Actor does not host files. Even with `downloadFormat` set, the user downloads from the `media` links.
