---
name: instagram-reels-comments-scraper
description: "Scrapes public Instagram post and Reel comments, replies, commenter profiles, comment likers, and post comment counts without login via the Apify API. Use when collecting Instagram comments by URL, shortcode, media ID, or username, filtering comments by date, likes, verified status, or keywords, auditing comment threads, or benchmarking post comment counts."
---

# Instagram Comments Scraper

Run the [Instagram Comments Scraper](https://apify.com/maximedupre/instagram-reels-comments-scraper?fpr=qn4m5w) Apify Actor (`maximedupre~instagram-reels-comments-scraper`) to extract public Instagram post and Reel comments or post comment counts with no Instagram login.

Read [references/output-fields.md](references/output-fields.md) when mapping, filtering, or validating returned dataset JSON fields. See the [input schema](https://apify.com/maximedupre/instagram-reels-comments-scraper/input-schema?fpr=qn4m5w) for every field constraint, [pricing](https://apify.com/maximedupre/instagram-reels-comments-scraper/pricing?fpr=qn4m5w) for pay-per-event rates, and the [API tab](https://apify.com/maximedupre/instagram-reels-comments-scraper/api?fpr=qn4m5w) for endpoint details.

## Run protocol

Require `APIFY_TOKEN` in the environment. Every input requires `resultType` (`"comments"` or `"postCommentCounts"`) and `discoveryMethod` (`"links"`, `"shortcodes"`, `"mediaIds"`, or `"usernames"`), plus the matching target field.

1. Start the run:
   ```bash
   RUN_JSON=$(curl -sS -X POST \
     "https://api.apify.com/v2/acts/maximedupre~instagram-reels-comments-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d '<INPUT_JSON>')
   RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
   DATASET_ID=$(echo "$RUN_JSON" | jq -r '.data.defaultDatasetId')
   ```
2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):
   ```bash
   while true; do
     STATUS=$(curl -sS \
       "https://api.apify.com/v2/actor-runs/$RUN_ID" \
       -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
     case "$STATUS" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 3
   done
   ```
3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:
   ```bash
   curl -sS \
     "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

## Use case 1: Extract comments from specific posts or Reels

Use when you have public Instagram post or Reel URLs, shortcodes, or media IDs and want top-level comments with commenter profiles and post context.

1. Choose `discoveryMethod`: `"links"` (with `reels`), `"shortcodes"` (with `shortcodes`), or `"mediaIds"` (with `mediaIds`).
2. Set `maxComments` per post (`0` or omitted collects all available comments). To override `maxComments` for one URL in `reels`, add `userData.maxComments` on that item.
3. Run the Actor using the Run protocol with an input such as:
   ```json
   {
     "resultType": "comments",
     "discoveryMethod": "links",
     "maxComments": 50,
     "commentOrder": "newest",
     "reels": [
       { "url": "https://www.instagram.com/reel/DRU4smMj0cu/" },
       {
         "url": "https://www.instagram.com/p/DhTRtX9l3oU/",
         "userData": { "maxComments": 100 }
       }
     ]
   }
   ```
4. Read `text`, `likeCount`, `replyCount`, `commenter`, and `reel` from the returned JSON array.

## Use case 2: Collect full discussion threads with replies

Use when you need the nested public replies under top-level comments to analyze conversations or brand responses.

1. Set `includeReplies` to `true` and cap per-comment volume with `maxRepliesPerComment` (default `10`; `0` collects all available replies).
2. Run the Actor using the Run protocol:
   ```json
   {
     "resultType": "comments",
     "discoveryMethod": "shortcodes",
     "shortcodes": ["DhTRtX9l3oU"],
     "maxComments": 25,
     "includeReplies": true,
     "maxRepliesPerComment": 20
   }
   ```
3. Read each comment's nested `replies` array (each reply includes `commentId`, `text`, `createdAt`, `likeCount`, and `commenter`).

## Use case 3: Filter high-signal comments by date, engagement, verified status, or keywords

Use when you want to narrow large comment sections to recent, high-engagement, verified, or topic-specific feedback before paying for every comment.

1. Combine any of `commentsSince` (`YYYY-MM-DD`, UTC), `minLikes`, `verifiedOnly`, `includeKeywords` (matches at least one), and `excludeKeywords` (drops if any match).
2. Set `commentOrder` to `"newest"` or `"popular"`.
3. Run the Actor using the Run protocol:
   ```json
   {
     "resultType": "comments",
     "discoveryMethod": "links",
     "reels": [{ "url": "https://www.instagram.com/reel/DRU4smMj0cu/" }],
     "maxComments": 100,
     "commentOrder": "popular",
     "commentsSince": "2026-01-01",
     "minLikes": 5,
     "verifiedOnly": false,
     "includeKeywords": ["price", "shipping"],
     "excludeKeywords": ["spam", "bot"]
   }
   ```
4. Inspect the filtered `comment` rows in the dataset.

## Use case 4: Audit comments across a public profile's posts and Reels

Use when you have one or more public Instagram usernames and want comments across their available public posts and Reels without collecting post URLs first.

1. Set `discoveryMethod` to `"usernames"` and list public handles in `usernames`.
2. Set `maxComments` to bound how many comments are saved per post or Reel.
3. Run the Actor using the Run protocol:
   ```json
   {
     "resultType": "comments",
     "discoveryMethod": "usernames",
     "usernames": ["wendys"],
     "maxComments": 20,
     "commentsSince": "2026-12-01"
   }
   ```
4. Group returned rows by `reel.id` or `reelUrl` to review feedback per post.

## Use case 5: Identify engaged audiences from comment likers

Use when you want to see which public accounts liked specific top-level comments.

1. Set `includeCommentLikers` to `true` and set `maxLikersPerComment` (default `10`; `0` collects all available likers, capped by Instagram near 500 per comment).
2. Run the Actor using the Run protocol:
   ```json
   {
     "resultType": "comments",
     "discoveryMethod": "mediaIds",
     "mediaIds": ["4058665574087490068"],
     "maxComments": 10,
     "minLikes": 5,
     "includeCommentLikers": true,
     "maxLikersPerComment": 50
   }
   ```
3. Read the `likers` array inside each comment row for `username`, `accountId`, `displayName`, `isVerified`, and `isPrivate`.

## Use case 6: Benchmark post comment counts without scraping comments

Use when you want to measure total comment volume across many posts or Reels at lower cost before deciding which posts to scrape in depth.

1. Set `resultType` to `"postCommentCounts"`. Comment filters, `maxComments`, replies, and likers options are ignored in this mode.
2. Supply targets via any `discoveryMethod` (`"links"`, `"shortcodes"`, `"mediaIds"`, or `"usernames"`).
3. Run the Actor using the Run protocol:
   ```json
   {
     "resultType": "postCommentCounts",
     "discoveryMethod": "links",
     "reels": [
       { "url": "https://www.instagram.com/reel/DRU4smMj0cu/" },
       { "url": "https://www.instagram.com/p/DhTRtX9l3oU/" }
     ]
   }
   ```
4. Read `reportedCommentCount` and `reel` metadata (`likeCount`, `repostCount`, `caption`, `owner`) from each `postCommentCount` row.

## Gotchas

- **Only the active `discoveryMethod` field is read**: supplying `reels` when `discoveryMethod` is `"shortcodes"` silently ignores `reels`. Match the target array to `discoveryMethod`.
- **`popular` order is not sorted by likes**: Instagram's `popular` ranking does not guarantee descending `likeCount`. Sort client-side by `likeCount` when exact ranking matters.
- **Extra charges for replies and likers**: `includeReplies` and `includeCommentLikers` incur per-item charges. Keep `includeReplies` off if you only need `replyCount`, which is included on every comment row at no extra charge.
- **`reportedCommentCount` vs. saved rows**: `reportedCommentCount` can be higher than the number of saved rows because Instagram's total includes replies and unavailable comments.
- **Expiring media URLs**: `commenter.profileImageUrl`, `likers[].profileImageUrl`, and `media[].url` expire at their corresponding `*ExpiresAt` timestamp; download assets promptly if you need to keep them.
- **Private or deleted targets**: private, deleted, or unavailable posts produce 0 rows and a warning in the run log rather than failing the whole run.
