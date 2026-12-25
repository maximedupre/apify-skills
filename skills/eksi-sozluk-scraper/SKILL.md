---
name: eksi-sozluk-scraper
description: "Scrapes public Eksi Sozluk entries, topic lists, and author profiles using the Eksi Sozluk Scraper Apify Actor via curl and APIFY_TOKEN. Use when collecting Turkish public opinion from Eksi Sozluk topics, tracking trending (gundem) or DEBE discussions, searching Eksi Sozluk topics by keyword, date, or author, monitoring channels or on-this-day history, fetching specific entry URLs or IDs, or profiling Eksi Sozluk authors."
---

# Eksi Sozluk Scraper

Collect public Ekşi Sözlük entries, topics, and author profiles through the [Eksi Sozluk Scraper](https://apify.com/maximedupre/eksi-sozluk-scraper?fpr=qn4m5w) Actor (`maximedupre~eksi-sozluk-scraper`) without login.

## Run protocol

Set `APIFY_TOKEN` in the environment before running any workflow. Every workflow follows the same three-step HTTP cycle:

1. Start the run with `POST` and your JSON input:

```bash
RUN_JSON=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~eksi-sozluk-scraper/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>')
RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
```

2. Poll until `data.status` reaches a terminal state (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS_JSON=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN")
  STATUS=$(echo "$STATUS_JSON" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 3
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
DATASET_ID=$(echo "$STATUS_JSON" | jq -r '.data.defaultDatasetId')
curl -sS \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

Always set `maxItems` (and `maxEntriesPerTopic` or `maxEntriesPerAuthor` when applicable) in API inputs. Form prefills on the Store UI do not apply to API calls, so omitting limits scrapes all available items and increases pay-per-event cost. See the [pricing tab](https://apify.com/maximedupre/eksi-sozluk-scraper/pricing?fpr=qn4m5w) for current per-event rates and the [API tab](https://apify.com/maximedupre/eksi-sozluk-scraper/api?fpr=qn4m5w) for endpoint options.

For full input enum values and output schemas for `entry`, `topic`, and `authorProfile` rows, read [references/schema.md](references/schema.md) when you need fields beyond the examples below, or inspect the [input schema tab](https://apify.com/maximedupre/eksi-sozluk-scraper/input-schema?fpr=qn4m5w).

## Use cases

### 1. Collect entries from specific topics

Use this workflow to study public opinion on known topic titles or URLs, optionally filtered by date range, entry order, or keywords.

1. Set `resultType` to `"entries"` and `findEntriesBy` to `"topics"`.
2. Pass exact topic titles or full `eksisozluk.com` topic URLs in `topics`.
3. Choose `entryOrder` (`"default"`, `"newest"`, `"nice"`, `"dailynice"`, or `"popular"`), and optionally filter with `entryDateFrom`, `entryDateTo`, or `entryKeywords`.
4. Set `maxEntriesPerTopic` and `maxItems`, then run the Actor using the Run protocol.

Example input:

```json
{
  "resultType": "entries",
  "findEntriesBy": "topics",
  "topics": ["yapay zeka"],
  "entryOrder": "nice",
  "entryDateFrom": "30 days",
  "entryKeywords": ["etik", "maliyet"],
  "maxEntriesPerTopic": 25,
  "maxItems": 50
}
```

### 2. Track trending topics and daily digests (gündem, popular, today, DEBE)

Use this workflow to monitor what is trending today as a lightweight topic list, or to collect yesterday's best entries (DEBE) and active entries.

1. For a topic list without entry bodies, set `resultType` to `"topics"` and `findTopicsFrom` to `"trending"`, `"popular"`, or `"today"`.
2. For entries from those feeds, set `resultType` to `"entries"` and `findEntriesBy` to `"debe"`, `"popular"`, or `"today"`.
3. Set `maxTopicsPerList` (when scraping multiple topics) and `maxItems`, then execute the Run protocol.

Example input (yesterday's best entries):

```json
{
  "resultType": "entries",
  "findEntriesBy": "debe",
  "maxItems": 50
}
```

Example input (trending topic list):

```json
{
  "resultType": "topics",
  "findTopicsFrom": "trending",
  "maxItems": 50
}
```

### 3. Search topics and entries by keyword, author, or date

Use this workflow when you do not know exact topic titles and want to discover matching topics or their entries.

1. Set `resultType` to `"topics"` (`findTopicsFrom: "search"`) for topic discovery, or `"entries"` (`findEntriesBy: "search"`) to also collect entries from the matched topics.
2. Provide one or more keywords in `searchQueries`.
3. Narrow results with `searchAuthor`, `searchDateFrom`, `searchDateTo` (`YYYY-MM-DD`), `searchNiceOnly`, and `searchSort` (`"date"`, `"count"`, or `"topic"`).
4. Set `maxTopicsPerList` and `maxItems`, then execute the Run protocol.

Example input:

```json
{
  "resultType": "entries",
  "findEntriesBy": "search",
  "searchQueries": ["elektrikli araba"],
  "searchDateFrom": "2025-01-01",
  "searchSort": "count",
  "maxTopicsPerList": 10,
  "maxEntriesPerTopic": 10,
  "maxItems": 50
}
```

### 4. Monitor channels and "On this day in history"

Use this workflow to follow vertical categories (such as `teknoloji`, `ekonomi`, `spor`, `siyaset`) or compare historical discussions from past years.

1. For channels, set `findEntriesBy` (or `findTopicsFrom`) to `"channel"` and list channel slugs in `channels`.
2. For historical topics on today's date, set `findEntriesBy` (or `findTopicsFrom`) to `"onThisDay"` and optionally pass four-digit year strings in `onThisDayYears`.
3. Set `maxTopicsPerList`, `maxEntriesPerTopic` (for entries), and `maxItems`, then execute the Run protocol.

Example input:

```json
{
  "resultType": "entries",
  "findEntriesBy": "channel",
  "channels": ["teknoloji", "ekonomi"],
  "entryOrder": "newest",
  "maxTopicsPerList": 5,
  "maxEntriesPerTopic": 10,
  "maxItems": 50
}
```

### 5. Profile authors and collect their entries

Use this workflow to inspect author statistics (entry count, followers, badges, rank, channel breakdown, most-favorited authors) or retrieve an author's entries.

1. For profile metadata, set `resultType` to `"authorProfiles"` and list usernames or profile URLs in `authors`.
2. For an author's entries, set `resultType` to `"entries"`, `findEntriesBy` to `"author"`, pass `authors`, and choose `authorEntryType` (`"latest"`, `"mostFavorited"`, `"mostLiked"`, `"weeklyHighlights"`, `"handmade"`, or `"favorited"`).
3. Set `maxEntriesPerAuthor` (for entries) and `maxItems`, then execute the Run protocol.

Example input:

```json
{
  "resultType": "authorProfiles",
  "authors": ["ssg", "https://eksisozluk.com/biri/white-rabbit"],
  "maxItems": 10
}
```

### 6. Fetch specific entries by URL/ID or run incremental monitoring

Use this workflow to retrieve known entries directly, or to run scheduled checks that return only newly posted entries since the last run.

1. For specific entries, set `resultType` to `"entries"`, `findEntriesBy` to `"entryUrls"`, and pass entry URLs or numeric IDs in `entryUrls`.
2. For incremental monitoring on any entry workflow, add a stable `monitorName` string. The Actor stores the latest collected `createdAt` timestamp under that name and returns only newer entries on future runs.
3. Execute the Run protocol.

Example input (specific entries):

```json
{
  "resultType": "entries",
  "findEntriesBy": "entryUrls",
  "entryUrls": ["https://eksisozluk.com/entry/37610", "1"],
  "maxItems": 10
}
```

## Gotchas

- **Exact topic titles**: `topics` requires an exact Ekşi Sözlük topic title or URL. If a title does not exist, the Actor reports it as not found instead of substituting another topic—use `search` mode when exploring keywords.
- **No API prefills**: `maxItems` (50) and `maxEntriesPerTopic` (20) are Store form prefills only. Omitting them in API requests means unlimited collection.
- **Search cap of 100 topics**: Ekşi Sözlük caps search results at 100 topics per keyword. Split broad queries by date (`searchDateFrom`/`searchDateTo`) or add more specific keywords to cover larger ranges.
- **Date format difference**: `entryDateFrom` and `entryDateTo` accept ISO dates or relative strings like `"7 days"` (evaluated in UTC). `searchDateFrom` and `searchDateTo` require strict `YYYY-MM-DD` dates.
- **Turkish diacritics in keyword filters**: `entryKeywords` ignores case and Turkish diacritics (`ç`, `ğ`, `ı`, `ö`, `ş`, `ü`), so ASCII and Turkish spellings match equally.
- **Unused fields are ignored**: Only fields matching the chosen `resultType` and mode take effect; other fields in the JSON payload are silently ignored.
