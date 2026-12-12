---
name: mumsnet-scraper
description: "Gets Mumsnet Talk threads and posts (text, author, time, quotes, images, thread details) by keyword search, board, or thread link, through the Apify Actor maximedupre~mumsnet-scraper. Use when the user wants UK parent opinions, consumer research, or brand mentions from Mumsnet, needs every reply of a Mumsnet thread, wants to browse a board such as AIBU, or wants to monitor Mumsnet for new posts."
---

# Mumsnet Scraper

This skill runs the Apify Actor [Mumsnet Scraper](https://apify.com/maximedupre/mumsnet-scraper?fpr=qn4m5w) with curl. It needs the `APIFY_TOKEN` environment variable. If it is not set, ask the user for an Apify API token from [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

The Actor returns two row types:
- **Thread rows** (`resultType: "threads"`): one row per thread with `title`, `url`, `replyCount`, `board`, `startedAt`, and `openingMessage`. Cheaper; use them to find and rank threads.
- **Post rows** (`resultType: "posts"`): one row per post (opening post and replies) with `text`, `author`, `postedAt`, `isByOriginalPoster`, `quotes`, `images`, and a nested `thread` object.

Every input field is listed on the [input schema tab](https://apify.com/maximedupre/mumsnet-scraper/input-schema?fpr=qn4m5w). For costs per row, see the [pricing tab](https://apify.com/maximedupre/mumsnet-scraper/pricing?fpr=qn4m5w).

## Run protocol

All use cases run the Actor the same way. Put the input JSON in `input.json`, then:

1. Start the run:
   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~mumsnet-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json); DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```
2. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```bash
   while :; do
     STATUS=$(curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac; sleep 10
   done; echo "$STATUS"
   ```
3. Fetch the rows:
   ```bash
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```
4. If the status is not `SUCCEEDED`, read the run log at `https://api.apify.com/v2/actor-runs/$RUN_ID/log` (same header). Input errors say what to fix, for example "Add at least one search keyword."

Always set `maxItems`: without it the Actor returns every result, and you pay per row.

## Use case 1: Research what parents say about a topic

Use this for opinion, sentiment, or brand research ("what do Mumsnet users think of X").

1. Find relevant threads first with thread rows. They cost less than posts and show which threads have real discussion:
   ```json
   {"resultType": "threads", "threadsFindBy": "keywordSearch", "keywords": ["childminder", "nursery fees"], "minReplies": 10, "maxItems": 50}
   ```
2. Run the protocol. Rank threads by `replyCount` and read `title` and `openingMessage.text`.
3. Pick the threads that answer the question and get their posts with use case 2.
4. Summarise from post `text`, and cite thread `url`s.

To search only one board, add `"searchBoard": "AIBU?"` (a board name as Mumsnet shows it, or a board link).

## Use case 2: Get every reply of known threads

Use this when the user gives Mumsnet thread links, or after use case 1.

1. Build the input. `threadUrls` takes items as `{"url": ...}`:
   ```json
   {"resultType": "posts", "postsFindBy": "threadLinks", "threadUrls": [{"url": "https://www.mumsnet.com/talk/am_i_being_unreasonable/1234567-thread-title"}], "maxItems": 500}
   ```
2. Run the protocol. You get posts from all pages of each thread, in `position` order (1 is the opening post).
3. Use `isByOriginalPoster` to follow the thread starter's replies. Skip rows where `isRemovedByModerator` is true, because their text is not the author's.

## Use case 3: Browse a board

Use this to see current discussion on a board such as AIBU? or Chat.

1. Build the input:
   ```json
   {"resultType": "threads", "threadsFindBy": "board", "boards": ["AIBU?"], "boardSort": "newestThreads", "maxItems": 100}
   ```
   `boardSort: "latestReplies"` (default) gives threads with the most recent activity first; `newestThreads` gives the newest threads first.
2. Run the protocol. `rank` is the thread's place in the board list.
3. For post rows from a board, use `"resultType": "posts", "postsFindBy": "board"` with the same `boards` field.

## Use case 4: Monitor Mumsnet for new posts

Use this for brand monitoring or daily alerts on keywords, boards, or threads.

1. Build a posts input with a `watchName`. Each run of the same watch returns only posts that earlier runs of that watch did not return:
   ```json
   {"resultType": "posts", "postsFindBy": "keywordSearch", "keywords": ["Tesco baby club"], "watchName": "tesco-baby-club", "postedAfter": "2026-12-01", "maxItems": 200}
   ```
2. Run the protocol on each check, with the same input. An empty dataset means no new posts.
3. To start again from zero, send one run with `"restartWatch": true`.

Keep the first run small with `postedAfter`, because the first run of a watch returns all matching posts.

## Gotchas

- `resultType` is required. Fields for the result type or find method you did not pick are ignored, so set `postsFindBy` or `threadsFindBy` to match the fields you send.
- `watchName`, `restartWatch`, `postedAfter`, and `postedBefore` work only for post rows. Dates are `YYYY-MM-DD` in UTC.
- `minReplies` and `maxReplies` filter threads found by board or keyword search; they do not apply to thread links.
- Post `text` excludes quoted text; quoted words from earlier posts are in `quotes`. Join them only if the user wants the full visible post.
- Each keyword is a separate search, so a thread can appear once per keyword. Deduplicate on `threadId` (thread rows) or `postId` (post rows). The `input` field shows which keyword, board, or link found the row.
- The Actor reads only public Mumsnet Talk pages; no Mumsnet login is needed or possible.
