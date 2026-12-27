---
name: reddit-media-downloader
description: "Downloads videos with sound, images, GIFs, and galleries from public Reddit post URLs by running the Reddit Media Downloader Actor on Apify. Use when the user wants to save or download Reddit media, get a v.redd.it video with audio, collect every photo in a Reddit gallery, find the post behind a v.redd.it link, or list external media links (YouTube and other hosts) shared in Reddit posts. It needs exact post or media URLs; it does not search or crawl subreddits."
---

# Reddit Media Downloader

The [Reddit Media Downloader Actor](https://apify.com/maximedupre/reddit-media-downloader?fpr=qn4m5w) turns public Reddit URLs into dataset rows, one per media link. It returns source-hosted URLs, not files, so downloading is your step. No Reddit login is needed. Runs are paid per use ([pricing](https://apify.com/maximedupre/reddit-media-downloader/pricing?fpr=qn4m5w)): a charge per run start and per media row, so put all URLs of one type in one run.

## Run the Actor

Every use case uses these steps. They need `curl`, `jq`, and `APIFY_TOKEN` in the environment.

1. Write the use case's input to `input.json`.
2. Start the run, wait for a terminal status, and fetch the rows:

```bash
AUTH="Authorization: Bearer $APIFY_TOKEN"
curl -sS --fail-with-body -X POST "https://api.apify.com/v2/acts/maximedupre~reddit-media-downloader/runs" \
  -H "$AUTH" -H "Content-Type: application/json" -d @input.json -o run.json || cat run.json
RUN_ID=$(jq -r .data.id run.json)

while :; do
  curl -sS --fail-with-body "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "$AUTH" -o run.json || { cat run.json; break; }
  STATUS=$(jq -r .data.status run.json)
  case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
  sleep 5
done

DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
curl -sS --fail-with-body "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" -H "$AUTH" -o items.json
jq '{status: .data.status, message: .data.statusMessage}' run.json; jq length items.json
```

3. Check the run log when rows are missing, even after `SUCCEEDED`: a rejected input, an unusable URL, a removed post, or a filter that matched nothing can all end in a successful run. The log names the reason:

```bash
curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID/log" -H "$AUTH"
```

A run that did not succeed can still hold rows in `items.json`. Use them, and rerun only the URLs that have none.

### Input rules

- `target` and `sourceUrls` are required. One run takes one `target`, and every URL must match it:
  - `postUrls`: `/r/{sub}/comments/{id}`, `/comments/{id}`, or `/gallery/{id}` on reddit.com.
  - `profilePostUrls`: `/user/{name}/comments/{id}` or `/u/{name}/comments/{id}`.
  - `mediaUrls`: `i.redd.it`, `v.redd.it`, `preview.redd.it`, or `external-preview.redd.it`.
- `sourceUrls` is a list of objects: `[{"url": "..."}]`.
- `maxItems` caps the media rows of the whole run; omit it or use `0` for all. A gallery yields one row per item, so rows can far outnumber URLs.
- All other fields are in the [input schema](https://apify.com/maximedupre/reddit-media-downloader/input-schema?fpr=qn4m5w). API details are in the [API tab](https://apify.com/maximedupre/reddit-media-downloader/api?fpr=qn4m5w).

## Download Reddit videos with sound

Reddit serves video and audio as separate files. A row's `downloadUrl` is the video alone, so merge it with an audio stream (needs `ffmpeg`).

1. Run the Actor with:

```json
{
  "target": "postUrls",
  "sourceUrls": [{"url": "https://www.reddit.com/r/GuysBeingDudes/comments/1pjxa12/how_to_deal_with_a_crooked_beam/"}],
  "mediaTypes": ["video"],
  "videoContainer": "mp4"
}
```

2. Download each video, pick its highest-bitrate audio stream, and merge. A video with no audio stream is silent at the source and is saved as is.

```bash
mkdir -p media
jq -r '.[] | select(.video) | [
    "\(.post.id // "video")-\(.downloadUrl | split("/")[3])",
    .downloadUrl,
    ((.video.audioStreams // []) | max_by(.bitrateKbps // 0) | .url // "")
  ] | @tsv' items.json |
while IFS=$'\t' read -r name video audio; do
  if [ -n "$audio" ]; then
    curl -fsSL "$video" -o "media/$name.video" &&
    curl -fsSL "$audio" -o "media/$name.audio" &&
    ffmpeg -nostdin -y -loglevel error -i "media/$name.video" -i "media/$name.audio" \
      -map 0:v:0 -map 1:a:0 -c copy "media/$name.mp4" &&
    rm "media/$name.video" "media/$name.audio"
  else
    curl -fsSL "$video" -o "media/$name.mp4"
  fi
done
```

3. Report the saved files, and any post that produced no file.

For a smaller file, add `"maxVideoQuality": "720p"` (or `360p`, `480p`, `1080p`). A video with no labelled version within the limit is left out. Subtitle links, when Reddit has them, are in `video.subtitleStreams` and can be `m3u8` playlists.

## Save images, GIFs, and galleries from posts

1. Run the Actor with:

```json
{
  "target": "postUrls",
  "sourceUrls": [
    {"url": "https://www.reddit.com/r/walkingpics/comments/1lva509/hiking/"},
    {"url": "https://www.reddit.com/r/aww/comments/9x5mvy/14_years_young_a_little_older_a_little_wiser_but/"}
  ],
  "mediaTypes": ["image", "gif", "gallery"]
}
```

2. Download the files. The name keeps the post ID and the gallery position (`gallery.itemIndex`, starting at 1), because rows are not a reliable order.

```bash
mkdir -p media
jq -r '.[] | select(.mediaType != "external" and (.video | not)) | [
    .downloadUrl,
    "\(.post.id // "media")-\(.gallery.itemIndex // 1)-\(.downloadUrl | split("?")[0] | split("/") | last)"
  ] | @tsv' items.json |
while IFS=$'\t' read -r url name; do curl -fsSL "$url" -o "media/$name"; done
```

3. For each gallery, compare the saved count with `gallery.itemCount` and report missing items.

Some Reddit GIFs are video files: their rows have a `video` object, and the command above skips them. Download those with the commands of the video section.

## Find external media shared in posts

For posts that link or embed media hosted outside Reddit, such as YouTube or PeerTube.

1. Run the Actor with:

```json
{
  "target": "postUrls",
  "sourceUrls": [{"url": "https://www.reddit.com/comments/jwve2z/"}],
  "includeExternalMedia": true,
  "includeExternalMediaMetadata": true,
  "mediaTypes": ["gif"]
}
```

`mediaTypes` cannot be empty and does not filter external media, so `["gif"]` keeps paid Reddit-hosted rows to a minimum. Include `includeExternalMediaMetadata` only when the user wants `viewCount` or `uploadDate`: each row that gets one costs extra, and many hosts state neither.

2. List the links:

```bash
jq '.[] | select(.mediaType == "external") | {post: .post.permalink, provider: .external.provider, url: .downloadUrl, viewCount, uploadDate}' items.json
```

3. Report the links. An external `downloadUrl` is often a web page, not a file, so fetch it with a tool made for that host if the user wants the file. An embedded player can be returned even when the video was removed.

## Trace a direct Reddit media link

For a bare `v.redd.it` or `i.redd.it` link: get the quality options and, for videos, the post it came from.

1. Run the Actor with:

```json
{
  "target": "mediaUrls",
  "sourceUrls": [{"url": "https://v.redd.it/e3gzfhuzrk6g1"}]
}
```

2. Read the post and the versions:

```bash
jq '.[] | {sourceUrl, downloadUrl, post, versions: [.video.variants[]? | {width, height, url}]}' items.json
```

3. To save a video with sound, use the commands of the video section.

The post search covers videos only, so image and GIF rows never have `post`. For a video without `post`, raise `maxParentDiscoveryPages` above its default of 5 and rerun; a post that Reddit search does not show stays unfound.

## Gotchas

- Short `redd.it` links and `/s/` share links are rejected. Submit the full post URL that they open.
- Subreddit, user, and search listing pages are not sources. Collect the post URLs first.
- `quality` is Reddit's file label and can be missing. Use `width` and `height` for the real size.
- A post with only text or an ordinary web link has no media and produces no row.
- `post`, `classification` (NSFW, spoiler, flair), `dimensions`, and `fileSizeBytes` are optional. Handle their absence.
