---
name: facebook-media-downloader
description: "Gets direct download links for public Facebook videos, reels, and photos from URLs, numeric media IDs, or the latest posts of public Pages, with all quality variants, captions, authors, engagement counts, and optional top comments, by running the Facebook Media Downloader Apify Actor through curl. Use when a user wants to download or save a Facebook video, reel, or photo, get an HD or SD mp4 link, archive the media of a Facebook Page, or collect views, reactions, and top comments for Facebook media."
---

# Facebook Media Downloader

Runs the Apify Actor [Facebook Media Downloader](https://apify.com/maximedupre/facebook-media-downloader?fpr=qn4m5w) (`maximedupre~facebook-media-downloader`). It works only with public media. It does not search by keyword and does not read profiles, groups, albums, or stories.

## Run protocol

Every use case uses these three steps. They need only `curl`, `jq`, and the `APIFY_TOKEN` environment variable. If `APIFY_TOKEN` is not set, ask the user to create a token in [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Start the run with the use case input in `input.json`:
   ```bash
   RUN=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~facebook-media-downloader/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" -d @input.json)
   RUN_ID=$(echo "$RUN" | jq -r .data.id)
   ```
2. Poll every 5 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```bash
   while :; do
     RUN=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN")
     STATUS=$(echo "$RUN" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 5
   done
   DATASET_ID=$(echo "$RUN" | jq -r .data.defaultDatasetId)
   ```
3. Fetch the rows:
   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

If the status is not `SUCCEEDED`, or a URL gives no row, read the run log at `https://api.apify.com/v2/actor-runs/$RUN_ID/log` (same header). An input that gives no media only adds a warning to the log; the run goes on.

`findBy` picks the input mode (`urls`, `ids`, or `pages`). Only the fields for that mode are used. Every field and default: [input schema](https://apify.com/maximedupre/facebook-media-downloader/input-schema?fpr=qn4m5w). Every row field: [references/output-fields.md](references/output-fields.md), read it when you need a field not named below.

## Use case 1: Download a video, reel, or photo from a link

1. Put each public link in `urls` as `{"url": "..."}` (up to 100). Video, reel, photo, post, mobile, share, and fb.watch links all work.
   ```json
   {
     "findBy": "urls",
     "urls": [{"url": "https://www.facebook.com/showTVnownow/videos/1455419742704462"}],
     "preferredQuality": "best"
   }
   ```
2. Run the protocol.
3. Give the user `downloadUrl` and `quality` from each row. For a video, check that the file has sound (see Gotchas) before you call it done. To save the file: `curl -sSL -o "$(jq -r '.[0].facebookId' items.json).mp4" "$(jq -r '.[0].downloadUrl' items.json)"`.

A post with several photos or videos gives one row for each item.

## Use case 2: Get the SD or HD file

Use this when the user wants a smaller file or names a quality.

1. Set `preferredQuality` to `sd` or `hd`. If that file is missing, the Actor uses the other one.
   ```json
   {"findBy": "urls", "urls": [{"url": "https://www.facebook.com/showTVnownow/videos/1455419742704462"}], "preferredQuality": "sd"}
   ```
2. Run the protocol and check the row `quality`, because the fallback can give the other file.

## Use case 3: Get the highest-resolution video

`downloadUrl` is the file Facebook labels HD or SD, which is not always the highest resolution. When the user asks for the sharpest or original quality, run use case 1 and then read [references/highest-resolution.md](references/highest-resolution.md) to join the best video-only stream with the audio stream.

## Use case 4: Download media by numeric ID

1. Put the IDs as strings in `ids`. Set `mediaType` to `videos` or `photos` to keep only one kind.
   ```json
   {"findBy": "ids", "ids": ["1455419742704462"], "mediaType": "all"}
   ```
2. Run the protocol and use `downloadUrl` from each row.

## Use case 5: Archive the latest media of a Facebook Page

1. Put Page usernames or full Page links in `pages`. `postsPerPage` sets how many latest posts to check on each Page (default 10). One post can hold several media items, so you can get more rows than posts.
   ```json
   {"findBy": "pages", "pages": ["facebook"], "postsPerPage": 20, "mediaType": "videos"}
   ```
2. Run the protocol.
3. Download each `downloadUrl` soon, and keep `facebookId`, `caption`, `publishedAt`, and `sourceUrl` with each file.

## Use case 6: Collect engagement and top comments

1. Turn on `includeTopComments` and set `maxTopComments` (0 means all). Each saved comment is charged, so keep the limit as low as the user needs.
   ```json
   {
     "findBy": "urls",
     "urls": [{"url": "https://www.facebook.com/showTVnownow/videos/1455419742704462"}],
     "includeTopComments": true,
     "maxTopComments": 10
   }
   ```
2. Run the protocol.
3. Report `engagement.viewCount`, `engagement.reactionCount`, `engagement.commentCount`, `engagement.shareCount`, and `topComments[].text` with `likeCount`.

## Cost

The Actor charges a start fee, one event per saved media row, and one event per saved top comment. For current prices, see the [pricing tab](https://apify.com/maximedupre/facebook-media-downloader/pricing?fpr=qn4m5w). For other API clients, see the [API tab](https://apify.com/maximedupre/facebook-media-downloader/api?fpr=qn4m5w).

## Gotchas

- Download links expire. `expiresAt` gives the time when Facebook gives it, so download the file soon or run the Actor again to get a fresh link.
- The quality labels come from Facebook. `HD` is not a resolution promise: a `Source` or `720p` item in `downloadLinks` can be sharper but has no sound. See use case 3.
- Do not assume that `downloadUrl` has sound. The main `HD` link can be a DASH fragment: its URL `tag` ends in `_video` (such as `dash_live_md_frag_2_video`), or its URL path token is the same as a `downloadLinks` item with `mimeType` `video/...`. Check the saved file with `ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 file.mp4`; empty output means no sound. Then join it with the `audio/...` item as [references/highest-resolution.md](references/highest-resolution.md) describes.
- An item in `downloadLinks` with `mimeType` `audio/...` is audio only. Do not give it as the video file.
- Only public media works. A private, deleted, or login-only item gives no row and a log warning; tell the user instead of retrying.
- `urls` items are objects with a `url` key, not plain strings. `ids` items are strings of digits.
