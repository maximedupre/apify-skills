---
name: youtube-shorts-downloader
description: "Downloads known public YouTube Shorts as video files with sound and retrieves available audio tracks. Use when a user supplies Shorts URLs or video IDs and wants saved video or separate audio files."
---

# YouTube Shorts Downloader

Pick a workflow below and save its JSON input as `input.json` before starting the run. Use the user's known public Shorts URLs or video IDs.

## Run the Actor

Use `curl` with an existing `APIFY_TOKEN`. The commands read the authorization header from standard input to keep the token out of curl's arguments. Read the JSON responses directly or use an available JSON parser.

1. Start the run and read `data.id` from the response. Save that run ID before polling. When resuming an existing run, start at step 2 with its saved run ID to avoid creating a duplicate.

   ```sh
   printf 'Authorization: Bearer %s\n' "$APIFY_TOKEN" |
     curl --fail --silent --show-error --header @- --request POST \
       --header 'Content-Type: application/json' --data-binary @input.json \
       'https://api.apify.com/v2/acts/maximedupre~youtube-shorts-downloader/runs'
   ```

2. Replace `RUN_ID` with the run ID. Read `data.status` and repeat the request about every five seconds until it returns `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Keep the terminal status and read `data.defaultDatasetId` from that response.

   ```sh
   printf 'Authorization: Bearer %s\n' "$APIFY_TOKEN" |
     curl --fail --silent --show-error --header @- \
       'https://api.apify.com/v2/actor-runs/RUN_ID'
   ```

3. Replace `DATASET_ID` with the default dataset ID and fetch the saved rows as a JSON array. If the run has no dataset ID, report its terminal status and that no dataset was available. For large batches, page with `limit` and `offset` until all items have been retrieved.

   ```sh
   printf 'Authorization: Bearer %s\n' "$APIFY_TOKEN" |
     curl --fail --silent --show-error --header @- \
       'https://api.apify.com/v2/datasets/DATASET_ID/items?format=json'
   ```

4. For `FAILED`, `ABORTED`, or `TIMED-OUT`, report the terminal status and label any saved rows as partial results. For every terminal status, match the saved rows to the requested Shorts by `videoId` because even a successful run can return zero rows or skip some Shorts. Report missing IDs and check the run log for the reason.

## Download video files with sound

1. Put the public Shorts URLs or IDs in `shortUrls`. Set `preferredResolution` if the user has a quality preference. Set `maxFileSizeMb` if the user needs a video size limit in decimal MB.

   ```json
   {"shortUrls":["https://www.youtube.com/shorts/8Zk5XzLJSAw"],"preferredResolution":"720p","maxFileSizeMb":0}
   ```

2. Follow [Run the Actor](#run-the-actor).
3. Return `mediaFileUrl` for each saved Short, or download that URL if the user asked for files. Use `bestFormat` to report the actual quality and file extension.

## Retrieve separate audio files

1. Set `shortUrls` to the public Short URLs or IDs for which the user wants audio.

   ```json
   {"shortUrls":["8Zk5XzLJSAw"]}
   ```

2. Follow [Run the Actor](#run-the-actor).
3. Read the [audio selection guide](references/audio-selection.md) to choose and return audio from each matched dataset row.

## Gotchas

- Use saved storage links as returned while the run's storage is available. YouTube source links such as `bestDownloadUrl` and `otherFormats[].downloadUrl` can expire. For a joined main file, `bestDownloadUrl` points to the video stream alone.
- Treat `preferredResolution` as a preference for the main file. The Actor can choose a higher quality when no video is available at or below the preference. It can skip a Short if the candidate videos cannot make a main file with sound.
- Omit `maxFileSizeMb` or set it to `0` for an uncapped API run. With a positive limit, video files of unknown size are filtered out and the main file must fit after joining video and audio. Audio-only files are outside that limit.
- Repeated URLs or IDs for the same video are processed once.

For the full list of inputs, check the [input schema](https://apify.com/maximedupre/youtube-shorts-downloader/input-schema?fpr=qn4m5w). Check [pricing](https://apify.com/maximedupre/youtube-shorts-downloader/pricing?fpr=qn4m5w) for current charges and the [API tab](https://apify.com/maximedupre/youtube-shorts-downloader/api?fpr=qn4m5w) for endpoint details. Open the [Actor Store page](https://apify.com/maximedupre/youtube-shorts-downloader?fpr=qn4m5w) for the product overview.
