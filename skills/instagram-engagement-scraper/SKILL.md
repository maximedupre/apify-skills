---
name: instagram-engagement-scraper
description: "Scrape public Instagram profiles, engagement rates, posts, Reels, comments, replies, and likers via Apify. Use when benchmarking influencer engagement, discovering and filtering creators from follower or following lists, auditing recent posts or Reels, analyzing post comments and replies, or collecting post likers."
---

# Instagram Engagement Scraper

Collect structured public Instagram data using the [Instagram Engagement Scraper](https://apify.com/maximedupre/instagram-engagement-scraper?fpr=qn4m5w) Actor (`maximedupre~instagram-engagement-scraper`) without Instagram login or cookies.

- Full input schema: [Input schema](https://apify.com/maximedupre/instagram-engagement-scraper/input-schema?fpr=qn4m5w)
- Pay-per-event pricing: [Pricing](https://apify.com/maximedupre/instagram-engagement-scraper/pricing?fpr=qn4m5w)
- API reference: [API](https://apify.com/maximedupre/instagram-engagement-scraper/api?fpr=qn4m5w)

## Run Protocol

Run the Actor over HTTP with `curl` and the `APIFY_TOKEN` environment variable.

1. Start the run with a JSON input body:

```bash
RUN_JSON=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~instagram-engagement-scraper/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>')

RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_JSON" | jq -r '.data.defaultDatasetId')
```

2. Poll the run until `data.status` reaches a terminal state (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
curl -sS \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use Cases

### 1. Benchmark Creator Engagement Rates

Evaluate a shortlist of public Instagram accounts for influencer vetting or competitor benchmarking.

1. Collect the target public usernames or profile URLs in `usernames`.
2. Set `resultType` to `"profiles"` and `profileSource` to `"direct"`.
3. Set `sampleDepth` (default `12`) to control how many recent feed posts and Reels are sampled per profile, and set `excludePinnedPosts` to `true` if pinned posts would skew recent averages.
4. Start the run using the Run Protocol and inspect `engagement.engagementRate`, `feedEngagement.per1000Followers`, `reelsEngagement.per1000Followers`, and `activityRecency.daysSinceLastPost`.

Example input:

```json
{
  "resultType": "profiles",
  "profileSource": "direct",
  "usernames": ["instagram", "https://www.instagram.com/natgeo/"],
  "sampleDepth": 12,
  "excludePinnedPosts": true,
  "maxItems": 20
}
```

### 2. Discover and Filter Creators from a Seed Account

Find qualified creators or leads from the followers or following list of a niche seed account.

1. Put one or more seed accounts in `usernames`, set `resultType` to `"profiles"`, and set `profileSource` to `"followers"` or `"following"`.
2. Add qualification filters such as `minFollowers`, `maxFollowers`, `minEngagementRate` (string percentage), `accountTypes`, `contactInfoFilter`, `maxDaysSinceLastPost`, or `profileKeywords`. Read [references/output-and-filters.md](references/output-and-filters.md) when you need the complete list of profile filter options or output fields.
3. Set `maxItems` to cap the number of returned profiles and control run cost.
4. Start the run using the Run Protocol and review `publicEmail`, `externalUrl`, `engagement.engagementRate`, and `seedUsername` on each returned profile row.

Example input:

```json
{
  "resultType": "profiles",
  "profileSource": "following",
  "usernames": ["natgeo"],
  "minFollowers": 10000,
  "maxFollowers": 250000,
  "minEngagementRate": "2.0",
  "accountTypes": ["creator", "business"],
  "contactInfoFilter": "has_any_contact",
  "maxDaysSinceLastPost": 30,
  "maxItems": 25
}
```

### 3. Audit Recent Posts or Reels

Collect recent public posts or Reels from one or more accounts to analyze formats, captions, hashtags, and performance.

1. Set `resultType` to `"posts"` for feed posts or `"reels"` for Reels, and list the target accounts in `usernames`.
2. Optionally narrow the window with `publishedAfter` (ISO date like `"2026-01-01"` or relative window like `"30 days"`), and cap volume with `maxItemsPerProfile` and `maxItems`.
3. For `"posts"`, set `excludePinnedPosts` to `true` when you only want chronologically recent posts.
4. Start the run using the Run Protocol and inspect `likesCount`, `commentsCount`, `playCount`, `hashtags`, `mediaType`, and `publishedAt`.

Example input:

```json
{
  "resultType": "reels",
  "usernames": ["instagram"],
  "publishedAfter": "30 days",
  "maxItemsPerProfile": 15,
  "maxItems": 30
}
```

### 4. Analyze Audience Comments and Replies

Gather top-level comments and optional nested replies from specific posts or Reels for sentiment analysis or FAQ mining.

1. Set `resultType` to `"comments"` and provide public post or Reel URLs or shortcodes in `postUrlsOrShortcodes`.
2. Set `includeReplies` to `true` if you need threaded replies, and set `maxRepliesPerComment` (default `10`; `0` collects all available replies).
3. Optionally filter by `publishedAfter` and cap total rows with `maxItems`.
4. Start the run using the Run Protocol and inspect `text`, `likesCount`, `repliesCount`, `author.username`, and nested `replies`.

Example input:

```json
{
  "resultType": "comments",
  "postUrlsOrShortcodes": ["https://www.instagram.com/p/Dg8iFVLGEyq/"],
  "includeReplies": true,
  "maxRepliesPerComment": 5,
  "maxItems": 100
}
```

### 5. Collect Post or Reel Likers

Retrieve the list of accounts that liked a specific public post or Reel for audience overlap or outreach research.

1. Set `resultType` to `"likers"` and provide one or more public post or Reel URLs or shortcodes in `postUrlsOrShortcodes`.
2. Set `maxItems` to bound the number of liker rows returned.
3. Start the run using the Run Protocol and inspect `username`, `fullName`, `profileUrl`, `isVerified`, and `isPrivate` on each row.

Example input:

```json
{
  "resultType": "likers",
  "postUrlsOrShortcodes": ["Dg8iFVLGEyq"],
  "maxItems": 100
}
```

Read [references/output-and-filters.md](references/output-and-filters.md) when you need the exact field names for profile, post, Reel, comment, or liker output rows.

## Gotchas

- **One result type per run**: `resultType` is required and determines the dataset row shape. Fields belonging to other result types are silently ignored.
- **Target field depends on `resultType`**: Use `usernames` for `profiles`, `posts`, and `reels`; use `postUrlsOrShortcodes` for `comments` and `likers`.
- **`minEngagementRate` is a string**: Pass `"2.5"` rather than `2.5` because the input schema validates it as a decimal string.
- **Set `maxItems` to control cost**: Leaving `maxItems` empty or `0` collects until the source is exhausted, which can run long and incur higher pay-per-event charges.
- **Optional Reel play metrics**: `reelsEngagement.per1000Views` and `engagement.medianReelViews` are omitted when sampled Reels have no public play count; use `reelsEngagement.per1000Followers` as the fallback metric.
- **Public data only**: Private, deleted, or non-public profiles and posts are skipped and produce no rows.
