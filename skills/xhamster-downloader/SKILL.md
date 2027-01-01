---
name: xhamster-downloader
description: "Downloads public xHamster videos and photo galleries with an Apify Actor: MP4 download links up to 720p, video details, and photo links. Use when the user wants to download or save an xHamster video or Shorts clip from a URL or ID, get its title, creator, tags, views or likes, or save the images of an xHamster photo gallery, including links on mirror domains such as xhaccess.com or xhopen.com."
---

# xHamster Downloader

Runs the [xHamster Downloader](https://apify.com/maximedupre/xhamster-downloader?fpr=qn4m5w) Actor, which takes a list of known video or gallery links. It has no search and does not list a channel or category, so get the links from the user first. It reads public pages only: no private or paid content.

Needs `APIFY_TOKEN` in the environment, `curl`, and `jq`. Each saved result is charged to that Apify account; see [pricing](https://apify.com/maximedupre/xhamster-downloader/pricing?fpr=qn4m5w). Every input field is on the [input schema](https://apify.com/maximedupre/xhamster-downloader/input-schema?fpr=qn4m5w) tab, and the HTTP reference is on the [API](https://apify.com/maximedupre/xhamster-downloader/api?fpr=qn4m5w) tab.

Pick the use case:

- [Download videos](#download-videos): the user wants video files or MP4 links.
- [Get video details](#get-video-details): the user wants information about videos.
- [Save photo galleries](#save-photo-galleries): the user wants gallery images.

## Run the Actor

Every use case runs these steps with its own `input.json`.

1. Start the run. The response holds the run ID and the dataset ID.

   ```bash
   curl -sS --fail-with-body -X POST "https://api.apify.com/v2/acts/maximedupre~xhamster-downloader/runs?timeout=3600" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data @input.json > run.json
   RUN_ID=$(jq -er .data.id run.json) || { cat run.json; exit 1; }   # start failed: report the error
   DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```

   `timeout` is the run time limit in seconds; it keeps a long list from being cut off. To cap the cost, add `&maxTotalChargeUsd=<amount>` with the user's budget.

2. Poll until the status is terminal. `waitForFinish` makes each request wait up to 60 seconds.

   ```bash
   while :; do
     STATUS=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" \
       -H "Authorization: Bearer $APIFY_TOKEN" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
     sleep 5
   done
   echo "$STATUS"
   ```

3. Fetch the results, also after a status other than `SUCCEEDED`, because rows saved before the run ended stay in the dataset and are already charged.

   ```bash
   curl -sS --fail-with-body "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

4. Compare the rows with the submitted links. `SUCCEEDED` does not mean every link was saved: invalid, missing, or unreadable links are skipped, and the run can have zero rows. For any missing link, read the log and tell the user the reason:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

## Download videos

1. Write `input.json`. `videos` takes full video page URLs (also Shorts, embed, mobile, and mirror domain links) or bare IDs such as `xhdGDXX`.

   ```json
   {
     "resultType": "videos",
     "videos": [
       "https://xhamster.com/videos/47-year-old-busty-milf-moon-flower-gets-ass-fucked-and-does-xhdGDXX"
     ],
     "quality": "best"
   }
   ```

   `quality` is `best`, `720p`, `480p`, `240p`, or `144p`. A video without the chosen quality gives the best one below it, or else its lowest.

2. [Run the Actor](#run-the-actor).
3. If the user wants links only, report `title`, `quality`, `downloadUrl`, and `downloadUrlExpiresAt` for each row.
4. If the user wants files, download each link right away, then check that every file exists:

   ```bash
   jq -r '.[] | [.videoId, .downloadUrl] | @tsv' items.json |
   while IFS=$'\t' read -r id url; do
     curl -L --fail -sS -o "$id.mp4" "$url" || echo "download failed: $id" >&2
   done
   ```

   For a link that expired or fails, run the Actor again for that video to get a new link. The new row is charged again.

## Get video details

Use this to check or compare videos by title, creator, length, publish date, tags, or popularity. A details row is the same row, and the same charge, as a download.

1. Write `input.json`:

   ```json
   { "resultType": "videos", "videos": ["xhdGDXX"] }
   ```

2. [Run the Actor](#run-the-actor).
3. Keep the fields the user asked about:

   ```bash
   jq 'map({videoId, url, title, creator: .creator.name, durationSeconds, publishedAt,
       viewCount, likeCount, dislikeCount, commentCount, tags})' items.json
   ```

   Rows also hold `description`, `orientation`, `width`, `height`, `thumbnailUrl`, and `formats`. A field with no known value is absent from the row, so report it as unknown, not as zero. Shorts have no `description`.

## Save photo galleries

1. Write `input.json`. `galleryUrls` is a list of objects with a `url`, each a gallery page URL (bare IDs do not work here).

   ```json
   {
     "resultType": "galleries",
     "galleryUrls": [{ "url": "https://xhamster.com/photos/gallery/my-wet-body-16657985" }],
     "includeGalleryPhotos": true,
     "maxPhotosPerGallery": 0
   }
   ```

   `includeGalleryPhotos` is off by default, which gives only `galleryId`, `url`, and `title`. `maxPhotosPerGallery` defaults to 20; `0` means all photos. Each photo link is charged on top of the gallery, so set the limit to what the user needs.

2. [Run the Actor](#run-the-actor).
3. If the user wants files, download each photo. The links are usually WebP or JPEG, so keep the extension of the link:

   ```bash
   jq -r '.[] | .galleryId as $g | .photos[]? | [$g, .position, .imageUrl] | @tsv' items.json |
   while IFS=$'\t' read -r gallery position url; do
     name=${url%%\?*}
     mkdir -p "$gallery"
     curl -L --fail -sS -o "$gallery/$position.${name##*.}" "$url" || echo "download failed: $gallery/$position" >&2
   done
   ```

## Gotchas

- One run reads one type. For videos and galleries together, start two runs: the fields of the other type are ignored.
- `downloadUrl` is an MP4 of at most 720p. `formats` can list higher qualities as `hls`, but holds no links for them, so do not promise 1080p or 4K.
- `width` and `height` describe the largest size of the video, which can be bigger than the downloaded file. `quality` states what the link gives.
- Repeated links give one row.
- `FAILED` with "Could not read any of the submitted items" means nothing was saved because xHamster did not answer well. The links can be fine: retry later, and do not tell the user the videos were removed.
- A run that reaches its cost cap stops early, so some links have no row. Do not raise the cap without the user's approval.
- A row can be saved with some `formats` entries or photos missing; the log says so.
- Remind the user to save only content they own or have permission to save.
