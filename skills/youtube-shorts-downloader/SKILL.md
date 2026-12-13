---
name: youtube-shorts-downloader
description: "Downloads public YouTube Shorts and retrieves Short details. Use when a user wants video with sound or separate audio from Shorts URLs or IDs, needs captions or public counts, or wants to find Shorts by keyword, channel or hashtag."
---

# YouTube Shorts Downloader

Pick a workflow below and save its JSON input as `input.json` before starting the run. Set `findBy` to select one list per run. It defaults to `urls` for `shortUrls` and ignores the other lists. Use separate runs for different search methods.

Downloads are off by default. Set `includeMedia` to `true` for files. Budget for the run start, each saved Short and one extra charge per Short with any saved files. Check [pricing](https://apify.com/maximedupre/youtube-shorts-downloader/pricing?fpr=qn4m5w) before estimating costs.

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

4. For `FAILED`, `ABORTED`, or `TIMED-OUT`, report the terminal status and label any saved rows as partial results. For direct inputs, match each requested video ID to the ID after `/shorts/` in `shortUrl`. Report missing IDs or empty searches even on success. Check the run log and report only confirmed reasons. An unreadable Short does not establish that it was deleted.

## Download video files with sound

1. Put the public Shorts URLs or IDs in `shortUrls`. When choosing quality or limiting file size, read the [video guide](references/video.md).

   ```json
   {"shortUrls":["https://www.youtube.com/shorts/8Zk5XzLJSAw"],"includeMedia":true,"preferredResolution":"720p","maxFileSizeMb":0}
   ```

2. Follow [Run the Actor](#run-the-actor).
3. Follow the [video guide](references/video.md) to check and return the main download for each Short.

## Retrieve separate audio files

1. Set `shortUrls` to the public Short URLs or IDs for which the user wants audio. The default limit of one file includes the main video. Use `maxMediaFilesPerShort: 0` to try all eligible files, including other videos, because there is no audio-only mode.

   ```json
   {"shortUrls":["8Zk5XzLJSAw"],"includeMedia":true,"maxMediaFilesPerShort":0}
   ```

2. Follow [Run the Actor](#run-the-actor).
3. Read the [audio selection guide](references/audio-selection.md) to choose and return audio from each matched dataset row.

## Find Shorts and compare public counts

1. Choose a search method and set a run limit with `maxItems`. Use `maxShortsPerSource` to limit each distinct search. Omitting either limit or setting it to zero leaves that limit open.

   ```json
   {"findBy":"keywords","keywords":["bread scoring","sourdough shaping"],"maxShortsPerSource":3,"maxItems":6}
   ```

2. For channel or hashtag searches, or to interpret search rank and overlapping results, read the [search guide](references/search.md).
3. Follow [Run the Actor](#run-the-actor).
4. List each `shortUrl` with its `discoveryInput`, title, channel name and available `viewCount`, `likeCount` and `commentCount`. When comparing counts, mark missing values as unknown and rank only rows with a reported value.

## Get captions for known Shorts

1. Supply the URLs or IDs and set `captionLanguage` to the requested language code.

   ```json
   {"shortUrls":["8Zk5XzLJSAw"],"captionLanguage":"es"}
   ```

2. Follow [Run the Actor](#run-the-actor).
3. When processing caption results, follow the [caption guide](references/captions.md) to return a transcript or report missing captions for each Short.

## Gotchas

- Use saved storage links as returned while the run's storage is available. YouTube source links can expire.
- Only the first URL or ID for a video is tried, even if it fails.
- Date filters exclude Shorts with unknown publication dates. Use inclusive UTC bounds such as `"publishedAfter":"2025-01-01"` and `"publishedBefore":"2025-01-31"` for a full month.

For the full list of inputs, check the [input schema](https://apify.com/maximedupre/youtube-shorts-downloader/input-schema?fpr=qn4m5w). Check the [API tab](https://apify.com/maximedupre/youtube-shorts-downloader/api?fpr=qn4m5w) for endpoint details. Open the [Actor Store page](https://apify.com/maximedupre/youtube-shorts-downloader?fpr=qn4m5w) for the product overview.
