---
name: naver-place-reviews
description: "Collects public visitor reviews, star ratings, place summaries, and blog or cafe posts from Naver Place (Naver Map) listings in Korea through an Apify Actor. Use when a user wants to read or analyze Naver reviews of a restaurant, cafe, shop, or clinic, compare Korean local businesses in an area by rating and review counts, watch a place for new Naver reviews, or find Naver Blog posts about a place."
---

# Naver Place Reviews

Runs the Apify Actor `maximedupre~naver-place-reviews` with `curl`. It needs the `APIFY_TOKEN` environment variable and no Naver login.

Each run is billed to the token owner: a start fee, plus a fee for each saved row. Three defaults decide the bill, so set them on purpose:

- `maxReviewsPerPlace`: omitted or `0` means **all** reviews, which can be thousands per place. Set a number unless the user wants everything.
- `includeBlogAndCafePosts`: defaults to `true`, and posts have no count limit. Set `false` unless the user wants posts.
- Every place read gets one summary row, charged again on each run.

For rates, read the [pricing tab](https://apify.com/maximedupre/naver-place-reviews/pricing?fpr=qn4m5w). To cap the spend of a run, add `?maxTotalChargeUsd=<amount>` to the start URL. A capped run can end `SUCCEEDED` with partial results.

## Run the Actor

1. Write the JSON input of the use case to `input.json`.
2. Start the run and keep its ids:

```sh
curl -sS -X POST 'https://api.apify.com/v2/acts/maximedupre~naver-place-reviews/runs' \
  -H "Authorization: Bearer $APIFY_TOKEN" -H 'Content-Type: application/json' \
  --data @input.json | jq 'if .data then .data | {id, defaultDatasetId, status} else .error end'
```

An `error` object means no run started, for example because of a bad token or input that breaks the input schema. Stop, and fix what its `message` names.

3. Poll until `status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Large runs take long, so keep polling.

```sh
curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
  -H "Authorization: Bearer $APIFY_TOKEN" | jq '.data | {status, statusMessage}'
```

4. Fetch the rows. A run that did not succeed can still hold rows.

```sh
curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" > items.json
```

5. Read the run log for warnings, because `SUCCEEDED` can mean that some or all places were not read:

```sh
curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN" | grep -E 'Processing continues|results are incomplete'
```

## Choose the places

One run uses one `findPlacesBy` value. Fields of the other ways are ignored.

| The user has | `findPlacesBy` | Field |
| --- | --- | --- |
| Naver Place links (map.naver.com, m.place, pcmap.place, naver.me) | `placeLinks` | `[{"url": "..."}]` |
| Place IDs (the number in a place link) | `placeIds` | `["2097258400"]` |
| Exact business names | `businessNames` | `["오몬자"]` |
| An area and a category | `searchKeywords` | `["강남역 일식"]`, with optional `maxPlacesPerKeyword` |

Prefer a link or ID. A business name matches only the same name (spaces aside) near the top of Naver's search, and takes the first of several namesakes, so check `placeAddress` in the result. Write names and keywords in Korean, as Naver shows them.

For other fields, read the [input schema](https://apify.com/maximedupre/naver-place-reviews/input-schema?fpr=qn4m5w).

## Read the rows

The dataset mixes row types. Split on `recordType`:

- `review`: `reviewText`, `starRating`, `visitedOn`, `writtenOn`, `visitCount`, `visitTags`, `reviewKeywords[].name` and `.englishName`, `menuItems`, `ownerReply`, `photoUrls`, `videos`.
- `placeSummary`: `averageRating`, `totalReviewCount`, `fiveStarCount` to `oneStarCount`, `blogReviewCount`, `placeKeywords`, `reviewThemes`, `mentionedMenuItems`, `placeMenu`, `placePhone`, `placeAddress`, `placeCoordinates`.
- `post`: `postTitle`, `postUrl`, `publishedOn`, `postText`, `postExcerpt`, `matchSource`, `selfPaid`.

Join rows of one place on `placeId`. For example, the reviews as compact lines:

```sh
jq -c '.[] | select(.recordType == "review") | {placeName, starRating, visitedOn, reviewText}' items.json
```

## Analyze the reviews of a place

For "what do visitors say about this place": praise, complaints, popular dishes.

1. Choose the places.
2. Set a review limit that fits the question. A few hundred newest reviews show recent sentiment.
3. Run with this input:

```json
{
  "findPlacesBy": "placeLinks",
  "placeLinks": [{ "url": "https://map.naver.com/p/entry/place/2097258400" }],
  "maxReviewsPerPlace": 200,
  "includeBlogAndCafePosts": false
}
```

4. Take overall numbers from the `placeSummary` row, which covers the whole place. Take quotes and complaints from the `review` rows, and say how many you read.

Options: `visitedSince` (`"YYYY-MM-DD"`, filters by visit date) for a period, `photoReviewsOnly` for reviews with photos or videos, `reviewOrder` of `newestFirst` (default, by visit date) or `recommended`.

## Compare places in an area

For shortlists, competitor benchmarks, and lead lists. Summaries alone are the cheapest run: one row per place.

1. Pick keywords that join an area and a category.
2. Turn off reviews and posts:

```json
{
  "findPlacesBy": "searchKeywords",
  "searchKeywords": ["강남역 일식"],
  "maxPlacesPerKeyword": 20,
  "includeVisitorReviews": false,
  "includeBlogAndCafePosts": false
}
```

3. Compare `averageRating` together with `totalReviewCount`, `placeKeywords`, and `reviewThemes`. `sourceRank` is the position in Naver's search list.
4. To read reviews of the best candidates, start a second run with their `placeId` values in `placeIds`.

A place found by several keywords appears once, under one `searchKeyword`.

## Watch places for new reviews

For repeat checks, such as a daily reputation watch.

1. Use the same input on every run:

```json
{
  "findPlacesBy": "placeIds",
  "placeIds": ["2097258400"],
  "onlyNewReviews": true,
  "maxReviewsPerPlace": 50,
  "includeBlogAndCafePosts": false
}
```

2. Treat the first run of a place as the baseline: it returns up to the limit of existing reviews, not new ones.
3. On later runs, report the `review` rows. A place with no `review` rows has nothing new when the log says `No visitor reviews of "..." matched the selected options`, which is expected here. It is unknown when the log says that the place or its reviews were not read, such as `Could not read`, `Could not find`, or `Naver did not`.
4. To run on a schedule, use the user's own scheduler or an Apify schedule. The Actor sends no alerts.

The memory of seen reviews is per place and per Apify account, and every run with reviews on updates it. An extra run on a watched place can therefore hide its reviews from the next check. After the baseline, new reviews beyond the limit come on the next run.

## Find blog and cafe posts about a place

For blogger coverage, marketing research, and reading long write-ups.

1. Choose the places.
2. Turn off reviews and keep posts on:

```json
{
  "findPlacesBy": "businessNames",
  "businessNames": ["홍백당 역삼점"],
  "includeVisitorReviews": false,
  "includeBlogAndCafePosts": true
}
```

3. The default reads the posts on the place's blog tab, and Naver lists only a limited number there. For wider coverage, add `"includeBlogPostsByPlaceName": true`. It can cost much more, and rows with `matchSource: "foundByPlaceName"` can be about another branch or a namesake, so check them before counting them.
4. Add `"selfPaidBlogPostsOnly": true` when the user wants only posts that Naver marks as paid by the writer (내돈내산), which drops cafe articles.

## Gotchas

- Input that passes the input schema but gives nothing usable, such as an empty list for the chosen `findPlacesBy`, ends as `SUCCEEDED` with zero rows. Read `statusMessage`.
- `FAILED` with "Naver did not respond" is a source outage. Run again later.
- Any field can be missing when Naver shows no value. `reviewText` is absent for rating-only or keyword-only reviews.
- `totalReviewCount` is Naver's own count, not the number of rows in the run.
- Video links expire at `videos[].videoUrlExpiresAt`, so download them early.
- Deleted or hidden reviews are not reported, and text is not translated.

Actor page: [Naver Place Reviews](https://apify.com/maximedupre/naver-place-reviews?fpr=qn4m5w). HTTP API details: [API tab](https://apify.com/maximedupre/naver-place-reviews/api?fpr=qn4m5w).
