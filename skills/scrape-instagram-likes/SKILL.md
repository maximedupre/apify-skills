---
name: scrape-instagram-likes
description: "Gets the accounts that liked public Instagram posts, with profile details and optional public emails, and gets like, comment, play and share counts for posts and Reels. Use when a user wants to see who liked an Instagram post, profile an engaged audience, find repeat likers across posts, build a contact list from likers, report on a set of post links, or compare the recent posts of Instagram profiles."
---

# Scrape Instagram likes

The [Instagram Likes Scraper](https://apify.com/maximedupre/scrape-instagram-likes?fpr=qn4m5w) returns one type of row per run: likers (`resultType: "likers"`) or posts (`resultType: "posts"`). Pick a use case, save its adapted input as `input.json`, then follow [Run the Actor](#run-the-actor). The [input schema](https://apify.com/maximedupre/scrape-instagram-likes/input-schema?fpr=qn4m5w) lists every field.

Two limits shape every plan:

- **Likers are a sample.** Instagram shows about 100 likers for most popular posts and up to about 200 for some. More posts give more likers; a higher `maxItems` on the same post does not.
- **`maxItems` is one total for the run, filled in input order.** The first post or profile can use all of it. Omit it, or use `0`, to get everything available from each one.

Each run start, saved row, and liker with at least one email is charged. Before a large run, estimate its cost from the [pricing tab](https://apify.com/maximedupre/scrape-instagram-likes/pricing?fpr=qn4m5w), counting up to 200 likers per post.

## Profile the audience that liked a post

1. Put the post links in `postUrls`. Post links, Share button links, shortcodes, and numeric post IDs all work.

   ```json
   {"resultType": "likers", "postUrls": ["https://www.instagram.com/p/CmUv48DLvxd/"], "maxItems": 100}
   ```

2. Run the Actor.
3. Group the rows by what the user asked about: `country`, `category`, `followerCount` bands, `isBusiness`, `isVerified`, or words in `biography`. For each field, give the share of rows that have it, because private accounts return fewer details.
4. Report the number of likers collected next to `sourcePost.likeCount`, and call the result a sample of the likers.

## Find repeat likers across posts

1. List at least two posts, usually from one owner, and omit `maxItems` so that every post is read.

   ```json
   {"resultType": "likers", "postUrls": ["https://www.instagram.com/p/CmUv48DLvxd/", "https://www.instagram.com/p/DVQkacODaE8/"]}
   ```

   If the user gives only a profile, first use [Compare recent posts of profiles](#compare-recent-posts-of-profiles) and take each row's `url`.

2. Run the Actor. An account that liked several posts has one row for each of them.
3. Group by account `id`, which stays the same when a username changes:

   ```bash
   jq 'group_by(.id) | map({id: .[0].id, handle: .[0].handle, followerCount: .[0].followerCount, posts: (map(.sourcePost.url) | unique)})
     | map(. + {likedPosts: (.posts | length)}) | map(select(.likedPosts > 1)) | sort_by(-.likedPosts)' items.json
   ```

4. Present the accounts with the posts they liked. An account that is absent from a post's rows may still have liked it, so describe the counts as minimums.

## Build a contact list from likers

1. Turn on `includeEmails`. `maxEmailsPerLiker` defaults to 3.

   ```json
   {"resultType": "likers", "postUrls": ["https://www.instagram.com/p/CmUv48DLvxd/"], "includeEmails": true, "maxEmailsPerLiker": 1}
   ```

2. Run the Actor.
3. Keep rows with `emails`, `phone`, or `websites`, one per `id`. Drop emails where `canReceiveMail` is `false`; when the field is missing, the check gave no answer.
4. Filter to the user's target, such as a `category`, `country`, or follower range.
5. Deliver `handle`, `displayName`, `category`, `followerCount`, the contact details, and `sourcePost.url` as the reason for contact. State how many likers had no public contact details; many share none.

## Report on a list of posts

Use this for campaign or creator posts when the user has the links.

1. Set `resultType` to `posts`. `findPostsFrom` defaults to `listedPosts`.

   ```json
   {"resultType": "posts", "postUrls": ["https://www.instagram.com/p/CmUv48DLvxd/", "https://www.instagram.com/p/DVQkacODaE8/"]}
   ```

2. Run the Actor.
3. Match every requested post to a row by `id` or by the shortcode in `url`. Rows always use the `/p/` form, also for Reels. A Share button link (`/share/...`) has no post code and the row does not repeat it, so submit each Share link in its own run and pair it with the one row returned. List each other post that has no row, with its reason when the run log gives one.
4. Build the table: `owner.handle`, `mediaType`, `publishedAt`, `likeCount`, `commentCount`, `shareCount`, and for Reels `playCount` and `saveCount`. Add `isPaidPartnership` and `sponsors` when the user checks sponsored posts.

## Compare recent posts of profiles

1. Set `findPostsFrom` to `profiles` and add usernames or profile links. To compare profiles, give them the same period and omit `maxItems`:

   ```json
   {"resultType": "posts", "findPostsFrom": "profiles", "profiles": ["nasa", "natgeo"], "postsNewerThan": "30 days"}
   ```

   For the newest posts of one profile, set `maxItems` and `skipPinnedPosts`, because a pinned post can be old:

   ```json
   {"resultType": "posts", "findPostsFrom": "profiles", "profiles": ["nasa"], "skipPinnedPosts": true, "maxItems": 20}
   ```

   Periods take a number with `days`, `weeks`, `months`, or `years`; dates such as `2026-01-31` are in UTC. Add `minimumLikes` to keep only strong posts, or `"includeReels": false` to leave Reels out.

2. Run the Actor.
3. Assign each row to every requested profile that is its `owner.handle` or is in `coauthors[].handle`. A profile's list can include a post that another account owns, and a post shared by two requested profiles has only one row. Then, for each profile, compare the median `likeCount` and `commentCount`. Compare Reels (`mediaType: "reel"`) apart from photos and carousels. For a size-adjusted view, divide likes plus comments by the profile's follower count, taken from `owner.followerCount` in a row that the profile owns.
4. Show the top posts with `url`, `caption`, and `publishedAt`, and name what they share, such as format, `topics`, or `hashtags`.

## Run the Actor

This needs Bash, curl, jq, and `APIFY_TOKEN` in the environment. The first block starts a paid run and saves its ID. Its `timeout=3600` gives the run up to an hour, because the Actor's default of 300 seconds can cut off a run with many rows. Raise it for very large lists; a run that finishes early stops then.

```bash
set -euo pipefail
: "${APIFY_TOKEN:?Set APIFY_TOKEN}"
rm -f run-id.txt start.json
if ! curl -sS --fail-with-body -o start.json -X POST "https://api.apify.com/v2/acts/maximedupre~scrape-instagram-likes/runs?timeout=3600" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
  --data-binary @input.json; then
  [ ! -f start.json ] || cat start.json >&2
  exit 1
fi
jq -er '.data.id' start.json > run-id.txt
```

If the start fails, pick the case before you start again:

- **Apify returned an error about the input:** no run exists. Apify rejects input that breaks the schema, such as a wrong type, an unknown `resultType`, or a negative number. Correct `input.json` and start again.
- **Apify returned an error about the token, credit, or account limits:** no run exists. Tell the user, because a change to the input cannot fix it.
- **No complete response, such as a timeout or lost connection:** a paid run may exist. List the newest runs and compare `startedAt` with the time of your attempt. If one matches, save its `id` in `run-id.txt` and go on; otherwise start again.

  ```bash
  curl -fsS -H "Authorization: Bearer $APIFY_TOKEN" \
    "https://api.apify.com/v2/acts/maximedupre~scrape-instagram-likes/runs?desc=1&limit=5" | jq '.data.items[] | {id, status, startedAt}'
  ```

The second block waits and saves the rows to `items.json`. If it is interrupted, run only this block again, because repeating the first one pays for a new run:

```bash
set -euo pipefail
runId=$(cat run-id.txt)
while :; do
  run=$(curl -fsS -H "Authorization: Bearer $APIFY_TOKEN" "https://api.apify.com/v2/actor-runs/$runId")
  status=$(jq -r '.data.status' <<<"$run")
  case "$status" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
  sleep 10
done
datasetId=$(jq -r '.data.defaultDatasetId' <<<"$run")
curl -fsS -H "Authorization: Bearer $APIFY_TOKEN" \
  "https://api.apify.com/v2/datasets/$datasetId/items?format=json" > items.json
jq -n --arg status "$status" --arg message "$(jq -r '.data.statusMessage // ""' <<<"$run")" \
  --slurpfile items items.json '{status: $status, message: $message, rows: ($items[0] | length)}'
```

Then act on the printed status:

- `SUCCEEDED` with rows: check the log as described below, then continue the use case.
- `SUCCEEDED` with 0 rows: read `message` and the log. Input that passes the schema but has no usable link, username, or date also ends as `SUCCEEDED`.
- `FAILED`: tell the user the `message`, and retry once.
- `TIMED-OUT` or `ABORTED`: `items.json` holds the rows saved so far. Report them as partial. After `TIMED-OUT`, raise `timeout` in the start URL, and put only the links or profiles that are still missing in the next input, because saved rows are charged again in a new run.

Read the log after every run, because a run can save rows, end as `SUCCEEDED`, and still be incomplete:

```bash
curl -fsS -H "Authorization: Bearer $APIFY_TOKEN" "https://api.apify.com/v2/actor-runs/$(cat run-id.txt)/log"
```

- `Could not read ... for "<value>"`: that link or profile failed. A profile can fail after some of its rows were saved, so treat its rows as partial.
- `some results are missing` or `Some details could not be read`: totals of lost rows or rows with missing details.
- `Stopping now. Your spending limit`: the run stopped early. Links and profiles after that point have no log line of their own.
- `No public ...`, `No posts of ... matched`, `hides its like count`, `is not an Instagram ...`, or `fewer likes than the selected minimum`: that value has no matching result, which is a final answer.

Compare the submitted links and profiles with the rows. Tell the user which are partial or missing, and leave them out of comparisons that need complete data. A duplicate of a post already read has no row or log line of its own. Posts of a profile that a filter removed may not appear in the log.

For other clients and endpoints, see the [API tab](https://apify.com/maximedupre/scrape-instagram-likes/api?fpr=qn4m5w).

## Gotchas

- `minimumLikes` and the profile filters have no effect on likers. To get the likers of only the strongest posts, run `posts` first and pass the chosen `url` values to a `likers` run.
- A missing field means Instagram did not show it, not zero. `likeCount` is missing when the owner hides it, and `minimumLikes` above 0 leaves those posts out.
- `postUrls` is a list of plain strings; one object such as `{"url": "..."}` gets the whole start request rejected.
- Private posts and private profiles return no rows. A liker can still be private; check `isPrivate`.
- Media and profile picture links expire, some after about a day. Download files the user wants to keep right after the run; the matching `...ExpiresAt` field gives the end time when known.
