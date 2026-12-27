---
name: onlyfans-downloader
description: "Gets source-hosted media links, post text, dates, and like counts from public OnlyFans profiles, media sections, and post URLs through the Apify Actor maximedupre~onlyfans-downloader. Use when an agent needs OnlyFans video or photo links, the latest posts of a list of creators, a single post's media, the top posts by likes or in a date range, or locked-post details from a subscription-only profile."
---

# OnlyFans Downloader

This skill runs the Apify Actor [OnlyFans Downloader](https://apify.com/maximedupre/onlyfans-downloader?fpr=qn4m5w) with plain curl. The Actor reads only public OnlyFans pages. It returns source-hosted links and metadata in a dataset. It does not store media files, and it does not unlock paid or private media.

Every input field is on the [input schema tab](https://apify.com/maximedupre/onlyfans-downloader/input-schema?fpr=qn4m5w). Costs are on the [pricing tab](https://apify.com/maximedupre/onlyfans-downloader/pricing?fpr=qn4m5w). Other API options are on the [API tab](https://apify.com/maximedupre/onlyfans-downloader/api?fpr=qn4m5w).

## Run protocol

All use cases run the Actor the same way. The `APIFY_TOKEN` environment variable must hold an Apify API token.

1. Write the use case's input JSON to `input.json`.
2. Start the run and keep the run ID and dataset ID:

   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~onlyfans-downloader/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r '.data.id' run.json)
   DATASET_ID=$(jq -r '.data.defaultDatasetId' run.json)
   ```

3. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```sh
   while :; do
     STATUS=$(curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" \
       -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done
   echo "$STATUS"
   ```

4. Fetch the rows:

   ```sh
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

5. If the status is not `SUCCEEDED`, or `items.json` is `[]`, read `data.statusMessage` from the run and see [Gotchas](#gotchas) before you start a new run.

The run is done when `items.json` holds the rows, or you know from the status message why there are none.

## Rows

Each row has a `resultType`. Check it before you use a row, because the three row types carry different data:

- `media`: one media item, with `mediaUrl`, `mediaType`, `thumbnailUrl`, size, length, and post details.
- `textPost`: a post with text and no media. It comes only from a post URL. Its media fields are `null`.
- `lockedPost`: a post whose media only paying subscribers can see. It comes only when `includeLockedPosts` is `true`. Its media fields are `null`, and `lockedMedia` lists the media kind and count when OnlyFans shows them.

All rows share creator fields (`profileUsername`, `profileUrl`, ...) and post fields (`postId`, `postUrl`, `postText`, `publishedAt`, `likesCount`, `isPinned`). Read [references/output-fields.md](references/output-fields.md) only when you need a field that this list does not name.

## Use cases

### 1. Get media links from a creator profile or media section

Use this when the user wants a creator's videos or photos.

1. Put each username, `@handle`, profile URL, or media-section URL (such as `https://onlyfans.com/oftv/videos`) in its own `targets` entry.
2. Set `downloadMode` to `videos`, `photos`, `media` (all media kinds, audio included), or `post_media` (media from posts). A media-section URL uses the section in its URL instead.
3. Set `maxMediaPerTarget` to the number of rows the user wants per target. Leave it out or use `0` for all rows.
4. Run the [run protocol](#run-protocol). Return `mediaUrl`, `mediaType`, `postUrl`, and `publishedAt` for each `media` row.

```json
{
  "targets": ["https://onlyfans.com/oftv/videos"],
  "downloadMode": "videos",
  "sortOrder": "publish_date_desc",
  "maxMediaPerTarget": 5
}
```

### 2. Get the latest posts of a list of creators

Use this to monitor many creators in one run, such as a daily check of the newest posts.

1. Put up to 100 usernames in `targets`, one per entry.
2. Set `sortOrder` to `publish_date_desc` and `maxMediaPerTarget` to N. Latest-first runs include pinned posts first, so a small limit can be filled by older pinned posts. The limit counts every saved row per target, so each creator gives at most N rows.
3. Set `includeLockedPosts` to `true` when some creators are subscription-only. Without it, those creators give no rows.
4. Run the [run protocol](#run-protocol). Group rows by `profileUsername`.

```json
{
  "targets": ["oftv", "lifeover40"],
  "downloadMode": "media",
  "sortOrder": "publish_date_desc",
  "includeLockedPosts": true,
  "maxMediaPerTarget": 10
}
```

`maxMediaPerTarget` counts rows, not posts. A post with 3 videos gives 3 `media` rows. To count posts, group rows by `postId`.

### 3. Catalog the posts of a subscription-only profile

Use this when the user wants the post list, dates, and like counts of a paid profile. The Actor cannot get its media links.

1. Put the profile in `targets` and set `includeLockedPosts` to `true`.
2. Set `downloadMode` to `media`, so that no locked post is dropped by its media kind.
3. Run the [run protocol](#run-protocol).
4. For each `lockedPost` row, report `postUrl`, `publishedAt`, `likesCount`, `isPinned`, and `lockedMedia`. Tell the user that these rows have no media link.

```json
{
  "targets": ["lifeover40"],
  "downloadMode": "media",
  "sortOrder": "publish_date_desc",
  "includeLockedPosts": true,
  "maxMediaPerTarget": 20
}
```

`lockedMedia` is `[]` when OnlyFans does not show the media kind and count. Report it as "unknown", not as "no media". `postText` is often `null` on a locked post.

### 4. Get the media or text of one post

1. Put the post URL (such as `https://onlyfans.com/442261506/lifeover40`) in `targets`.
2. Set `downloadMode` to `media`. Choose `textFormat`: `plain` (the default) removes HTML tags and collapses whitespace; `markdown` keeps links, emphasis, and line breaks; `html` preserves the source HTML. Plain text and Markdown decode HTML entities once: `&hellip;` becomes `…`, while a literal encoded `&amp;hellip;` becomes `&hellip;`.
3. Run the [run protocol](#run-protocol). A post with media gives `media` rows. A post with only text gives one `textPost` row. Return `postText` along with the post and media links.

```json
{
  "targets": ["https://onlyfans.com/442261506/lifeover40"],
  "downloadMode": "media",
  "textFormat": "markdown"
}
```

### 5. Find top posts by likes or in a date range

1. Put each creator profile or media-section URL in `targets`. Set `sortOrder` to `favorites_count_desc` for most liked posts. Other choices are `publish_date_desc` (latest), `publish_date_asc` (oldest), `favorites_count_asc` (least liked), `tips_summ_desc` (highest tips), `tips_summ_asc` (lowest tips), `reactions_count_desc` (most reactions), or `reactions_count_asc` (fewest reactions).
2. For a date range, set `dateFrom` and `dateTo` as `YYYY-MM-DD`; both bounds are inclusive in UTC. Use a date, like, or reaction order with a range, because a tips order with either date bound is rejected.
3. Run the [run protocol](#run-protocol). Sort the rows by `likesCount` again if you combine many targets.

```json
{
  "targets": ["oftv"],
  "downloadMode": "media",
  "sortOrder": "favorites_count_desc",
  "dateFrom": "2025-01-01",
  "dateTo": "2025-12-31",
  "maxMediaPerTarget": 10
}
```

## Gotchas

- **No rows from a paid profile.** A subscription-only profile gives 0 rows unless `includeLockedPosts` is `true`. The status message says so. This is expected: the Actor never bypasses a paywall.
- **Links expire.** `mediaUrl` and `thumbnailUrl` are source-hosted. Check `mediaUrlExpiresAt` and use the links soon. To refresh them, run the Actor again.
- **Skipped targets do not fail the run.** A joined link, a signed-in account page, or a missing creator is skipped and named in the log. Put each value in its own `targets` entry.
- **The default `downloadMode` is `videos`.** Leave it out and you get only videos. Set `media` for all media kinds.
- **Cost.** You pay a run start charge and one charge for each saved row (media, text-only post, or locked post). A target that saves no rows costs nothing more. Set `maxMediaPerTarget` to keep a test run small. See the [pricing tab](https://apify.com/maximedupre/onlyfans-downloader/pricing?fpr=qn4m5w) for prices.
