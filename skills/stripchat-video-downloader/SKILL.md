---
name: stripchat-video-downloader
description: "Downloads public Stripchat saved videos and records active public Stripchat live streams as MP4 files with the Apify Actor maximedupre~stripchat-video-downloader, and returns a download link plus video details for each file. Use when the user wants to save a Stripchat video, get all free saved videos of a Stripchat model, record a Stripchat live show for a set time, or pick the video quality (best, 1080p, 720p) of a Stripchat download."
---

# Stripchat Video Downloader

Run the Apify Actor `maximedupre~stripchat-video-downloader` with curl. It makes one MP4 file per saved video or live recording, stores the file in Apify storage, and writes one dataset item per file.

Only use it for media the user owns or has permission to save. It reads public pages only: it does not get paid, private, members-only, or account-gated videos.

- Store page: https://apify.com/maximedupre/stripchat-video-downloader?fpr=qn4m5w
- All input fields: https://apify.com/maximedupre/stripchat-video-downloader/input-schema?fpr=qn4m5w
- Cost per file: https://apify.com/maximedupre/stripchat-video-downloader/pricing?fpr=qn4m5w
- API reference: https://apify.com/maximedupre/stripchat-video-downloader/api?fpr=qn4m5w

## Run protocol

Every use case uses these steps. The `APIFY_TOKEN` environment variable must be set; if it is missing, ask the user for a token from the [Apify integrations page](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Start the run. Set the `timeout` query parameter (seconds) so the run lives long enough for the work (see Gotchas):

   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~stripchat-video-downloader/runs?timeout=900" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.

2. Poll the run every 15 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the dataset items, also when the status is not `SUCCEEDED`, because files saved before a failure stay in the dataset:

   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Give the user each item's `downloadUrl`. To save the file locally, run `curl -sL -H "Authorization: Bearer $APIFY_TOKEN" -o <fileName> "<downloadUrl>"`.

5. If the dataset is empty, read the run log to learn why each URL was skipped: `curl -s "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"`. Lines that start with `⚠️ Skipping` name the URL and the reason.

## Input

| Field | Use |
| --- | --- |
| `target` | Required. `savedVideos` or `liveStreams`. Only the URL list for this choice is read. |
| `savedVideoUrls` | List of `{"url": ...}` for saved video pages or model pages. Used with `savedVideos`. |
| `liveStreamUrls` | List of `{"url": ...}` for model pages. Used with `liveStreams`. |
| `captureDuration` | Seconds to record each live stream, 1 or more. Default `60`. |
| `quality` | `best` (default) or a height such as `1080p`, `720p`, `480p`. |

URLs can be on `stripchat.com`, `stripchat.global`, `stripchat.mov`, `xhamsterlive.com`, or a language subdomain of these, such as `https://de.stripchat.com/Model`.

## Output

Each dataset item is one MP4 file. Main fields: `downloadUrl`, `fileName`, `fileSizeBytes`, `sourceUrl`, `creatorUsername`, `mediaKind` (`savedVideo` or `liveStream`), `quality`, `resolution`, `durationSeconds`, `isVr`. Saved videos can also have `videoId`, `title`, `thumbnailUrl`, `publishedAt`, `engagement.likeCount`, and `sourcePrice` (tokens). A field is left out when Stripchat does not give it. A URL that gives no file makes no item.

## Use case 1: Download one saved video

Use this when the user gives a link like `https://stripchat.com/<model>/videos/<id>`.

1. Write `input.json`:

   ```json
   {
     "target": "savedVideos",
     "savedVideoUrls": [{ "url": "https://stripchat.com/KarissaChantelle/videos/8914353" }],
     "quality": "best"
   }
   ```

2. Follow the run protocol. Expect one item with `mediaKind` `savedVideo`.

## Use case 2: Download the free saved videos of a model

Use this when the user gives a model name or model page and wants that model's saved videos.

1. Build the model page URL: `https://stripchat.com/<model>`. Several models can go in one run.
2. Write `input.json`:

   ```json
   {
     "target": "savedVideos",
     "savedVideoUrls": [
       { "url": "https://stripchat.com/KarissaChantelle" },
       { "url": "https://stripchat.com/AnotherModel" }
     ],
     "quality": "720p"
   }
   ```

3. Follow the run protocol with a larger `timeout`, such as `3600`, because each video is downloaded and converted.
4. Tell the user that paid videos are not included; a model with only paid videos gives no item.

## Use case 3: Record a live stream

Use this when the user wants to record a model who is live now.

1. Build the model page URL, such as `https://stripchat.com/<model>`. The model must be in a free public show when the run checks; a private, group, or offline model is skipped.
2. Write `input.json` with the recording length in seconds:

   ```json
   {
     "target": "liveStreams",
     "liveStreamUrls": [{ "url": "https://stripchat.com/KendallTurbay" }],
     "captureDuration": 300,
     "quality": "best"
   }
   ```

3. Start the run with `timeout` at least `captureDuration` × number of URLs + 300, for example `?timeout=600` for one 300-second recording.
4. Follow the rest of the run protocol. The file can be shorter than `captureDuration` when the show ends early; check `durationSeconds`.

## Gotchas

- Set the run `timeout`. A run that ends by timeout before the MP4 is stored gives no file for that URL, and live recordings need the full `captureDuration` plus time to set up and convert.
- A chosen `quality` that Stripchat does not offer for a video skips that video. Use `best` unless the user asks for a size.
- URLs in the list that does not match `target` are ignored. Put live URLs in `liveStreamUrls` and set `target` to `liveStreams`.
- Only model pages, `/<model>/profile`, `/<model>/videos`, and `/<model>/videos/<id>` paths are supported. Other paths, such as `/<model>/photos`, are skipped.
- A run can end `FAILED` with "Stripchat could not be accessed" when no URL gave a file and Stripchat errors happened. For a live stream, check that the model is in a public show and start a new run.
- You pay per saved file, and a skipped URL costs nothing; see the pricing link above.
