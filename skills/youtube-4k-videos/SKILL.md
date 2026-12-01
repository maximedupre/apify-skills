---
name: youtube-4k-videos
description: "Downloads public YouTube videos in MP4 or WebM, with 4K or 8K when available, and exports audio or subtitles. Use when asked to save videos from YouTube links, playlists, or channels, check available resolutions and languages, extract audio, or download SRT or VTT subtitles."
---

# YouTube Videos Downloader with 4K Option

Choose one workflow per run. Use the user's video IDs or links in place of the examples. Set `maxItems` to cap the total results across all sources. Omit it to remove the cap. To cover every listed video in a direct video run with a cap, set it to the number of distinct video IDs. The Actor takes public YouTube videos without age restrictions.

## Run the Actor

Set `input.json` to the JSON from the chosen workflow. Use plain curl with `APIFY_TOKEN` set in the environment. Keep the token out of logs and replies. The examples below use jq to read JSON.

Start the run and record its ID. If the POST result is unclear, check whether a run started before retrying because each start can incur a charge.

```bash
: "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
base=https://api.apify.com/v2
auth="Authorization: Bearer $APIFY_TOKEN"
run=$(curl --fail --silent --show-error -H "$auth" \
  -H 'Content-Type: application/json' --data-binary @input.json \
  -X POST "$base/acts/maximedupre~youtube-4k-videos/runs") || exit 1
run_id=$(jq -er '.data.id' <<<"$run") || exit 1
printf 'Run ID: %s\n' "$run_id" >&2
```

With those variables in the same shell, poll until the run reaches a terminal status. If a GET fails or the shell stops, resume polling with the recorded run ID.

```bash
while true; do
  run=$(curl --fail --silent --show-error -H "$auth" \
    "$base/actor-runs/$run_id") || exit 1
  status=$(jq -er '.data.status' <<<"$run") || exit 1
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 10
done

printf 'Run status: %s\n' "$status" >&2
dataset_id=$(jq -er '.data.defaultDatasetId' <<<"$run") || exit 1
curl --fail --silent --show-error -H "$auth" \
  "$base/datasets/$dataset_id/items?format=json" -o results.json
```

If the status is anything other than `SUCCEEDED`, report the status and any `data.statusMessage` from the run. Label any saved rows as partial. For each file requested locally, fetch its URL from the row as returned, including its signature, and save it under a name based on `videoId` and the returned format. For subtitles, use the filename from the URL path and keep each distinct track in its own file. Authored and automatic tracks can have the same language.

## Download videos

1. For individual videos, playlists, and channels, set `resultType` to `videoWithSound` for video with sound or `videoOnly` for silent video. Set the video format and highest acceptable resolution. For playlist or channel input, read [Batch sources](references/batch-sources.md) to choose the input field.
   ```json
   {"resultType":"videoWithSound","findBy":"video","videos":["bWHTPnP-lqQ"],"resolution":"2160p","videoFormat":"mp4","maxItems":1}
   ```
2. For a video with sound in a specific language, use the details workflow and set `audioLanguage` to an exact code from `audioLanguages`. Run the Actor with the resulting JSON.
3. Return `videoDownload.videoFileUrl`, format, width, and height for each saved video. If the user needs exact dimensions, report rows outside that requirement because the Actor can use the best available lower resolution.

## Check versions and languages before downloading

1. Choose `details` to inspect the requested video without saving a media file.
   ```json
   {"resultType":"details","findBy":"video","videos":["blv3zAQ8kDM"],"maxItems":1}
   ```
2. Run the Actor. Use `videoVersions` to report available formats and dimensions. Check both width and height because portrait and landscape videos have different dimensions. Use `audioVersions` and `audioLanguages` for audio tracks, and `captionLanguages` for subtitle codes.
3. If the user also asked for a file, use the matching workflow with the available version or exact language code.

## Save audio for listening or transcription

1. Choose `audioOnly` and the required audio format. If the user wants a specific track, use the details workflow and set `audioLanguage` to the exact code. Leave it out to use the Actor's default track selection.
   ```json
   {"resultType":"audioOnly","findBy":"video","videos":["fWDdR0MROio"],"audioFormat":"mp3","audioLanguage":"en-US","maxItems":1}
   ```
2. Run the Actor. Return `audioDownload.audioFileUrl`, format, and language when present.

## Save subtitle files for caption review

1. Choose `subtitles` and SRT or VTT. For specific tracks, get the exact codes through the details workflow. Omit `subtitleLanguages` for all available tracks.
   ```json
   {"resultType":"subtitles","findBy":"video","videos":["jNQXAC9IVRw"],"subtitleFormat":"vtt","subtitleLanguages":["en"],"maxItems":1}
   ```
2. Run the Actor. For each entry in `subtitleDownloads`, return its `subtitleFileUrl`, language, and `trackOrigin` so users can identify generated captions. If specific languages were requested, compare them with `subtitleDownloads[].language` for each returned video and report every missing language.

## Gotchas

- The Actor skips videos without the requested audio track or without any matching subtitle track. When the user asks for every listed video, compare the returned `videoId` values with the requested IDs and report any missing videos even when the run succeeds.
- Video modes save the entire video. Use the returned file for any later clip editing.
- Each run has a start charge. Each saved result has a charge based on its result type. A subtitle result can contain several files for the same video. Check current rates on the [Pricing tab](https://apify.com/maximedupre/youtube-4k-videos/pricing?fpr=qn4m5w).

See the [Actor Store page](https://apify.com/maximedupre/youtube-4k-videos?fpr=qn4m5w), the [Input schema tab](https://apify.com/maximedupre/youtube-4k-videos/input-schema?fpr=qn4m5w) for all fields, and the [API tab](https://apify.com/maximedupre/youtube-4k-videos/api?fpr=qn4m5w) for API usage.
