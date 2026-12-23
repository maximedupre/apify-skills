---
name: twitter-x-reply-scraper
description: "Collects public replies on X (Twitter) with their text, authors, engagement counts, dates, and media links, either under given posts or posted by given accounts, by running an Apify Actor. Use when the user wants to scrape, export, search, or analyze tweet replies, gauge reactions to a post, announcement, or news story, pull a whole reply thread with nested or hidden replies, find notable people who answered a post, or see what an X account replies to others."
---

# Twitter (X) Replies Scraper

Runs the Apify Actor [maximedupre/twitter-x-reply-scraper](https://apify.com/maximedupre/twitter-x-reply-scraper?fpr=qn4m5w). It reads public X data only and needs post links or IDs, or usernames. It does not search posts by keyword, so get the post links first.

Pick the use case:

- [Reactions to posts](#reactions-to-posts): what people answered under one or more posts.
- [Whole conversation](#whole-conversation): nested replies, hidden replies, and the post itself.
- [Notable repliers](#notable-repliers): which people with reach or interest answered.
- [Replies an account posted](#replies-an-account-posted): what an account says to others.

## Run the Actor

Every use case runs these steps with its own `input.json`. They need the `APIFY_TOKEN` environment variable.

1. Start the run. `maxTotalChargeUsd` caps the spend in US dollars and `timeout` is in seconds.

```bash
curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~twitter-x-reply-scraper/runs?timeout=1800&maxTotalChargeUsd=1" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
  -d @input.json
```

Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. `waitForFinish` holds each request for up to 60 seconds.

```bash
curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" -H "Authorization: Bearer $APIFY_TOKEN"
```

3. Read the log. A `SUCCEEDED` run can be empty or partial, and only the log and `data.statusMessage` say why.

```bash
curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"
```

4. Fetch the rows. Do this for every terminal status, because a stopped run keeps the rows it already saved.

```bash
curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" -o replies.json
```

5. Report the row count and any post or account the log names as unread, so the user knows what the answer covers.

Each saved row is charged, and each run has a start charge that grows with its memory. A `maxItems` from 1 to 10 with an order other than `newest` gets less default memory, so it is the cheap way to test. See the [pricing tab](https://apify.com/maximedupre/twitter-x-reply-scraper/pricing?fpr=qn4m5w) for prices, and the [API tab](https://apify.com/maximedupre/twitter-x-reply-scraper/api?fpr=qn4m5w) for other ways to call the Actor.

## Rows

One row per reply. X does not show every value, so treat every field except `recordType`, `id`, and `text` as optional.

- `recordType`: `reply`, or `sourcePost` for a submitted post.
- `id`, `url`, `text`, `publishedAt`, `language`
- `author`: `handle`, `name`, `bio`, `location`, `followersCount`, `verified`, `verificationType`, `websiteUrls`, `emails` (published on the profile)
- `engagement`: `likesCount`, `repliesCount`, `repostsCount`, `quotesCount`, `bookmarksCount`, `viewsCount`
- `parentReply`: the post or reply being answered (`id`, `url`, `authorHandle`, `text`)
- `sourcePost.id`, `replyDepth` (1 is a direct reply): post runs only
- `rank`: place in the chosen order within its post or account
- `entities` (`mentions`, `hashtags`, `cashtags`, `links`), `media` (links, not downloaded files), `quotedPost`, `linkCard`

## Narrow the results

All fields combine, and they work with posts and usernames unless noted. A row must pass every filter. Inside one list, any one value is enough.

| Goal | Input fields |
| --- | --- |
| Limit rows | `maxItems` (whole run), `maxItemsPerSource` (each post or username); `0` or empty means all |
| Order | `sortOrder`: `relevance` (default), `newest`, `mostLikes` (posts only) |
| Text | `includeTerms`, `excludeTerms`, `hashtags`, `cashtags`, `mentionedAccounts`, `language` (such as `en`) |
| People | `fromAccounts`, `toAccounts`, `accountVerification` (`verified`, `premiumVerified`) |
| Engagement | `minLikes`, `minViews`, `minReplies`, `minReposts`, `minQuotes`, `minBookmarks` |
| Media and links | `mediaType` (`anyMedia`, `photo`, `video`, `gif`, `none`), `linkFilter` (`hasLink`, `noLink`) |
| Dates (UTC, `YYYY-MM-DD`) | `publishedFrom`, `publishedTo` |

Every field and allowed value is on the [input schema tab](https://apify.com/maximedupre/twitter-x-reply-scraper/input-schema?fpr=qn4m5w).

## Reactions to posts

For feedback on a launch, reactions to a news story, or customer questions under a brand's post.

1. Put each post link or ID in `postUrlsOrIds`.
2. Set `maxItemsPerSource` so one busy post cannot use up the whole budget.
3. Add filters only for what the user asked. Each filter drops rows that cannot be recovered without a new run.

```json
{
  "postUrlsOrIds": ["https://x.com/jack/status/20"],
  "maxItemsPerSource": 100,
  "excludeOriginalAuthor": true
}
```

4. [Run the Actor](#run-the-actor).
5. Group the answers by `sourcePost.id`, then summarize themes, questions, and complaints. Quote replies with their `url` so the user can check them.

To collect only newer replies later, run again with `"sortOrder": "newest"` and `publishedFrom`, then drop the `id` values you already have. The Actor does not compare runs.

## Whole conversation

For reading a long thread, following side discussions, or keeping a record of who answered whom.

1. Set `conversationDepth` to `conversation`. Add `maxReplyDepth` (at least 2) to stop at a level and save cost.
2. Set `includeSourcePost` to `true` to get the post being discussed, and `includeHiddenReplies` to `true` to get replies the post author hid (marked `isHidden`).

```json
{
  "postUrlsOrIds": ["https://x.com/jack/status/20"],
  "conversationDepth": "conversation",
  "maxReplyDepth": 3,
  "includeSourcePost": true,
  "includeHiddenReplies": true,
  "maxItems": 200
}
```

3. [Run the Actor](#run-the-actor).
4. Build the tree by linking each reply's `parentReply.id` to another row's `id`. Keep filters off, because a filtered-out parent leaves its children without a branch.

## Notable repliers

For finding prospects, journalists, partners, or influential accounts that answered a post.

1. Submit the posts and choose what makes a replier notable: `accountVerification`, a minimum engagement filter, or `includeTerms` for buying or problem phrases.

```json
{
  "postUrlsOrIds": ["https://x.com/jack/status/20"],
  "accountVerification": "verified",
  "sortOrder": "mostLikes",
  "maxItems": 100
}
```

2. [Run the Actor](#run-the-actor).
3. Make one entry per author. Follower counts cannot be filtered in the input, so rank them here:

```bash
jq '[.[] | select(.recordType == "reply" and .author.handle != null)]
  | group_by(.author.handle)
  | map({handle: .[0].author.handle, followers: .[0].author.followersCount,
         bio: .[0].author.bio, emails: .[0].author.emails, replies: map({text, url})})
  | sort_by(-(.followers // 0))' replies.json
```

## Replies an account posted

For studying how a support team, competitor, or public figure answers people.

1. Set `findRepliesFrom` to `accounts` and put usernames, not profile links, in `usernames`.
2. Set `maxItemsPerSource`, and use `"sortOrder": "newest"` for recent activity.

```json
{
  "findRepliesFrom": "accounts",
  "usernames": ["apify"],
  "sortOrder": "newest",
  "maxItemsPerSource": 50
}
```

3. [Run the Actor](#run-the-actor).
4. Read each row with `parentReply` to see what the account was answering.

This returns replies written by the account, not replies sent to it. For those, submit the account's post links as in [Reactions to posts](#reactions-to-posts). X shows only part of a long history.

## Gotchas

- Without `"findRepliesFrom": "accounts"`, the Actor ignores `usernames` and expects posts.
- The API refuses to start a run for a value outside the input schema, such as a profile link in `usernames`. Some other invalid input, such as no usable post link, ends `SUCCEEDED` with no rows, and `data.statusMessage` states what to fix.
- `No public replies were found` and `No replies matched the selected options` in the log are real empty results. The second one means the filters are too strict.
- `Could not find anything public` means the post or account is private, deleted, suspended, or otherwise not visible. Check the link or username before running it again.
- `X was temporarily unavailable` or a run that fails with `X could not be reached after the allowed retries.` means those replies were not read. It is not proof that there are none. Run the unread posts or accounts again, and tell the user if it keeps failing.
- `Some results are missing` means the rows are partial.
- A large conversation may not be shown in full by X, so call the result "the replies X showed", not every reply. `newest` and `mostLikes` can show fewer direct replies than `relevance`, and they do not sort hidden replies.
- A minimum filter also drops rows where X shows no value for that count.
