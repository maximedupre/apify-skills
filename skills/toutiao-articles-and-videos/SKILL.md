---
name: toutiao-articles-and-videos
description: "Gets Toutiao (今日头条) articles, videos, short videos, and 微头条 posts by keyword, profile, or link, with full text, author, publish time, engagement counts, and video file links, plus comments and replies, by running an Apify Actor. Use when the user wants Toutiao keyword or date-range search, a Toutiao creator's published content, full text or video files of Toutiao links, or Toutiao reader comments for Chinese media monitoring or audience research."
metadata:
  actor: "maximedupre/toutiao-articles-and-videos"
---

# Toutiao 今日头条 Scraper - Articles, Videos & Comments

Runs the Apify Actor `maximedupre~toutiao-articles-and-videos` with curl. It needs no Toutiao account. Store page: [Toutiao scraper](https://apify.com/maximedupre/toutiao-articles-and-videos?fpr=qn4m5w).

Requires the `APIFY_TOKEN` environment variable. Every input field is on the [input schema tab](https://apify.com/maximedupre/toutiao-articles-and-videos/input-schema?fpr=qn4m5w). For cost questions, see the [pricing tab](https://apify.com/maximedupre/toutiao-articles-and-videos/pricing?fpr=qn4m5w): the Actor charges per saved row and per reply. Run options are on the [API tab](https://apify.com/maximedupre/toutiao-articles-and-videos/api?fpr=qn4m5w).

## Run the Actor

1. Start the run with the input of the use case. Save `data.id` and `data.defaultDatasetId` from the response.
   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~toutiao-articles-and-videos/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d '{"resultType":"articlesAndVideos","findBy":"search","searchKeywords":["人工智能"],"maxResults":20}'
   ```
2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Wait 10 seconds between polls.
   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
3. Fetch the rows.
   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
4. Done when the status is terminal and the dataset is fetched. On a status other than `SUCCEEDED`, see Gotchas.

Content rows (`type` = `content`): `id`, `url`, `contentType` (`article`, `video`, `shortVideo`, `weitoutiao`), `title`, `summary`, `content` (full text), `coverUrl`, `imageUrls`, `publishedAt`, `durationSeconds`, `videoFiles` (`url`, `urlExpiresAt`, `quality`, `width`, `height`, `sizeBytes`), `readCount`, `playCount`, `likeCount`, `commentCount`, `shareCount`, `author` (`name`, `userId`, `avatarUrl`, `description`, `isVerified`, `verificationInfo`), `rank`, `input`.

Comment rows (`type` = `comment`): `id`, `contentId`, `text`, `publishedAt`, `ipLocation`, `likeCount`, `replyCount`, `author` (`name`, `userId`, `avatarUrl`), `replies` (only with `includeReplies`).

## Use case 1: Keyword monitoring in a date range

Goal: find what Toutiao published about a topic, brand, or event in a period.

1. Set `findBy` to `search`. Put each keyword in `searchKeywords`; each keyword is a separate search. Write keywords in Chinese, because Toutiao content is Chinese.
2. Set `publishedFrom` and `publishedTo` (`YYYY-MM-DD`) to limit the period.
3. Group the rows by `input` (the keyword) and `contentType`. Rank by `readCount` or `likeCount` to find the most-read items.

```json
{"resultType":"articlesAndVideos","findBy":"search","searchKeywords":["新能源汽车","比亚迪"],"publishedFrom":"2026-11-01","publishedTo":"2026-11-30","maxResults":100}
```

## Use case 2: Creator or competitor content audit

Goal: list what one Toutiao account published and how each item performed.

1. Set `findBy` to `profile` and put the profile links in `profileUrls` (format `https://www.toutiao.com/c/user/token/...`).
2. Optionally set `profileContentType` (`article`, `video`, `shortVideo`, `weitoutiao`) or `profileSearch` (a keyword inside that profile). The date fields have no effect here, so filter rows on `publishedAt` yourself.
3. Summarize output per `contentType`: count, average `readCount`/`playCount`, and top items by `likeCount`.

```json
{"resultType":"articlesAndVideos","findBy":"profile","profileUrls":[{"url":"https://www.toutiao.com/c/user/token/MS4wLjABAAAA3KU9ifwN12G41E6PJRpZgIfzVrXWQ4WPF66ns54c0uw/"}],"profileContentType":"video","maxResults":50}
```

## Use case 3: Full text or video files of known links

Goal: get the clean text, images, or downloadable video of specific Toutiao items.

1. Set `findBy` to `links` and put article or video links, or bare IDs, in `startUrls`.
2. Read `content` for text and `imageUrls` for images. For video, pick the `videoFiles` entry with the wanted `quality` and download its `url` before `urlExpiresAt`.

```json
{"resultType":"articlesAndVideos","findBy":"links","startUrls":["https://www.toutiao.com/article/7300000000000000000/","7718581749685256767"]}
```

## Use case 4: Reader reaction from comments

Goal: see how readers react to a story: themes, sentiment, and where commenters are.

1. Set `resultType` to `comments` and put the article or video links or IDs in `startUrls`.
2. Set `includeReplies` to `true` when the discussion threads matter. `maxRepliesPerComment` limits replies per comment (`0` = all).
3. Rank comments by `likeCount`, group by `ipLocation` for a regional view, and summarize recurring themes from `text`.

```json
{"resultType":"comments","startUrls":["https://www.toutiao.com/article/7300000000000000000/"],"includeReplies":true,"maxRepliesPerComment":10,"maxResults":200}
```

## Gotchas

- `maxResults` empty or `0` means all available rows, and each row costs money. Set a limit on the first run.
- `maxResults` counts rows only. Replies sit inside their comment row, do not count toward it, and are charged one by one; `maxRepliesPerComment` is the cap for them.
- Fields for other choices are ignored: `searchKeywords` works only with `findBy` `search`, `profileUrls` only with `profile`, and the `comments` result type reads only `startUrls` and the reply fields.
- Toutiao leaves out some fields for some items (for example `playCount`, `durationSeconds`, `imageUrls`). The row then has no such field; treat it as unknown, not as zero.
- `videoFiles.url` links expire at `urlExpiresAt`. To get a fresh link, run the Actor again with the same item.
- A `SUCCEEDED` run with an empty dataset means Toutiao found nothing for that input. Try a broader keyword, a wider date range, or check the link.
- On `FAILED`, `ABORTED`, or `TIMED-OUT`, read the cause with `GET https://api.apify.com/v2/actor-runs/<runId>/log`. Rows saved before the stop are still in the dataset; fetch them before a retry.
