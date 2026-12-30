---
name: telegram-media-downloader
description: "Collects direct public Telegram photo, video, audio, and voice-message links with source post text and file metadata. Use when an agent needs media from known Telegram posts, a filtered public channel archive, or multiple public handles for a media inventory."
---

# Telegram Media Downloader

Use the [Actor Store page](https://apify.com/maximedupre/telegram-media-downloader?fpr=qn4m5w) for public Telegram media. Results contain one row per media file. Public pages require no Telegram login. Private channels, invite-only groups, direct messages, deleted posts, and `/c/` links are unavailable.

## Run and retrieve results

Use this protocol for every workflow below. It requires `curl`, `jq`, and an `APIFY_TOKEN` environment variable. Keep the token out of logs and saved input. Review [pricing](https://apify.com/maximedupre/telegram-media-downloader/pricing?fpr=qn4m5w) for cost questions: a run-start event applies even to empty runs, and saved media rows incur media events.

1. Choose a workflow and save its JSON as `input.json` in a working directory. Check all input fields against the [input schema](https://apify.com/maximedupre/telegram-media-downloader/input-schema?fpr=qn4m5w). Set explicit collection limits for a bounded run.
2. Start the run with the following command. Save the response before polling so the run ID survives a session interruption; if the request outcome is uncertain, check for the run before starting another paid run.

   ```sh
   curl --fail-with-body --silent --show-error \
     --request POST \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     --header 'Content-Type: application/json' \
     --data-binary @input.json \
     'https://api.apify.com/v2/acts/maximedupre~telegram-media-downloader/runs' \
     > run.json
   run_id=$(jq -er '.data.id' run.json)
   ```

3. Poll until the run reaches a terminal status. There is no overall polling deadline; resume with the saved run ID after a client interruption. A curl failure exits this shell block rather than creating a replacement run.

   ```sh
   (
     set -e
     run_id=$(jq -er '.data.id' run.json)
     while :; do
       curl --fail-with-body --silent --show-error \
         --header "Authorization: Bearer $APIFY_TOKEN" \
         "https://api.apify.com/v2/actor-runs/$run_id" > status.json
       status=$(jq -er '.data.status' status.json)
       case "$status" in
         SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
         *) sleep 5 ;;
       esac
     done
     printf 'Terminal status: %s\n' "$status"
     dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
     curl --fail-with-body --silent --show-error \
       --header "Authorization: Bearer $APIFY_TOKEN" \
       "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
       > items.json
   )
   ```

4. Inspect the terminal status and `items.json`. Label results from `FAILED`, `ABORTED`, or `TIMED-OUT` runs as partial. Even a successful run can have skipped unavailable targets; consult its log before claiming complete coverage. For API troubleshooting, use the [API tab](https://apify.com/maximedupre/telegram-media-downloader/api?fpr=qn4m5w).

## Use case 1: Collect media from a known public post

1. Select `target: "post"` and put full post URLs, including their numeric message IDs, in `postUrls`. This example checks one post and keeps up to ten media files:

   ```json
   {
     "target": "post",
     "postUrls": [{"url": "https://t.me/telegram/441"}],
     "mediaTypes": ["all"],
     "maxMediaItems": 10
   }
   ```

2. Run the shared protocol and retain each row's `postUrl`, `mediaType`, `mediaUrl`, and `position`.
3. Return the links with source attribution, or retrieve requested files using the [Gotchas](#gotchas) guidance. Apply its caption handling when including `postText`.

## Use case 2: Collect media for a topic or publication window

1. Read [archive filters](references/archive-filters.md) when selecting dates, keywords, or a file size limit. Choose a public archive and bounded scan. This example collects videos from posts mentioning a topic:

   ```json
   {
     "target": "channel",
     "channelUrls": [{"url": "https://t.me/s/telegram"}],
     "mediaTypes": ["video"],
     "includeKeywords": ["calls"],
     "maxPostsPerChannel": 100,
     "maxMediaItems": 20
   }
   ```

2. Run the shared protocol. Report both the media limit and the post scan limit with the results; assess date coverage using [archive filters](references/archive-filters.md).
3. Return matching media grouped by `postUrl`, with `postDate` and caption when available. Describe an empty dataset as no matching media within the inspected scope.

## Use case 3: Build a media inventory across public handles

1. Put public usernames in `handles` with `target: "handle"`. This example scans two public handles for photos:

   ```json
   {
     "target": "handle",
     "handles": ["@telegram", "@durov"],
     "mediaTypes": ["photo"],
     "maxPostsPerChannel": 50,
     "maxMediaItems": 30
   }
   ```

2. Run the shared protocol. Group rows by `channelHandle` and `postUrl`; retain `position` to distinguish files in a post. For a quota per handle, run each handle separately using the limits described under [Gotchas](#gotchas).
3. Use `fileSizeBytes`, `sha256`, and available dimensions or codecs for an inventory. Compare `sha256` values to identify identical file bytes across posts; keep all source post links when deduplicating files. Apply the [Gotchas](#gotchas) guidance when retrieving requested files.

## Gotchas

- Only the list selected by `target` is read. Use separate runs to mix handles and URL lists. In URL lists, an entry without a message ID scans an archive even under `target: "post"`.
- `maxMediaItems` limits saved media rows across the run; omission or `0` collects all available results. `maxPostsPerChannel` counts inspected posts per archive, including posts with no media; omission removes that scan limit. Form prefills are not API defaults.
- Use `all` alone in `mediaTypes`, or distinct selections from `photo`, `video`, and `audio`. Video includes animated GIFs and round notes; audio includes voice messages when public file links exist.
- Required row keys are `mediaUrl`, `mediaType`, `postUrl`, `postId`, and `position` (starting at 1). Read other keys as optional and tolerate null values where supplied. Text-only posts produce no media rows.
- `postText` keeps source line breaks. Retain the decoded string when exporting paragraphs, list items, or adjacent URLs; JSON represents line feeds as `\n`. If a downstream format needs one line, replace line breaks with separators instead of deleting them, which would join words and sentences. Deduplicate by `postUrl` before counting captions because each file repeats its post details.
- Media files remain at Telegram; the dataset is a link and metadata inventory. Fetch requested files from `mediaUrl` promptly because source links can expire. File metadata can be absent when the format cannot be recognized.
