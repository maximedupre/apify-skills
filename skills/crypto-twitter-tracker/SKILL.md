---
name: crypto-twitter-tracker
description: "Collects public crypto posts from X/Twitter and monitors 1,000+ curated crypto accounts for new posts, edits, follows, unfollows, and profile changes, by running the Crypto Twitter Tracker Actor on Apify. Use when the user wants crypto Twitter chatter about a coin, cashtag, or memecoin, recent posts or mentions of specific X accounts, alerts on what crypto founders, investors, or influencers post or who they follow, replies, quotes, or reposters of an X post, or a list of crypto X accounts to follow."
---

# Crypto Twitter Tracker

Run the Actor `maximedupre~crypto-twitter-tracker` through the Apify API and read the rows from its dataset. No X login is needed, only an Apify token in `APIFY_TOKEN`.

## Pick a use case

| The user wants | Use case |
|---|---|
| Posts about a coin, cashtag, or topic | [1](#1-see-what-people-say-about-a-coin) |
| Posts by, or mentions of, named accounts, or posts in an X List | [2](#2-read-posts-from-chosen-accounts) |
| Only new or edited posts since the last check of crypto accounts | [3](#3-watch-crypto-accounts-for-new-posts) |
| Who crypto accounts follow or unfollow, or profile changes | [4](#4-detect-follows-and-profile-changes) |
| Reactions to one post | [5](#5-measure-the-reaction-to-a-post) |
| A list of crypto accounts | [6](#6-get-the-curated-crypto-account-list) |

## Run protocol

Every use case uses these steps with its own input.

1. Write the input to a file. The quoted `'JSON'` marker matters: without it, the shell replaces cashtags such as `$SOL` with an empty string.

   ```bash
   cat > input.json <<'JSON'
   {"resultType": "posts", "postsBy": "search", "searchQueries": ["$SOL"], "maxItems": 20}
   JSON
   ```

2. Start the run. Note `data.id` (the run ID) and `data.defaultDatasetId` from the response.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~crypto-twitter-tracker/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     --data-binary @input.json
   ```

3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Each call waits up to 60 seconds for the run to end.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the rows, also after a run that did not succeed, because rows saved before it ended are kept.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o rows.json
   ```

5. If there are no rows, read `data.statusMessage` from step 3 and the run log at `https://api.apify.com/v2/logs/<runId>` (same header) before you report that nothing exists. An unusable input can also end as `SUCCEEDED` with no rows.

### Control the cost

Each saved row is charged, and posts cost far more per row on the Apify Free plan than on paid plans. Check the [pricing tab](https://apify.com/maximedupre/crypto-twitter-tracker/pricing?fpr=qn4m5w) before a large run and tell the user the estimate.

- Set `maxItems` on every run that collects posts. Without it, the run collects all available results.
- To cap the spend itself, add `?maxTotalChargeUsd=<amount>` to the start URL.
- `includeNestedAccountLocation`, `includeNestedUsernameChanges`, and `includeCommunityNotes` add charges per item. Turn them on only when the user asks for that data.

## 1. See what people say about a coin

1. Put each search in its own `searchQueries` entry. Search the cashtag and the name, because many posts use only one of them.
2. Choose `searchOrder`: `latest` for the newest posts, `top` for the posts X ranks highest, `combined` for both.
3. Set the period with `publishedFrom` and, if needed, `publishedUntil`. Both take a date (`2026-01-31`), a full time, or a relative period (`24 hours`, `7 days`).
4. Reduce spam with `minimumLikes`, `excludeWords`, `"repostFilter": "exclude"`, or `language`.
5. Run it with the run protocol.

   ```json
   {
     "resultType": "posts",
     "postsBy": "search",
     "searchQueries": ["$PEPE", "\"pepe coin\""],
     "searchOrder": "combined",
     "publishedFrom": "24 hours",
     "excludeWords": ["airdrop", "giveaway"],
     "repostFilter": "exclude",
     "language": "en",
     "minimumLikes": 10,
     "maxItemsPerTarget": 50,
     "maxItems": 100
   }
   ```

6. Summarize the main claims from `text`, weigh them by `engagement.likes`, `engagement.views`, and `account.followersCount`, and cite `url` for each post you mention. Rows have no sentiment score, so judge sentiment from `text` and say that it is your reading.

## 2. Read posts from chosen accounts

This works for any public X account.

1. Put the usernames in `accountUsernames`, without `@`.
2. Choose `accountPosts`: `posts`, `postsAndReplies`, `media`, or `mentions` (posts by others that mention the account).
3. Set `publishedFrom`, and `maxItemsPerTarget` so that one busy account does not use the whole `maxItems`.
4. Run it with the run protocol.

   ```json
   {
     "resultType": "posts",
     "postsBy": "accounts",
     "accountUsernames": ["saylor", "VitalikButerin"],
     "accountPosts": "posts",
     "publishedFrom": "7 days",
     "maxItemsPerTarget": 25,
     "maxItems": 50
   }
   ```

   For an X List, use `"postsBy": "lists"` and `"listUrls": [{"url": "https://x.com/i/lists/<listId>"}]` in place of the two account fields.

5. Group the rows by `inputItem`, which holds the username or List that led to the row. On a repost, the original text and author are in `repostedPost`.

## Live activity rules for use cases 3 and 4

- `usernames` accepts only accounts on the curated list and skips others. For other accounts, only their posts are available, through use case 2.
- The Actor remembers what earlier runs in the same Apify account saw, and each run returns only what is new. A run soon after another one often returns no rows. To get the same posts again, use use case 2.
- One run checks every account `monitoringRounds` times in a row (3 by default) and then ends. The examples use 1 for a single check. To keep watching, start the same input again at the interval the user wants, for example from their scheduler.

## 3. Watch crypto accounts for new posts

1. Put the accounts to watch in `usernames`. The first check of an account returns its posts from the last 24 hours. Leave `usernames` out only when the user wants the whole list: that run takes much longer and reads only the newest posts of each account, often without replies or reposts.
2. Run it with the run protocol.

   ```json
   {
     "resultType": "liveActivity",
     "liveActivity": "posts",
     "usernames": ["saylor", "cz_binance", "CryptoHayes"],
     "monitoringRounds": 1,
     "maxItems": 100
   }
   ```

3. Read `rowType`. `post` is a new post. `postUpdate` is an edited post: compare `text` with `previousPost.text` and report what changed.

## 4. Detect follows and profile changes

A new follow by a founder or investor can be an early sign of interest in a project. This use case needs two checks over time, because a change is the difference between them.

1. Choose `liveActivity`: `following` for follows and unfollows, `profiles` for profile and pinned-post changes, or `all` for both plus the posts of use case 3.
2. Run a first check with the run protocol. It saves the starting point for follows and profiles, so tell the user to expect no changes yet. With `following` or `profiles`, that normally means no rows. With `all`, this first check already returns charged post rows.

   ```json
   {
     "resultType": "liveActivity",
     "liveActivity": "following",
     "usernames": ["balajis", "aeyakovenko"],
     "monitoringRounds": 1,
     "followingPagesPerObservation": 10,
     "maxItems": 100
   }
   ```

3. Run the same input again later, such as the next day.
4. Read the rows by `rowType`:
   - `relationshipChange`: `follower.username` did `changeType` (`follow` or `unfollow`) to `followed.username`. Use `followed.bio` and `followed.followersCount` to explain who was followed.
   - `profileChange`: compare the row with `previousProfile`. Changes in follower, following, post, or media counts alone create no row.
   - `post` and `postUpdate`, only with `all`: read them as in use case 3.
5. Report each change as happening between `evidence.previousObservedAt` and `evidence.observedAt`. The exact moment is not known.

Unfollows appear only when a check reads the whole following list. For accounts that follow many others, raise `followingPagesPerObservation`, and do not present missing unfollows as proof that there were none.

## 5. Measure the reaction to a post

1. Choose what to collect for the post link:
   - A quick sample of direct replies: `"resultType": "posts"` with `"postCollection": "replies"`. It returns only the first batch that X shows, so a higher `maxItems` does not add more.
   - As many replies as possible: the same input with `"postCollection": "conversation"`. It opens further pages of the whole thread, so it also returns replies to replies. Direct replies are the rows whose `replyTo.postId` is the ID of the post.
   - Quote posts: the same input with `"postCollection": "quotes"`.
   - The post itself with its current counts: the same input with `"postCollection": "posts"`.
   - The accounts that reposted it: `"resultType": "accounts"`, `"accountsBy": "postLinks"`, and the same `postUrls`.
2. Limit the rows with `maxItems` only, because `maxItemsPerTarget` has no effect here. A `conversation` or `quotes` run on a popular post can be very large.
3. Run it with the run protocol.

   ```json
   {
     "resultType": "posts",
     "postsBy": "postLinks",
     "postUrls": [{"url": "https://x.com/BitcoinMagazine/status/2138017663129698359"}],
     "postCollection": "quotes",
     "maxItems": 50
   }
   ```

4. For replies and quotes, group the views in `text` and cite `url`. For reposters, rank the rows by `followersCount` to show who spread the post. To tell the user what share of the reaction you read, get the post itself (one row) and compare the row count with its `engagement.replies`, `engagement.quotes`, or `engagement.reposts`. After a `conversation` run, count only the direct replies from step 1, because `engagement.replies` leaves out the rest of the thread.

## 6. Get the curated crypto account list

Use this to find crypto accounts to follow, or to check whether an account can be used in use cases 3 and 4.

1. Leave out `maxItems` to get the full list of more than 1,000 profiles. Account rows have their own price, separate from posts.
2. Run it with the run protocol.

   ```json
   {
     "resultType": "accounts",
     "accountsBy": "curated"
   }
   ```

3. Save the rows and reuse them for later questions instead of running this again.
4. Filter by `bio`, `followersCount`, or `professionalCategories` to match the request, such as exchanges or Solana developers. Compare usernames without regard to letter case.

## Gotchas

- `resultType` is required, and fields that belong to another result type are ignored without an error. For example, `usernames` does nothing with `posts`, where the field is `accountUsernames`.
- `postUrls` and `listUrls` take objects (`{"url": "..."}`). `postIds`, `searchQueries`, and both username fields take plain strings.
- Filters such as `minimumLikes` and `cashtags` drop posts after they are read. A strict filter without `publishedFrom` can make the run read back through very old posts, so set a period with it.
- Optional fields are left out of a row when X does not provide them. Treat a missing field as unknown, not as zero or false.
- For any input field not shown here, read the [input schema tab](https://apify.com/maximedupre/crypto-twitter-tracker/input-schema?fpr=qn4m5w). The [Store page](https://apify.com/maximedupre/crypto-twitter-tracker?fpr=qn4m5w) lists every output field.
