---
name: wechat-article-scraper
description: "Finds and reads public WeChat Official Account (公众号) articles with an Apify Actor, returning titles, account names, dates, links, full text, Markdown, and read and like counts where available. Use when the user wants to search WeChat or Sogou WeChat for a keyword, brand, or topic, extract text from mp.weixin.qq.com article or album links, monitor new WeChat articles, or compare WeChat article engagement for China market research."
---

# WeChat article scraper

Runs the Apify Actor [`maximedupre/wechat-article-scraper`](https://apify.com/maximedupre/wechat-article-scraper?fpr=qn4m5w) to search public WeChat Official Account articles or read article and album links. No WeChat login is needed. Runs cost money on the user's Apify account, so always set `maxItems`: without it the run collects every available result.

Pick the use case:

- [Find articles about a topic or brand](#find-articles-about-a-topic-or-brand)
- [Read known article links](#read-known-article-links)
- [Get only new articles on repeat runs](#get-only-new-articles-on-repeat-runs)
- [Compare article engagement](#compare-article-engagement)
- [Collect a WeChat album](#collect-a-wechat-album)

## Run the Actor

Every use case runs this way. It needs the `APIFY_TOKEN` environment variable.

1. Start the run with the use case's input as the JSON body. `maxTotalChargeUsd` caps the spend; set it to the user's budget.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~wechat-article-scraper/runs?maxTotalChargeUsd=1" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"findBy":"keywords","keywords":["人工智能"],"maxItems":3}'
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. `waitForFinish=60` holds each request for up to 60 seconds.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the rows. `html` and `markdown` repeat the article body, so omit what the task does not need to save context.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json&omit=html,markdown" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. If the rows are empty or fewer than expected, read the run's `data.statusMessage` and its log before changing the input. A run with invalid input still ends as `SUCCEEDED` with no rows, and the log names skipped links and filtered-out searches.

   ```bash
   curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

A `FAILED`, `ABORTED`, or `TIMED-OUT` run can still hold saved rows, so fetch them before starting another run.

`findBy` is required and decides which list is read: `keywords`, `articleLinks`, `searchUrls`, or `albumLinks`. The other lists are ignored. Link lists hold objects, such as `[{"url":"..."}]`. All input fields are on the [input schema tab](https://apify.com/maximedupre/wechat-article-scraper/input-schema?fpr=qn4m5w).

Rows always have `title` and `articleUrl`. Common other fields are `accountName`, `publishedAt`, `summary`, `text`, `permanentUrl`, `articleId`, and `discoveryInput` (the keyword or link behind the row). Optional fields are absent when the source does not provide them.

## Find articles about a topic or brand

1. Write `keywords` in Chinese where possible, because most WeChat articles are Chinese. Include the Chinese name of a brand.
2. Choose `sortBy`:
   - `searchOrder` (default): broader matching with a `summary`, but a limited set of results per keyword.
   - `newest`: for recent coverage. It matches words in titles only, covers only some articles, returns no `summary`, and gives up to 2,000 results per keyword.
3. Add only the filters the user asked for: `publishedAfter` (`YYYY-MM-DD` or a period such as `7 days`), `publishedBefore`, `includeWords`, `excludeWords`, `onlyFromAccounts`, `excludeAccounts`, `postType` (`articles` or `picturePosts`). Dates use China time (UTC+8).
4. Set `maxItems` for the whole run, and `maxItemsPerKeyword` so one keyword does not use up the total.
5. Run the Actor, then report title, account, date, and link. Prefer `permanentUrl` when present, because search links expire.

```json
{
  "findBy": "keywords",
  "keywords": ["比亚迪", "BYD"],
  "sortBy": "newest",
  "publishedAfter": "30 days",
  "maxItemsPerKeyword": 10,
  "maxItems": 20
}
```

If the user already has a Sogou WeChat search URL, send it instead. A `page` parameter in the URL sets where results start, and `sortBy` does not apply.

```json
{
  "findBy": "searchUrls",
  "searchUrls": [{ "url": "https://weixin.sogou.com/weixin?type=2&query=%E6%AF%94%E4%BA%9A%E8%BF%AA" }],
  "maxItems": 10
}
```

## Read known article links

1. Put each `https://mp.weixin.qq.com/s...` link in `articleLinks`. Keep the whole link, including its query parameters, because a shortened long link can stop opening.
2. Set `textPassageSize` if the text will be chunked for retrieval; rows then also have `passages`.
3. Set `maxItems` to at least the number of links, and `maxTotalChargeUsd` high enough for all of them. Links beyond either limit are not read.
4. Run the Actor. To get Markdown or HTML, remove that name from `omit`.
5. Match rows to links with `discoveryInput`, not by order, and tell the user which links have no row. The log explains unsupported, removed, or unreadable links. It has no line for a link cut off by a limit, or for a second link to an article that is already saved.

```json
{
  "findBy": "articleLinks",
  "articleLinks": [{ "url": "https://mp.weixin.qq.com/s?__biz=MjM5MjAxNDM4MA%3D%3D&mid=2666175294&idx=1&sn=d7d31a918bdadef9091b83ce952b7cfe&chksm=bdb2f27d8ac57b6bc8c6caf8940417ed6817b3314268ae50a908200c9969dc6d0cc146e3f930" }],
  "textPassageSize": 1000,
  "maxItems": 1
}
```

Date, word, account, post type, minimum count, and monitoring settings are ignored for article links.

## Get only new articles on repeat runs

Read [references/monitoring.md](references/monitoring.md) before the first monitoring run, or when a run returns fewer or more articles than expected.

1. Build the input as in [Find articles about a topic or brand](#find-articles-about-a-topic-or-brand) and use `sortBy: "newest"`.
2. Set `monitoring` to `newOnly`.
3. Run the Actor. The first run returns matches that no earlier monitoring run has saved, up to `maxItems`, so it can be short or empty.
4. Repeat the same input later. No rows means nothing new was found, if the log shows no problem. For unattended repeats, use an Apify schedule.

```json
{
  "findBy": "keywords",
  "keywords": ["新能源汽车"],
  "sortBy": "newest",
  "monitoring": "newOnly",
  "maxItems": 20
}
```

## Compare article engagement

1. Set `includeEngagementCounts` to `true`. It adds a charge for each article whose counts are saved.
2. To rank a topic, use `sortBy: "mostLiked"`, which has the same coverage limits as `newest`. For other inputs, keep their order and sort the rows yourself.
3. Use `minimumReads` or `minimumLikes` only if the user wants a threshold. They also drop articles whose counts are unavailable, and they need `includeEngagementCounts`.
4. Run the Actor and compare `readCount`, `likeCount`, `wowCount`, `shareCount`, `favoriteCount`, and `commentCount`.
5. State the limits with the results: a missing count is unknown rather than zero, counts may be over a month old, new articles can show `0`, and `100001` reads or shares means more than 100,000.

```json
{
  "findBy": "keywords",
  "keywords": ["露营"],
  "sortBy": "mostLiked",
  "includeEngagementCounts": true,
  "maxItems": 10
}
```

## Collect a WeChat album

1. Put each album link (`https://mp.weixin.qq.com/mp/appmsgalbum?...album_id=...`) in `albumLinks`. A row from another run can supply one in `album.url`.
2. Set `maxItems` to the number of articles wanted. Date, word, and account filters also work here.
3. Run the Actor and order rows by `albumPosition` within each `discoveryInput`.

```json
{
  "findBy": "albumLinks",
  "albumLinks": [{ "url": "https://mp.weixin.qq.com/mp/appmsgalbum?__biz=MjM5MDk1NzQzMQ%3D%3D&action=getalbum&album_id=3891309284654579720" }],
  "maxItems": 10
}
```

## Gotchas

- Coverage is partial. The Actor cannot list every article of an account or all of WeChat. `onlyFromAccounts` filters search results by exact account name; it does not fetch an account's history.
- A search row can lack `text` when the article page is not accessible. It is still saved and charged.
- Search can return related articles without the exact keyword. Add `includeWords` when a word must appear in the title or summary.
- The same article is saved once per run, under the first keyword or link that found it.
- Comments are rarely available: `includeComments` returns at most one featured comment, only on picture posts listed in a hashtag topic feed, at an extra charge.
- For current prices, see the [pricing tab](https://apify.com/maximedupre/wechat-article-scraper/pricing?fpr=qn4m5w). For client libraries and other endpoints, see the [API tab](https://apify.com/maximedupre/wechat-article-scraper/api?fpr=qn4m5w).
