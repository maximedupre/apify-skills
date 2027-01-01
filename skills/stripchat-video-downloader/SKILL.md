---
name: stripchat-video-downloader
description: "Downloads public Stripchat saved videos and records active public Stripchat live streams as MP4 files with the Apify Actor maximedupre~stripchat-video-downloader, and returns a download link plus video details for each file. Use when the user wants to save a Stripchat video, get all free saved videos of a Stripchat model, record a Stripchat live show for a set time, or pick the video quality (best, 1080p, 720p) of a Stripchat download."
---

# Stripchat Video Downloader

Run the Apify Actor `maximedupre~stripchat-video-downloader` with curl. It makes one MP4 file per saved video or live recording, and stores the file in Apify storage.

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

5. Read the run log, also when the dataset has items, because one URL or some videos of a model can fail while others succeed: `curl -s "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"`. Tell the user each line that starts with `⚠️`: it says which URL gave no file or an incomplete result, and why.

## Input

| Field | Use |
| --- | --- |
| `target` | Required. `savedVideos` or `liveStreams`. Only the URL list for this choice is read. |
| `savedVideoUrls` | List of `{"url": ...}` for saved video pages or model pages. Used with `savedVideos`. |
| `liveStreamUrls` | List of `{"url": ...}` for model pages. Used with `liveStreams`. |
| `captureDuration` | Seconds to record each live stream, 1 or more. Default `60`. |
| `quality` | `best` (default) or a quality name such as `1080p`, `720p`, `480p`. |

URLs can be on `stripchat.com`, `stripchat.global`, `stripchat.mov`, `xhamsterlive.com`, or a language subdomain of these, such as `https://de.stripchat.com/Model`.

## Output

Each dataset item is one MP4 file. Main fields: `downloadUrl`, `fileName`, `fileSizeBytes`, `sourceUrl`, `creatorUsername`, `mediaKind` (`savedVideo` or `liveStream`), `quality`, `resolution`, `isVr`. Saved videos can also have `videoId`, `title`, `thumbnailUrl`, `publishedAt`, `durationSeconds`, and `engagement.likeCount`. A field is left out when Stripchat does not give it. A URL that gives no file makes no item.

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
4. When you report a model's videos, tell the user that paid and other non-public videos are left out with no `⚠️` line, so the files may not be all of the model's videos. If you set a specific `quality`, say that it can also leave videos out (see Gotchas). For a model with no item, or with a `⚠️` line, give the reason from the log instead of guessing, because a failed read does not mean the videos are paid.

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

3. Start the run with `timeout` at least `captureDuration` + 900, for example `?timeout=1200` for a 300-second recording. The extra time covers the Actor's retries when Stripchat cannot be read, plus file preparation. Several URLs in one run record at the same time, so the number of URLs does not multiply the recording time.
4. Follow the rest of the run protocol. The file can be shorter than `captureDuration` when the show ends early or Stripchat stops answering. When the exact length matters, check the file itself.

## Gotchas

- Set the run `timeout`. A run that ends by timeout before the MP4 is stored gives no file for that URL.
- A chosen `quality` that Stripchat does not offer for a video skips that video. On a model page the log does not warn about this when other videos of the model are saved. Use `best` unless the user asks for a size.
- Only model pages, `/<model>/profile`, `/<model>/videos`, and `/<model>/videos/<id>` paths are supported. Other paths, such as `/<model>/photos`, are skipped.
- A run ends `FAILED` with "Stripchat could not be accessed" when no URL gave a file because Stripchat could not be read. This does not show that the video is gone or the model offline, so start a new run later. The Actor retries before it gives up, so such a run can take over 10 minutes.
- You pay per saved file, plus a start charge for each run, also when the run saves no file. A skipped URL adds no file charge; see the pricing link above.
