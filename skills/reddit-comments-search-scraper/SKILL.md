---
name: reddit-comments-search-scraper
description: "Searches public Reddit comments by keyword or phrase with the Apify Actor maximedupre~reddit-comments-search-scraper and returns comment text, author, score, links, and post context. Use when an agent needs Reddit comments that mention a brand, product, or competitor, wants pain points or feature requests from subreddits, or needs matching comments under one post, from one user, or in a date range."
---

# Reddit Comments Search Scraper

Run the Apify Actor `maximedupre~reddit-comments-search-scraper` with plain curl. It finds public Reddit comments that match keywords or phrases and saves one dataset item per comment. It does not return full threads, posts, profiles, or deleted comments.

Store page: [Reddit Comments Search Scraper](https://apify.com/maximedupre/reddit-comments-search-scraper?fpr=qn4m5w). Every input field: [input schema](https://apify.com/maximedupre/reddit-comments-search-scraper/input-schema?fpr=qn4m5w). Costs: [pricing](https://apify.com/maximedupre/reddit-comments-search-scraper/pricing?fpr=qn4m5w). API details: [API](https://apify.com/maximedupre/reddit-comments-search-scraper/api?fpr=qn4m5w).

## Run protocol

Every use case below uses these steps. The `APIFY_TOKEN` environment variable must hold an Apify API token ([get one in Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w)).

1. Write the input JSON to `input.json`.
2. Start the run:
   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~reddit-comments-search-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```
   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.
3. Poll every 10 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```sh
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
4. Fetch the comments:
   ```sh
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```
5. If the status is not `SUCCEEDED`, read `data.statusMessage` and the Gotchas section before you retry.

Main item fields: `commentId`, `commentUrl`, `text` (HTML), `createdAt`, `authorName`, `score`, `parentId`, `subredditName`, `postId`, `postUrl`, `postTitle`, `postCreatedAt`, `postScore`, `postCommentCount`, `searchQuery`. Some fields can be missing or `null` when Reddit does not show them.

## Use case 1: Monitor brand or competitor mentions

Find what people say about a product, brand, or competitor in recent comments.

1. Put each brand name or phrase in `queries`. Wrap exact phrases in quotes, for example `"\"notion ai\""`.
2. Set `subreddits` to the relevant communities, or to `[]` to search all of Reddit.
3. Set `maxDaysOld` to the monitoring interval, for example `1` for a daily check.
4. Run the protocol and group items by `searchQuery` to separate each brand.

```json
{
  "queries": ["notion", "\"obsidian app\""],
  "subreddits": [],
  "maxDaysOld": 1,
  "sort": "new",
  "maxComments": 100
}
```

## Use case 2: Research pain points and feature requests

Collect comments where users describe problems or ask for features in a niche.

1. Put complaint or request phrases in `queries`, for example `"I wish"`, `"switched from"`, `"is there a tool"`.
2. Put the niche communities in `subreddits`.
3. Use `sort: "top"` or `"relevance"` and a longer `maxDaysOld` (for example `90`) to get stronger signal.
4. Run the protocol. Strip HTML tags from `text` before analysis, and use `score` to rank comments.

```json
{
  "queries": ["\"I wish\"", "\"is there a tool\""],
  "subreddits": ["SaaS", "smallbusiness"],
  "maxDaysOld": 90,
  "sort": "top",
  "maxComments": 200
}
```

## Use case 3: Find matching comments under one post or from one user

1. For one post, set `postUrl` to the full reddit.com post link. Set `subreddits` to `[]` or to that post's community, because the subreddit filter still applies.
2. For one user, set `author` to the username without `u/`.
3. Set `maxDaysOld` to `0` so old comments are not dropped.
4. Run the protocol.

```json
{
  "queries": ["battery"],
  "subreddits": [],
  "postUrl": "https://www.reddit.com/r/iphone/comments/1abcdef/battery_life_thread/",
  "maxDaysOld": 0,
  "maxComments": 50
}
```

## Use case 4: Export comments from a fixed date range

1. Set `after` and `before` as `YYYY-MM-DD` (00:00 UTC bounds).
2. Set `maxDaysOld` to `0`, because its default of `1` would drop everything older than 24 hours.
3. Run the protocol.

```json
{
  "queries": ["tariffs"],
  "subreddits": ["economics"],
  "after": "2026-11-01",
  "before": "2026-12-01",
  "maxDaysOld": 0,
  "maxComments": 500
}
```

## Gotchas

- `maxDaysOld` defaults to `1`. Set it to `0` or a larger value for older comments, or the run returns only the last 24 hours.
- If you leave out `subreddits`, the Actor searches only `ChatGPT`. Send `[]` to search all of Reddit.
- `maxComments` empty or `0` saves every match. Each saved comment is charged, so set a limit for cost control; see [pricing](https://apify.com/maximedupre/reddit-comments-search-scraper/pricing?fpr=qn4m5w).
- If every search fails to finish (the log shows "Could not finish searching ..." for each query), the run ends `FAILED` with 0 items and no comment charges. Retry the run later.
- If only some searches fail, the run can still `SUCCEED` with partial results. Check that each query appears in `searchQuery` when completeness matters.
- A comment found by several queries is saved once, under the first `searchQuery` that matched.
- `text` and `postText` are HTML, not plain text.
