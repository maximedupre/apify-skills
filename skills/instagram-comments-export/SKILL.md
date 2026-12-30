---
name: instagram-comments-export
description: "Exports public comments and replies from Instagram posts, Reels, and profiles with text, date, likes, and commenter details, or only the comment count of each post, through the Apify Actor maximedupre~instagram-comments-export. Use when an agent must collect Instagram comments for a giveaway winner pick, audience feedback or sentiment review, keyword or verified-account comment filtering, comment likers, comment counts across profile posts, or monitoring comment edits and engagement across runs."
---

# Instagram Comments Export

Runs the Apify Actor [Instagram Comments Scraper](https://apify.com/maximedupre/instagram-comments-export?fpr=qn4m5w) with plain `curl`. It reads public posts only.

Each field is described on the [input schema tab](https://apify.com/maximedupre/instagram-comments-export/input-schema?fpr=qn4m5w). Costs are on the [pricing tab](https://apify.com/maximedupre/instagram-comments-export/pricing?fpr=qn4m5w): the Actor charges for saved comments or replies, an additional Reply charge for each nested reply, saved liker accounts, and post count rows, plus a start fee. Other API clients are on the [API tab](https://apify.com/maximedupre/instagram-comments-export/api?fpr=qn4m5w).

## Run protocol

Every use case below uses these three steps. `APIFY_TOKEN` must be set in the environment; get a token from [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the input to `input.json`, then start the run:
   ```sh
   curl -fsS -X POST "https://api.apify.com/v2/acts/maximedupre~instagram-comments-export/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json || exit 1
   RUN_ID=$(jq -er .data.id run.json) || exit 1
   ```
2. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. A large post can take many minutes; keep polling.
   ```sh
   while :; do
     curl -fsS "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN" > run.json || exit 1
     STATUS=$(jq -er .data.status run.json) || exit 1
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done
   ```
3. Fetch the rows. Fetch them also after `FAILED`, `ABORTED`, or `TIMED-OUT`, because rows saved before the stop are kept.
   ```sh
   DATASET_ID=$(jq -er .data.defaultDatasetId run.json) || exit 1
   curl -fsS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json || exit 1
   ```

`resultType` and `findBy` are required. Only the source field selected by `findBy` is read:

| `findBy` | Input values |
| --- | --- |
| `postLinks` | `postUrls`: objects such as `{"url":"https://www.instagram.com/p/SHORTCODE/"}`, including share links |
| `postShortcodes` | `postShortcodes`: post IDs or shortcodes as strings |
| `profileLinks` | `profileUrls`: profile link objects |
| `profileUsernames` | `profileUsernames`: exact usernames without `@`, links, or surrounding spaces |

For either profile choice, `profilePostSelection` selects `latest` (default) or `profileGrid`. The latter follows profile grid order, which can differ from newest first. `postsPerProfile` selects how many posts to read in that order; it defaults to 3. Instagram may return fewer latest posts than requested. Each run uses the selected workflow.

## Output rows

- With `resultType: "comments"`, each row represents a top-level comment with `type: "comment"`, `id`, `postedAt` (UTC), `likeCount`, `owner.username`, and `postUrl`. Source fields such as `text`, `replyCount`, commenter details, post ownership/caption, and `rank` appear when available. With `includeReplies: true`, replies are nested in `replies`; each has its own fields and `parentCommentId`, and omits `type`. With `includeLikers: true`, `likers` lists accounts on comments and collected replies.
- With `resultType: "postCommentCounts"`, each row has `type: "post"`, `postUrl`, and `commentCount`, with source fields such as `postId`, ownership/caption, comment availability flags, and profile-selection rank when available. This mode saves post rows rather than comment text.

## Use case 1: Pick giveaway winners from a post

1. Enable replies and set their limit to 0 to include all available replies. Omitted or zero run/per-post limits allow all available matching parent comments. Add `keywords` when entrants must include a tag or word.
   ```json
   {"resultType": "comments", "findBy": "postLinks",
    "postUrls": [{"url": "https://www.instagram.com/p/DfPQchkG1tg/"}],
    "keywords": ["@"], "includeReplies": true, "maxRepliesPerComment": 0}
   ```
2. When replies count as entries, flatten parent comments and their nested replies into the helper's comment-entry format. Run the bundled [giveaway helper](scripts/pick_winners.py), using its path within this skill, to keep one entry per username, exclude the post owner when `postOwnerUsername` is available, and draw winners:
   ```sh
   jq '[.[] | select(.type == "comment") | ., (.replies[]? | . + {type: "comment"})]' items.json > entrants.json
   python3 /path/to/instagram-comments-export/scripts/pick_winners.py entrants.json --winners 3 --seed 2026
   ```
   It prints JSON with `entrants`, `seed`, and `winners`. Report the seed so the draw can be repeated. Run the helper with `--help` for its options and exit codes. Confirm the giveaway's entry rules before interpreting this one-entry-per-username draw as a final result.

## Use case 2: Review audience feedback on posts or Reels

1. Pick `sort: "top"` for Instagram's For you ranking, which is not sorted by like count, or `"newest"` with `postedAfter` set to a launch date (such as `"2026-11-01"` or `"7 days"`).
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

1. Use `postCommentCounts` to save a count row for each post. Choose `profileGrid` to read posts in profile grid order, or `latest` to select the newest posts.
   ```json
   {"resultType": "postCommentCounts", "findBy": "profileLinks",
    "profileUrls": [{"url": "https://www.instagram.com/instagram/"}],
    "profilePostSelection": "profileGrid", "postsPerProfile": 20}
   ```
2. Sort the rows by `commentCount` to find the posts that drew the most comments, then run Use case 2 on those posts.

## Use case 6: Monitor comment edits and engagement across runs

1. Read [monitoring semantics](references/monitoring.md) when comparing repeated collections; it explains the stored baseline and what an absent comment means.
2. Collect the same post on each run with the same filters and order so the samples are comparable:
   ```json
   {"resultType": "comments", "findBy": "postLinks",
    "postUrls": [{"url": "https://www.instagram.com/p/DggQn_4FfH4/"}],
    "maxItems": 100, "includeReplies": true}
   ```
3. Run the shared protocol for each collection. Read `monitoring.events` on each comment and nested reply, join observations by `id`, and report changes alongside `monitoring.observedAt` and `monitoring.previousObservedAt`.

## Gotchas

- Replies are opt-in. `maxRepliesPerComment` defaults to 10; set it to 0 for all available replies. Instagram's reported `replyCount` can exceed the replies it makes available. An absent reply's own count is not zero or the parent's count.
- Filters (`minLikes`, `keywords`, `excludeKeywords`, `postedAfter`, `verifiedOnly`) apply to comments and collected replies. `maxItems` and `maxCommentsPerPost` count matching parent rows; nested replies have their own limit. Skipped comments are not charged.
- `maxItems` omitted or 0 means no run limit; the Console prefill of 20 does not apply to API runs.
- Comment orders are `newest`, `top`, `verifiedFirst`, and `largestFirst`, where Instagram offers them.
- A comment containing only attached media can omit `text`. Attached-media and profile-picture URLs can expire; use their expiry fields when provided.
- Saved rows can be incomplete even with `SUCCEEDED` when Instagram limits access. If all targets fail to answer, the run can fail; an unavailable data source can also end a run with zero rows and a warning. Zero rows can reflect filters, unavailable content, or a source failure. Read the run's warnings and status before explaining a missing result; they do not establish deletion or privacy.
