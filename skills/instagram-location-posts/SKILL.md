---
name: instagram-location-posts
description: "Collects public Instagram posts tagged at places, found by location URL or ID, place name, coordinates, or city, with captions, engagement counts, media links, creator details, and place data. Use when the user wants to see what people post at a venue or landmark, find creators who tag a location or city, compare places by Instagram engagement, gather photos and Reels from a place, or list the places in an area with their Instagram activity. No Instagram login needed."
---

# Instagram Location Posts Scraper

Runs the Apify Actor [maximedupre/instagram-location-posts](https://apify.com/maximedupre/instagram-location-posts?fpr=qn4m5w). One dataset item is one public post tagged at a place. It needs `curl`, `jq`, and an Apify API token in `APIFY_TOKEN`.

Runs cost money: a run start charge, one charge per saved post, and an extra charge for place details. Each run charges every post it saves, including posts an earlier run already saved. See the [pricing tab](https://apify.com/maximedupre/instagram-location-posts/pricing?fpr=qn4m5w). Always set `maxItems` or `maxPostsPerLocation`, because without a limit the Actor saves every available post.

## Run the Actor

Every use case below writes `input.json`, then follows these steps in the same directory. The steps pass the run id and result through files, so each one works in a new shell.

1. Start the run. To cap the spend, add `?maxTotalChargeUsd=<amount>` to this URL.

   ```bash
   rm -f start.json run_id run.json
   curl -sS --fail-with-body -X POST \
     "https://api.apify.com/v2/acts/maximedupre~instagram-location-posts/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     --data @input.json -o start.json
   if ID=$(jq -er '.data.id' start.json); then echo "$ID" | tee run_id; else cat start.json; false; fi
   ```

   If no run id is printed, stop and fix the printed error before going on.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. A large run can take longer than one shell command may last. If the loop is cut off, run this step again, not step 1.

   ```bash
   RUN_ID=$(cat run_id)
   while :; do
     curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" \
       -H "Authorization: Bearer $APIFY_TOKEN" -o run.json
     if jq -e '.error' run.json >/dev/null; then cat run.json; break; fi
     case $(jq -r '.data.status' run.json) in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 5
   done
   jq '.data | {status, statusMessage, defaultDatasetId}' run.json
   ```

   If the API returns an error instead of a run, fix its cause, then run this step again.

3. Fetch the posts. A run that did not succeed can still hold saved, charged posts, so fetch them in every case.

   ```bash
   DATASET_ID=$(jq -r '.data.defaultDatasetId' run.json)
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > posts.json
   jq 'length' posts.json
   ```

4. Read the run log. A `SUCCEEDED` run can still have skipped or only partly read some entries and places, and invalid input ends `SUCCEEDED` with zero posts. The warnings in the log say which and why. Tell the user about each one.

   ```bash
   curl -sS "https://api.apify.com/v2/logs/$(cat run_id)" \
     -H "Authorization: Bearer $APIFY_TOKEN" | grep '⚠️'
   ```

## Choose places

`findPostsBy` picks one way to find places. Only the fields of that way are used.

| `findPostsBy` | Place field | Example value |
| --- | --- | --- |
| `location` (default) | `locationUrlOrId` | `["213131048"]` or full `https://www.instagram.com/explore/locations/...` URLs |
| `placeName` | `placeNames` | `["Eiffel Tower"]`; add `"exactNameMatch": true` to drop near matches |
| `coordinates` | `coordinates` | `[{"latitude": 48.8584, "longitude": 2.2945}]` |
| `city` | `cities` | `[{"city": "Berlin", "country": "Germany"}]` |

Prefer `location` when the user has a URL or ID, because a name can match several places. For the other three ways, `maxPlacesPerSearch` (default 5) sets how many places each name, point, or city yields: at most 30 for names and coordinates, 1,000 for cities.

For filters and every other field, read the [input schema tab](https://apify.com/maximedupre/instagram-location-posts/input-schema?fpr=qn4m5w). For HTTP details, see the [API tab](https://apify.com/maximedupre/instagram-location-posts/api?fpr=qn4m5w).

## Track recent posts at a venue

For reviewing what visitors share at the user's venue, an event space, or a competitor.

1. Get the location URL or ID. If the user only has a name, use `placeName` with `"exactNameMatch": true`, and check `location.name` and `location.address` in the result.
2. Write `input.json`. `publishedAfter` takes a date (`2026-01-31`) or a window (`7 days`, `2 months`).

   ```json
   {
     "findPostsBy": "location",
     "locationUrlOrId": ["https://www.instagram.com/explore/locations/213131048/berlin-germany/"],
     "postSelection": "recent",
     "publishedAfter": "7 days",
     "maxItems": 50
   }
   ```

3. [Run the Actor](#run-the-actor).
4. Summarize `caption`, `publishedAt`, and engagement, newest first, and link each `postUrl`.
5. For repeated checks, keep the `postId` values already reported and report only new ones.

## Find creators who post at a place

For shortlisting local creators or verified accounts for outreach or partnerships.

1. Pick the places. A `city` search covers creators across many places.
2. Write `input.json`. Add `"verifiedCreatorsOnly": true` or `minimumLikes` only if the user asks, because strict filters can leave very few posts.

   ```json
   {
     "findPostsBy": "city",
     "cities": [{"city": "Berlin", "country": "Germany"}],
     "maxPlacesPerSearch": 10,
     "maxPostsPerLocation": 20,
     "maxItems": 200
   }
   ```

3. [Run the Actor](#run-the-actor).
4. Group the posts by creator:

   ```bash
   jq 'group_by(.creator.username) | map({
     username: .[0].creator.username,
     followers: (map(.creator.followersCount) | max),
     verified: .[0].creator.isVerified,
     posts: length,
     places: (map(.location.name) | unique),
     postUrls: map(.postUrl)
   }) | sort_by(-(.followers // 0))' posts.json
   ```

5. Report the shortlist.

## Compare places by engagement

For choosing between venues, neighborhoods, or landmarks.

1. Collect the location URLs or IDs of the places to compare.
2. Write `input.json`. Limit with `maxPostsPerLocation` so each place gets the same sample size. `maxItems` alone fills up with the first places and leaves none for the rest.

   ```json
   {
     "findPostsBy": "location",
     "locationUrlOrId": ["213131048", "233688973339148"],
     "postSelection": "recent",
     "maxPostsPerLocation": 30
   }
   ```

3. [Run the Actor](#run-the-actor).
4. Compute per-place figures. Medians resist one viral post.

   ```bash
   jq 'def median: map(values) | sort | .[length / 2 | floor];
   group_by(.location.id) | map({
     place: .[0].location.name,
     posts: length,
     medianLikes: (map(.likesCount) | median),
     medianComments: (map(.commentsCount) | median),
     oldest: (map(.publishedAt | values) | min),
     newest: (map(.publishedAt | values) | max)
   })' posts.json
   ```

5. Report the figures with each sample size and date span. A short span for the same number of recent posts means a busier place.

## Gather popular photos and videos from a place

For content research, mood boards, and seeing which formats work at a spot.

1. Choose the places and formats. The example includes every format. Add `mediaTypes` only if the user wants some of `photo`, `video`, `reel`, and `carousel`; for all videos, pass both `video` and `reel`.
2. Write `input.json`. `popular` sets `rank`, the post's position in the place's popular feed.

   ```json
   {
     "findPostsBy": "placeName",
     "placeNames": ["Eiffel Tower"],
     "maxPlacesPerSearch": 1,
     "postSelection": "popular",
       "maxItems": 20
   }
   ```

3. [Run the Actor](#run-the-actor).
4. If the user wants files, download them now, because media links expire (see the `...ExpiresAt` fields).

   ```bash
   mkdir -p media
   jq -r '.[] | .postId as $id
     | ([.] + (.carouselItems // []))[]
     | (.videoUrl // .imageUrls[0]? // empty) as $url
     | [$id, (.position // 0), (if .videoUrl then "mp4" else "jpg" end), $url] | @tsv' posts.json |
   while IFS=$'\t' read -r id position ext url; do
     curl -sS --fail -o "media/$id-$position.$ext" "$url"
   done
   ```

5. Report the posts by `rank`, with `postUrl`, creator, and counts.

## List the places in an area with their Instagram activity

For local market research and business lists around a map point or in a city. A place appears only if at least one of its posts is saved, so this is not a full business directory.

1. Use `coordinates` for places near a point, or `city` for a whole city.
2. Write `input.json` with one post per place. Add `"includePlaceDetails": true` only if the user needs website, description, or opening hours.

   ```json
   {
     "findPostsBy": "coordinates",
     "coordinates": [{"latitude": 52.52, "longitude": 13.405}],
     "maxPlacesPerSearch": 30,
     "maxPostsPerLocation": 1
   }
   ```

3. [Run the Actor](#run-the-actor).
4. Build one row per place:

   ```bash
   jq 'map(.location + {latestSeenPost: .publishedAt}) | unique_by(.id)
     | sort_by(-(.postsCount // 0))' posts.json
   ```

5. Report name, category, address, phone, any requested website, description, or opening hours, and `postsCount`, which is Instagram's own total for the place. The one saved post is a sample and may not be the newest.

## Gotchas

- A `FAILED` run with "Instagram could not be read right now" is temporary. Retry later.
- Date and engagement filters are applied while reading the feed. With rare matches, the Actor reads far back through a busy place, so the run is slow even with a small limit.
- A missing field means Instagram did not provide it. Treat it as unknown, not zero or false. `likesCount` is absent when `likeAndViewCountsDisabled` is true.
- `minimumPlays` above 0 removes all photos and carousels.
- `sharesCount` on photos and carousels can be missing for older posts. Raise `maxProfilePagesPerCreator` (default 5) if the user needs it.
- A post found under several places or searches is saved once, with the first match in `searchInput` and `location`.
- A city may be missing from a large country, because Instagram lists only up to 1,000 cities per country. Use `coordinates` instead. Write the country as shown at https://www.instagram.com/explore/locations/.
