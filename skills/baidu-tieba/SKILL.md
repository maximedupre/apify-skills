---
name: baidu-tieba
description: "Scrapes Baidu Tieba (百度贴吧) threads from forums, keyword searches, thread links, user profiles, and hot topics, with text, author, forum stats, counts, images, video, and optional replies and sub-replies (楼中楼). Use when an agent needs Chinese forum posts or discussions from tieba.baidu.com, such as monitoring a 贴吧 forum, searching Tieba for a brand or keyword, exporting a thread with its replies, or collecting a user's posts."
---

# Baidu Tieba Scraper

Runs the Apify Actor `maximedupre~baidu-tieba` through the Apify API with plain curl. One dataset row is one thread. Replies are nested inside the thread row when `includeReplies` is on.

- Store page: https://apify.com/maximedupre/baidu-tieba?fpr=qn4m5w
- Every input field: https://apify.com/maximedupre/baidu-tieba/input-schema?fpr=qn4m5w
- Cost per thread and per reply: https://apify.com/maximedupre/baidu-tieba/pricing?fpr=qn4m5w
- API reference: https://apify.com/maximedupre/baidu-tieba/api?fpr=qn4m5w

## Run protocol

Every use case below uses these three steps. The `APIFY_TOKEN` environment variable must hold an Apify API token (get one at https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Start the run with the use case input saved as `input.json`:

   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~baidu-tieba/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.

2. Poll the run every 10 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   Runs with replies on or with no limits can take many minutes. Keep polling; there is no client time limit.

3. Fetch the rows:

   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

`findBy` selects the source: `forum`, `search`, `thread`, `user`, or `topic`. The Actor reads only the fields of the selected source and ignores the others. Always set `maxItems`: an empty or `0` value means no limit, and each thread and reply is a paid event.

## Use case 1: Monitor a forum

Get the newest or most active threads of one or more 贴吧 forums.

1. Put forum names (such as `李毅`) or forum links in `forums`.
2. Pick `forumTab`: `all`, `featured` (精品 only), `popular`, `latest`, `video`, or the exact name of a custom tab on the forum page.
3. Pick `forumSort`: `lastReply` for active threads or `newest` for new threads.
4. Set `maxThreadsPerSource` and `maxItems`, then run the protocol.

```json
{
  "findBy": "forum",
  "forums": ["李毅"],
  "forumTab": "all",
  "forumSort": "newest",
  "maxThreadsPerSource": 50,
  "maxItems": 50
}
```

Each row also holds `forum.memberCount`, `forum.postCount`, and `forum.threadCount`, so a small run (`maxItems: 1`) is enough to compare forum sizes.

## Use case 2: Search Tieba for a keyword or brand

1. Put each keyword in `searchQueries`. Each keyword runs its own search.
2. Pick `searchSort`: `relevance`, `latest`, or `oldest`.
3. To search in one forum only, set `searchForum` to the forum name.
4. Optional: narrow with `includeWords`, `excludeWords`, and `minReplies`. They match the title and opening text.
5. Run the protocol. The `input` field of each row names the keyword that found it.

```json
{
  "findBy": "search",
  "searchQueries": ["小米汽车", "比亚迪"],
  "searchSort": "latest",
  "excludeWords": ["广告"],
  "minReplies": 5,
  "maxThreadsPerSource": 30,
  "maxItems": 60
}
```

## Use case 3: Export threads with their replies

Use this for sentiment or discussion analysis of known threads.

1. Put thread links (`https://tieba.baidu.com/p/<id>`) or bare thread IDs in `threads`.
2. Set `includeReplies` to `true`.
3. Set `maxRepliesPerThread`. The default is 20; `0` gets all replies and sub-replies, which can cost much more on long threads.
4. Pick `replySort`: `oldest`, `latest`, or `popular`.
5. Set `maxItems` to the number of threads you give, so a long list cannot run unbounded.
6. Run the protocol. Replies are in `replies[]`, and sub-replies in `replies[].subReplies[]`.

```json
{
  "findBy": "thread",
  "threads": ["https://tieba.baidu.com/p/9176884688"],
  "includeReplies": true,
  "maxRepliesPerThread": 0,
  "replySort": "oldest",
  "maxItems": 1
}
```

`includeReplies` works with every `findBy` value, not only `thread`.

## Use case 4: Collect posts of a user

1. Put profile links in `userUrls` as objects with a `url` key. A link holds `id=` (such as `https://tieba.baidu.com/home/main?id=tb.1.xxx`) or `un=` (user name).
2. Set `maxThreadsPerSource` and `maxItems`, then run the protocol.

```json
{
  "findBy": "user",
  "userUrls": [{ "url": "https://tieba.baidu.com/home/main?id=tb.1.a2e8f0d9.i_8adbDZsZnCXyDdZuiUkg" }],
  "maxThreadsPerSource": 20,
  "maxItems": 20
}
```

## Use case 5: Follow a hot topic

1. Get a real topic link: open the hot topic list on https://tieba.baidu.com, open a topic, and copy its address. It has the form `https://tieba.baidu.com/hottopic/browse/hottopic?topic_id=<id>&topic_name=<name>`. The link in the example below is a placeholder; replace it, because a made-up topic returns no rows.
2. Put the topic links in `topicUrls` as objects with a `url` key.
3. Pick `topicSort`: `hottest` or `latest`.
4. Set `maxItems`, then run the protocol.

```json
{
  "findBy": "topic",
  "topicUrls": [{ "url": "https://tieba.baidu.com/hottopic/browse/hottopic?topic_id=REPLACE_WITH_TOPIC_ID&topic_name=REPLACE_WITH_TOPIC_NAME" }],
  "topicSort": "latest",
  "maxItems": 30
}
```

## Output

Main thread fields: `threadId`, `url`, `title`, `text`, `author` (`name`, `displayName`, `level`, `forumLevel`, `ipLocation`, and more), `forum`, `createdAt`, `lastReplyAt` (ISO 8601), `replyCount`, `viewCount`, `likeCount`, `isPinned`, `isFeatured`, `images`, `video`, `rank`, `input`, and `replies`. Fields that have no value on Baidu Tieba can be missing from a row, so read them as optional.

## Gotchas

- `replyCount` is the count Baidu Tieba shows. The `replies` list stops at `maxRepliesPerThread`, so it can be shorter.
- Some threads have no popular reply order. With `replySort: "popular"` their replies are left out and `replies[].floor` is not given. Use `oldest` or `latest` when you need every reply.
- A forum list can show fewer threads than `forum.threadCount`. Do not expect to reach that number.
- A run can end `SUCCEEDED` with fewer rows than asked when some threads fail to load; the run log names them. Check the row count before you report totals.
- `video.url` expires at `video.urlExpiresAt`. Download the video soon if you need it.
- No Baidu login or cookies are needed; the Actor reads public pages only.
