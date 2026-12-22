---
name: facebook-user-posts-scraper
description: "Collects public Facebook posts from profiles, Pages, and known post URLs with text, dates, engagement counts, reactions, media, links, transcripts, and optional comments via the Apify API. Use when monitoring a Facebook Page or profile, pulling posts in a date range, enriching Facebook post links with engagement, or sampling public comments."
---

# Facebook User Posts Scraper

Runs the Apify Actor `maximedupre~facebook-user-posts-scraper` with plain curl. Each dataset item is one public Facebook post. Every input field is described on the [input schema tab](https://apify.com/maximedupre/facebook-user-posts-scraper/input-schema?fpr=qn4m5w); costs are on the [pricing tab](https://apify.com/maximedupre/facebook-user-posts-scraper/pricing?fpr=qn4m5w); the [API tab](https://apify.com/maximedupre/facebook-user-posts-scraper/api?fpr=qn4m5w) lists other endpoints. Store page: [Facebook User Posts Scraper](https://apify.com/maximedupre/facebook-user-posts-scraper?fpr=qn4m5w).

## Run protocol

Every use case below uses these three steps with its own input body. `APIFY_TOKEN` must be set in the environment; get one in [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Start the run and keep `data.id` and `data.defaultDatasetId`:

   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~facebook-user-posts-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```

2. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```sh
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. On `SUCCEEDED`, fetch the posts:

   ```sh
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   On any other status, report the status and stop; the run log is at `https://api.apify.com/v2/actor-runs/<runId>/log`.

## Use case 1: Monitor the latest posts of a Page or profile

For brand monitoring, competitor tracking, or a news feed of what a Page published recently.

1. Collect the targets: handles, `@handles`, profile or Page URLs, or numeric IDs.
2. Pick `maxPostsPerTarget`: the number of newest posts to keep per target. Always set it; 0 or empty returns every available post, which costs more.
3. Run with this input:

   ```json
   {
     "findPostsBy": "timeline",
     "targets": ["NASA", "https://www.facebook.com/SpaceX"],
     "maxPostsPerTarget": 10
   }
   ```

4. Group rows by `matchedInput` (the target that found each post) and report `createdAt`, `text`, `postUrl`, and `engagement`.

## Use case 2: Collect posts from a date range

For campaign reports, historical archives, or "what did this Page post in March".

1. Convert the range to `startDate` and `endDate` as `YYYY-MM-DD`; both are inclusive.
2. Set `maxPostsPerTarget` to 0 to read the whole timeline down to the range, or to a cap that bounds cost.
3. Run with this input:

   ```json
   {
     "findPostsBy": "timeline",
     "targets": ["NASA"],
     "startDate": "2026-03-01",
     "endDate": "2026-03-31",
     "maxPostsPerTarget": 0
   }
   ```

4. Sort rows by `createdAt` and summarize counts and engagement per target.

## Use case 3: Enrich known post URLs

For a list of Facebook post, reel, photo, or video links that needs text, author, dates, and engagement numbers.

1. Put the full public URLs in `postUrls` as objects with a `url` key.
2. Run with this input; `targets`, limits, and dates are ignored in this mode:

   ```json
   {
     "findPostsBy": "postUrls",
     "postUrls": [
       { "url": "https://www.facebook.com/NASA/posts/pfbid0aFzgcT4uKpBQpXPFVM5EuU9VTWiwFfvvHBABr1Tubs3uu6xcj94SK6EsJTFUHyFal" }
     ]
   }
   ```

3. Match rows to inputs by `matchedInput`. A URL with no row was private, deleted, unsupported, or a duplicate; report it as unavailable.

## Use case 4: Sample public comments for sentiment or feedback

For audience reaction to a post or a Page's recent posts.

1. Use the input of use case 1 or 3 and add `"includeComments": true` and `maxCommentsPerPost` (default 5; 0 means all available).

   ```json
   {
     "findPostsBy": "timeline",
     "targets": ["NASA"],
     "maxPostsPerTarget": 5,
     "includeComments": true,
     "maxCommentsPerPost": 50
   }
   ```

2. Read `comments[].text`, `comments[].author.name`, and `comments[].createdAt` from each row. Treat them as a sample: Facebook exposes only some comments, so the count can be below `engagement.commentCount`.

## Output

Rows omit fields Facebook does not show, so check that a field exists before using it. Main fields: `matchedInput`, `postId`, `postUrl`, `postType`, `text`, `transcript` (videos and reels, when available), `createdAt`, `profile` and `author` (`id`, `name`, `url`, `pictureUrl`), `engagement` (`commentCount`, `reactionCount`, `shareCount`, `viewCount`), `reactions` per type, `media[]` (`type`, `url`, `thumbnailUrl`, `width`, `height`), `attachments[]`, `externalLinks`, `textReferences`, `comments[]`.

## Gotchas

- Only public content is reachable: private, friends-only, login-only, group, and Marketplace content yields no row rather than an error. A run can succeed with fewer rows than requested.
- `maxPostsPerTarget` is a maximum, and `startDate`/`endDate` filter posts after they are found, so a narrow range on a busy Page can still read many posts.
- `media` is meant for the photos and videos in the post. If a `media` item's `url` equals `profile.pictureUrl` or `author.pictureUrl`, it is the poster's avatar, not post content; drop it before counting or downloading images.
- Media URLs on `fbcdn.net` are signed and expire after some days; download files soon after the run instead of storing the links as permanent.
- Each saved post is billed, plus a small charge per post when comments are added; skipped posts are free. Check the [pricing tab](https://apify.com/maximedupre/facebook-user-posts-scraper/pricing?fpr=qn4m5w) before large or unlimited runs.
