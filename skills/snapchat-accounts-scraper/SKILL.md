---
name: snapchat-accounts-scraper
description: "Finds and scrapes public Snapchat accounts and profiles by keyword, handle, or profile URL through the Apify API. Use when the user wants Snapchat creator or influencer discovery, profile lookups, subscriber or follower counts, contact emails from bios, Spotlight post stats and transcripts, stories, highlights, Lenses, or Spotlight comments."
---

# Snapchat Profile Scraper

Runs the [Snapchat Profile Scraper](https://apify.com/maximedupre/snapchat-accounts-scraper?fpr=qn4m5w) Actor, which reads public Snapchat data with no Snapchat login. One dataset row is one account.

Pick the use case, write its input to `input.json`, then follow [Run the Actor](#run-the-actor):

- [Look up known accounts](#look-up-known-accounts): the user has handles or profile URLs.
- [Discover accounts by keyword](#discover-accounts-by-keyword): the user wants a list of creators or brands.
- [Analyze Spotlight performance](#analyze-spotlight-performance): the user asks what a creator posts and how it performs.
- [Collect Spotlight comments](#collect-spotlight-comments): the user asks what viewers say.

Every input needs `findProfilesBy` (`keywords`, `handles`, or `profileUrls`), and only the matching list is used. All fields are in the [input schema](https://apify.com/maximedupre/snapchat-accounts-scraper/input-schema?fpr=qn4m5w).

## Run the Actor

Needs `curl`, `jq`, and the `APIFY_TOKEN` environment variable.

Runs are paid: a start fee, a fee per saved account, and a fee per saved Spotlight comment. Current prices are on the [pricing tab](https://apify.com/maximedupre/snapchat-accounts-scraper/pricing?fpr=qn4m5w). Set `maxTotalChargeUsd` to the user's budget, or to your estimate of the cost from those prices. Saving stops when the run reaches it.

1. Start the run. `MAX_USD` is the charge limit:

```bash
MAX_USD=0.50
RUN=$(curl -sS --fail-with-body -X POST \
  "https://api.apify.com/v2/acts/maximedupre~snapchat-accounts-scraper/runs?maxTotalChargeUsd=$MAX_USD" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  --data-binary @input.json) || echo "$RUN"
RUN_ID=$(echo "$RUN" | jq -r '.data.id')
echo "RUN_ID=$RUN_ID"
```

Keep the printed run id. Shell variables can be lost between shell calls, so begin any later call with `RUN_ID=<printed id>`. Reusing it avoids paying for a second run.

2. Poll until the status is terminal. Large runs take long, so keep polling; if your shell call times out, run the loop again for the same run:

```bash
while :; do
  RUN=$(curl -sS --fail-with-body "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN") || { echo "$RUN"; break; }
  case $(echo "$RUN" | jq -r '.data.status') in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
echo "$RUN" | jq '.data | {status, statusMessage, defaultDatasetId}'
```

3. Fetch the rows into a file, because rows with content are large. Set `DATASET_ID` to the `defaultDatasetId` that step 2 printed:

```bash
DATASET_ID=<printed defaultDatasetId>
curl -sS --fail-with-body "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" -o items.json
jq 'length' items.json
```

4. Read the log when the status is not `SUCCEEDED`, there are no rows, or accounts are missing. It names each input that was not found, filtered out, or unreadable:

```bash
curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID/log" -H "Authorization: Bearer $APIFY_TOKEN"
```

For other ways to call the Actor, see the [API tab](https://apify.com/maximedupre/snapchat-accounts-scraper/api?fpr=qn4m5w).

## Look up known accounts

1. Write `input.json` with handles (with or without `@`):

```json
{ "findProfilesBy": "handles", "handles": ["djkhaled305"] }
```

Or with profile URLs:

```json
{
  "findProfilesBy": "profileUrls",
  "profileUrls": [{ "url": "https://www.snapchat.com/@djkhaled305" }]
}
```

2. [Run the Actor](#run-the-actor).
3. Summarize each account, and name the inputs that returned no row:

```bash
jq '[.[] | {matchedInput, username, displayName, isPublicProfile, isVerified, subscriberCount, followerCount, location, websiteUrl, biography}]' items.json
```

Public profile rows can also hold `relatedAccounts`, `activeStories`, `curatedHighlights` (snaps under `snaps[]`), `lenses`, and `spotlightContent`.

## Discover accounts by keyword

1. Write `input.json`. Each keyword finds up to 24 public profiles plus the account whose handle equals the keyword, so send several related keywords for a longer list. `maxItems` caps the saved accounts across all keywords; `0` or no value saves all.

```json
{
  "findProfilesBy": "keywords",
  "keywords": ["photography", "travel"],
  "maxItems": 40
}
```

2. When the user asks for a place or for contactable accounts, add a filter:
   - `"location": "London"` keeps accounts whose public location contains the text.
   - `"contactEmailDomains": ["gmail.com"]` keeps accounts whose biography shows an email at one of these domains.

   Many profiles publish neither, so filtered lists are much shorter. Skip the filter and select afterward when the user wants to see every match.
3. [Run the Actor](#run-the-actor).
4. Rank the public profiles by audience:

```bash
jq '[.[] | select(.isPublicProfile)] | sort_by(-(.subscriberCount // 0))
  | map({username, displayName, subscriberCount, category, location, contactEmails, websiteUrl, profileUrl})' items.json
```

5. Check `biography` before calling an account relevant, because a keyword match can be loose.

## Analyze Spotlight performance

1. Write `input.json`. `postedAfter` (`YYYY-MM-DD`, UTC) keeps only Spotlight posts from that date; drop it to keep every post.

```json
{
  "findProfilesBy": "handles",
  "handles": ["djkhaled305"],
  "postedAfter": "2025-01-01"
}
```

2. [Run the Actor](#run-the-actor).
3. Read [references/spotlight-fields.md](references/spotlight-fields.md) when you need more than the fields in this command:

```bash
jq '.[] | {username, posts: [.spotlightContent[]?
  | {postedAt, viewCount, likeCount, shareCount, commentCount, caption, title, mediaUrl}]
  | sort_by(-(.viewCount // 0))}' items.json
```

4. Report how many posts the figures cover. The run returns the posts that the public profile shows, which can be less than the creator's full history.

## Collect Spotlight comments

1. Write `input.json`. Comments are returned only when `includeSpotlightComments` is `true`. `maxSpotlightComments` (default `10`) is a limit per profile, shared by all its Spotlight posts; `0` gets all available comments, so set a charge limit that fits.

```json
{
  "findProfilesBy": "handles",
  "handles": ["djkhaled305"],
  "includeSpotlightComments": true,
  "maxSpotlightComments": 100
}
```

2. [Run the Actor](#run-the-actor).
3. Flatten the comments. Read [references/spotlight-fields.md](references/spotlight-fields.md) when you need more comment fields.

```bash
jq '[.[] | .username as $u | .spotlightContent[]? | .id as $p | .comments[]?
  | {username: $u, postId: $p, author: .author.displayName, text, likeCount, replyCount, postedAt}]' items.json
```

4. Report the number collected. Replies are not collected; `replyCount` only counts them.

## Gotchas

- `SUCCEEDED` can still mean no rows: an input problem ends the run successfully with the reason in `statusMessage`.
- Fields without a value are absent from the row, so treat a missing count as unknown, not zero.
- `isPublicProfile: false` rows hold only basic identity fields, and location and email filters remove them.
- `subscriberCount` and `followerCount` are separate fields; name the one you report.
- An account matched by several inputs is saved once, and `matchedInput` holds the first.
- A profile URL with a `?` query part is skipped, so strip it before sending.
- Accounts with no Spotlight post matching `postedAfter` are still saved and charged.
- Media links are hosted by Snapchat and can expire, so download files the user wants to keep soon after the run.
