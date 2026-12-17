---
name: instagram-comments-export
description: "Exports public comments and replies from Instagram posts, Reels, and profiles with text, date, likes, and commenter details, or only the comment count of each post, through the Apify Actor maximedupre~instagram-comments-export. Use when an agent must collect Instagram comments for a giveaway winner pick, audience feedback or sentiment review, keyword or verified-account comment filtering, comment likers, or comment counts across a profile's latest posts."
---

# Instagram Comments Export

Runs the Apify Actor [Instagram Comments Scraper](https://apify.com/maximedupre/instagram-comments-export?fpr=qn4m5w) with plain `curl`. It reads public posts only.

Each field is described on the [input schema tab](https://apify.com/maximedupre/instagram-comments-export/input-schema?fpr=qn4m5w). Costs are on the [pricing tab](https://apify.com/maximedupre/instagram-comments-export/pricing?fpr=qn4m5w): the Actor charges per saved comment row, per saved liker account, and per post row, plus a small start fee. Other API clients are on the [API tab](https://apify.com/maximedupre/instagram-comments-export/api?fpr=qn4m5w).

## Run protocol

Every use case below uses these three steps. `APIFY_TOKEN` must be set in the environment; get a token from [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the input to `input.json`, then start the run:
   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~instagram-comments-export/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json)
   ```
2. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. A large post can take many minutes; keep polling.
   ```sh
   while :; do
     curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN" > run.json
     STATUS=$(jq -r .data.status run.json)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done
   ```
3. Fetch the rows. Fetch them also after `FAILED`, `ABORTED`, or `TIMED-OUT`, because rows saved before the stop are kept.
   ```sh
   DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

`resultType` and `findBy` are required. `findBy` picks which source field is read: `postLinks` reads `postUrls` (objects like `{"url": "..."}`), `postShortcodes` reads `postShortcodes` (plain strings), and `profileLinks` reads `profileUrls` with `postsPerProfile` newest posts each. Values for the other sources are ignored.

## Output rows

- With `resultType: "comments"`, each row has `type: "comment"`, `id`, `text`, `postedAt` (UTC), `likeCount`, `replyCount`, `owner` (`username`, `id`, `fullName`, `isVerified`, `isPrivate`, `profilePicUrl`), `postUrl`, `postOwnerUsername`, `postCaption`, and `rank`. A reply has `parentCommentId`; a top-level comment has none. `likers` is present only when `includeLikers` is on.
- With `resultType: "postCommentCounts"`, each row has `type: "post"`, `postUrl`, `postOwnerUsername`, `postCaption`, and `commentCount`.

## Use case 1: Pick giveaway winners from a post

1. Run with all limits empty so every reachable comment and reply is saved. Add `keywords` when entrants must include a tag or word.
   ```json
   {"resultType": "comments", "findBy": "postLinks",
    "postUrls": [{"url": "https://www.instagram.com/p/DfPQchkG1tg/"}],
    "keywords": ["@"]}
   ```
2. Run [scripts/pick_winners.py](scripts/pick_winners.py) (run it, do not read it) to keep one entry per username, drop the post owner, and draw winners:
   ```sh
   python3 scripts/pick_winners.py items.json --winners 3 --seed 2026
   ```
   It prints JSON with `entrants` and `winners`. Report the seed so the draw can be repeated.

## Use case 2: Review audience feedback on posts or Reels

1. Pick `sort: "top"` for the comments people engage with most, or `"newest"` with `postedAfter` set to a launch date (such as `"2026-11-01"` or `"7 days"`).
2. Set `maxCommentsPerPost` to cap cost on viral posts. Drop spam with `excludeKeywords`.
   ```json
   {"resultType": "comments", "findBy": "postShortcodes",
    "postShortcodes": ["DfPQchkG1tg"], "sort": "top",
    "maxCommentsPerPost": 500, "minLikes": 1,
    "excludeKeywords": ["follow me", "check my page"]}
   ```
3. Group `text` by theme. Use `likeCount` to weight how much each theme matters.

## Use case 3: Find comments from verified or notable accounts

1. Set `verifiedOnly: true`, or `sort: "verifiedFirst"` with a low `maxCommentsPerPost` to see verified accounts first without dropping the rest.
   ```json
   {"resultType": "comments", "findBy": "profileLinks",
    "profileUrls": [{"url": "https://www.instagram.com/instagram/"}],
    "postsPerProfile": 5, "verifiedOnly": true}
   ```
2. List `owner.username`, `owner.fullName`, `text`, and `postUrl` for each row.

## Use case 4: See who liked specific comments

1. Set `includeLikers: true` and `maxLikersPerComment` (0 means all likers). Each saved liker is charged, so pair it with `minLikes` or `maxCommentsPerPost` to keep the run small.
   ```json
   {"resultType": "comments", "findBy": "postLinks",
    "postUrls": [{"url": "https://www.instagram.com/reel/DfPQchkG1tg/"}],
    "maxCommentsPerPost": 50, "minLikes": 10,
    "includeLikers": true, "maxLikersPerComment": 100}
   ```
2. Read `likers[].username` on each row.

## Use case 5: Compare comment counts across a profile's posts

1. Use `postCommentCounts`; it saves one cheap row per post and reads no comments.
   ```json
   {"resultType": "postCommentCounts", "findBy": "profileLinks",
    "profileUrls": [{"url": "https://www.instagram.com/instagram/"}],
    "postsPerProfile": 20}
   ```
2. Sort the rows by `commentCount` to find the posts that drew the most comments, then run Use case 2 on those posts.

## Gotchas

- Filters (`minLikes`, `keywords`, `excludeKeywords`, `postedAfter`, `verifiedOnly`) also apply to replies, and `maxItems` and `maxCommentsPerPost` count only rows that pass the filters. Skipped comments are not charged.
- `maxCommentsPerPost` counts comment and reply rows together, so a low cap can fill up with replies of the first comments.
- `carouselSlide` works only with `postLinks` or `postShortcodes`.
- `replyCount` can be higher than the replies Instagram lets anyone see, so a few replies can be missing from the rows.
- A comment with only a GIF, sticker, or photo has no `text`; it has `gifUrl`, which stops working at `gifUrlExpiresAt`.
- A private post, or a profile with no public posts, is skipped with a log warning, and the run continues. Zero rows for a link usually means this.
- Set `maxItems` to 0 or leave it out for no run limit; the Console prefill of 20 does not apply to API runs.
