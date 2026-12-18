---
name: tiktok-reposts
description: "Collects the public reposts of one or more TikTok profiles with the original creator, follower count, bio, caption, engagement counts, hashtags, sound, video link, and photo images of each reposted post. Use when a user wants to see or analyze what a TikTok account reposts, find small or large creators that an account shares, compare accounts by shared reposts, track new reposts over time, or save the photos, videos, and captions from a TikTok Reposts tab."
---

# TikTok Reposts

Run the Apify Actor `maximedupre~tiktok-reposts` to read the public Reposts tab of TikTok profiles. Each dataset row is one repost: the original post, its creator, and the `sourceProfile` that reposted it.

Every use case below follows the same run protocol and changes only the input and the work on the rows.

## Run protocol

Needs `curl`, `jq`, and an Apify API token in the `APIFY_TOKEN` environment variable.

1. Write the input to `input.json`. Take the example input from the matching use case.

2. Start the run:

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~tiktok-reposts/runs?timeout=3600" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json > run.json
   jq '.data | {id, status, defaultDatasetId}' run.json
   ```

   Keep `timeout=3600` (seconds). The default is 300 seconds, and a run of 100 reposts can come close to it.

   If `.data` is null, read `.error.message` in `run.json` and correct the cause.

3. Poll the run. Each call waits up to 60 seconds. Repeat it until `status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$(jq -r .data.id run.json)?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN" | jq '.data | {status, statusMessage}'
   ```

4. Fetch the rows:

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$(jq -r .data.defaultDatasetId run.json)/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   jq length items.json
   ```

5. Read the run log before you use the rows. A `SUCCEEDED` run can still hold an incomplete list, and only the log says so:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$(jq -r .data.id run.json)/log" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   | Status or log message | What to do |
   | --- | --- |
   | "TikTok could not load the reposts of" a profile | Its rows are missing or cut short. Run again with only that profile. |
   | Reposts "could not be saved" | The list is incomplete. Run again if the user needs every row. |
   | "Your spending limit won’t cover another charge" | The list is cut short. Tell the user, and raise the limit only with their approval. |
   | "Some original creator bios could not be loaded" | No repost is missing, but an empty `bio` or `bioLink` can be a load failure. |
   | A profile is skipped as invalid | Correct the handle and run again. |
   | A profile is not available, has no public reposts, or has no match for the options | This is a final answer. Report it. |
   | `TIMED-OUT` | The rows saved so far are in the dataset. Start a new run with a higher `timeout` or a lower `maxItemsPerProfile`. |
   | `ABORTED` | The rows saved so far are in the dataset. Tell the user that the list is incomplete. |
   | `FAILED` | Start the run once more. If it fails again, report the log message. |

   A new run charges again for every row it saves. Continue with the use case when the list is complete, or when you can state what is missing.

## Input and cost

| Field | Use |
| --- | --- |
| `profiles` | Required array. Each entry is `@handle`, `handle`, or `https://www.tiktok.com/@handle`. |
| `maxItemsPerProfile` | Most reposts to collect from each profile. Empty or `0` collects all of them. |
| `minOriginalCreatorFollowers`, `maxOriginalCreatorFollowers` | Keep only reposts whose original creator is inside this follower range, limits included. |

A run saves each repost once. When several profiles in the run share a repost, only the first `sourceProfile` gets the row, so use one run per profile when you need the full list of each profile.

Each saved row costs money, and each run has a small start charge, so set `maxItemsPerProfile` unless the user asks for every repost. See the [pricing tab](https://apify.com/maximedupre/tiktok-reposts/pricing?fpr=qn4m5w) to give a cost estimate. To put a hard limit on the spend, add `&maxTotalChargeUsd=2` after `timeout=3600` in the start URL, with the user's amount.

The [input schema tab](https://apify.com/maximedupre/tiktok-reposts/input-schema?fpr=qn4m5w) has the full input reference, the [API tab](https://apify.com/maximedupre/tiktok-reposts/api?fpr=qn4m5w) has clients for other languages, and the [Store page](https://apify.com/maximedupre/tiktok-reposts?fpr=qn4m5w) describes every output field.

## Use case 1: Learn what an account amplifies

For audience research, or a check of a creator before a partnership: which creators, topics, and sounds does this account share?

1. Run with the one profile. 100 reposts are enough to show a pattern:

   ```json
   { "profiles": ["@tiktok"], "maxItemsPerProfile": 100 }
   ```

2. Count the creators and hashtags that come back most:

   ```bash
   jq 'def top(n): group_by(.) | map({value: .[0], reposts: length}) | sort_by(-.reposts) | .[:n];
     {rows: length,
      creators: (map(.originalCreator.username) | top(10)),
      hashtags: (map(.hashtags | map(ascii_downcase) | unique | .[]) | top(15)),
      sounds: (map(.music.title // empty) | top(5))}' items.json
   ```

3. Read every `caption` and sort the reposts into themes. Many posts have no hashtags, so hashtag counts alone miss topics.
4. Report the themes, the top creators, and the number of reposts you read. Support each theme with two or three `repostUrl` links.

## Use case 2: Find creators to contact

An account's reposts are creators it already chose to share. A follower range turns them into an outreach list.

1. Choose profiles in the user's niche, and set the follower range to the creator size the user wants:

   ```json
   {
     "profiles": ["@tiktok", "@nba"],
     "maxItemsPerProfile": 50,
     "minOriginalCreatorFollowers": 5000,
     "maxOriginalCreatorFollowers": 100000
   }
   ```

2. Make one entry per creator:

   ```bash
   jq 'group_by(.originalCreator.username) | map({
       creator: .[0].originalCreator.profileUrl,
       followers: .[0].originalCreator.followerCount,
       bio: .[0].originalCreator.bio,
       bioLink: .[0].originalCreator.bioLink,
       reposts: length,
       repostedBy: (map(.sourceProfile) | unique),
       bestPlays: (map(.engagement.playCount // 0) | max),
       examples: (map(.repostUrl) | .[:3])
     }) | sort_by(-.reposts, -.bestPlays)' items.json > creators.json
   ```

3. Read `bio` and the captions, and remove creators that do not fit the niche.
4. Deliver the list with the follower count, the bio link, and one example post for each creator. Contact details appear only when the creator put them in `bio` or `bioLink`.

## Use case 3: Find what several accounts share in common

For trend research or a check for coordinated sharing: which posts and creators do two or more accounts repost?

1. Start one run per profile, each with the same `maxItemsPerProfile`. One run with all profiles hides the shared reposts (see "Input and cost"). Input for the first run:

   ```json
   { "profiles": ["@tiktok"], "maxItemsPerProfile": 200 }
   ```

2. Keep the files of each run apart: use `run-tiktok.json` and `items-tiktok.json` for the first profile, and the same pattern for the others.
3. When every run is finished, list the posts in more than one file, then the creators:

   ```bash
   jq -s 'add | group_by(.repostId)
     | map({post: .[0].repostUrl, caption: .[0].caption, profiles: (map(.sourceProfile) | unique)})
     | map(select(.profiles | length > 1)) | sort_by(-(.profiles | length))' items-*.json
   jq -s 'add | group_by(.originalCreator.username)
     | map({creator: .[0].originalCreator.profileUrl, reposts: length, profiles: (map(.sourceProfile) | unique)})
     | map(select(.profiles | length > 1)) | sort_by(-(.profiles | length), -.reposts)' items-*.json
   ```

4. Report the shared posts and creators with the number of reposts read for each profile. Shared reposts show a common interest; they do not prove coordination.

## Use case 4: Track new reposts

Rows come in the order of the Reposts tab, newest first. A row is new only when it is not in the baseline and stands above a row that is. An unknown row below the whole baseline is an older repost that no earlier check reached.

1. Use one run and one baseline file per profile (see "Input and cost"). Leave out the follower range, because a creator who grows into the range makes an old repost look new. Set the limit a little above the number of reposts expected between two checks:

   ```json
   { "profiles": ["@tiktok"], "maxItemsPerProfile": 30 }
   ```

2. On the first check, copy `items.json` to `seen.json` and stop: this is the baseline.
3. On each later check, find the new rows:

   ```bash
   jq --slurpfile seen seen.json '($seen[0] | map(.repostId)) as $ids
     | (map(.repostId | IN($ids[])) | rindex(true)) as $last
     | {reachedBaseline: ($last != null),
        new: (.[:$last] | map(select(.repostId | IN($ids[]) | not)))}' items.json > new.json
   jq '{reachedBaseline, new: (.new | length)}' new.json
   ```

4. If `reachedBaseline` is false and the run returned as many rows as the limit, some new reposts can be missing. Run again with a higher `maxItemsPerProfile`, then repeat step 3. If it is still false, report the rows as a partial list and say that older new reposts can be missing.
5. Report the rows in `.new` as "new since the last check". Then add every row of the run to the baseline, older reposts included:

   ```bash
   jq -s 'add | unique_by(.repostId)' seen.json items.json > seen.tmp && mv seen.tmp seen.json
   ```

## Use case 5: Save the photos and videos

The dataset holds links, not files, and the links expire. Download right after the run.

1. Run with the number of posts to save:

   ```json
   { "profiles": ["@tiktok"], "maxItemsPerProfile": 20 }
   ```

2. Download every image of the photo posts, in order:

   ```bash
   mkdir -p media
   jq -r '.[] | .repostId as $id | .media.images[]? | [$id, .position, .url] | @tsv' items.json |
   while IFS=$'\t' read -r id position url; do
     curl -fsSL "$url" -o "media/$id-$position.jpg" || echo "failed: $id image $position" >&2
   done
   ```

3. Download the videos:

   ```bash
   jq -r '.[] | select(.media.videoUrl) | [.repostId, .media.videoUrl] | @tsv' items.json |
   while IFS=$'\t' read -r id url; do
     curl -fsSL "$url" -o "media/$id.mp4" || echo "failed: $id video" >&2
   done
   ```

4. List the posts with no media link in the row, and give the user the `repostUrl` of each, because steps 2 and 3 pass over them:

   ```bash
   jq -r '.[] | select((.media.images or .media.videoUrl) | not) | .repostUrl' items.json
   ```

5. Run `file media/*`. A file that is HTML or empty is an error page, not media. Video links open only from the US, so videos can fail on a machine in another country; give the user the `repostUrl` for those.
6. Keep `items.json` beside the files. It links each file name to its caption and creator, which the user needs to give credit.

## Gotchas

- `createdAt` is when the original post was made. No field shows when the profile reposted it.
- A row with `media.images` is a photo post. A row without it is a video when `media` has `videoUrl`, `durationSeconds`, `width`, or `height`. A row with none of these can be a photo post whose image links were not available, so call its type unknown. The `/video/` in `repostUrl` proves nothing, because photo posts have it too.
- Optional fields are left out of the row, not set to null or 0. This includes counts, `bio`, `bioLink`, and `music`.
- `maxItemsPerProfile` counts reposts after the follower filter. A narrow range can make the Actor read the whole Reposts tab, which takes longer.
- With a follower limit set, a repost with no known follower count is dropped.
- Short share links such as `https://vm.tiktok.com/...` are skipped as invalid. Use the handle.
- `sourceProfile` is the exact text you submitted. Write each profile the same way in every run, or the same account looks like two.
- `hashtags` have no `#`, and `tags` are the handles mentioned in the caption.
- When `music.isOriginal` is false, `music.creator.username` is an artist name, not a TikTok handle.
