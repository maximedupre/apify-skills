# Input and output reference

Read this reference when you need the complete list of input options or dataset output fields for [Eksi Sozluk Scraper](https://apify.com/maximedupre/eksi-sozluk-scraper?fpr=qn4m5w).

## Contents

- [Input options](#input-options)
- [Output rows](#output-rows)

## Input options

`resultType` is required and selects the row type: `"entries"`, `"topics"`, or `"authorProfiles"`.

### Entry options (`resultType: "entries"`)

| Field | Values / Format | Notes |
| --- | --- | --- |
| `findEntriesBy` | `"topics"` (default), `"entryUrls"`, `"search"`, `"author"`, `"popular"`, `"today"`, `"onThisDay"`, `"debe"`, `"channel"` | Selects entry source. |
| `topics` | `string[]` | Exact topic titles or topic URLs (for `topics`). |
| `entryUrls` | `string[]` | Entry URLs or numeric IDs (for `entryUrls`). |
| `authorEntryType` | `"latest"` (default), `"mostFavorited"`, `"mostLiked"`, `"weeklyHighlights"`, `"handmade"`, `"favorited"` | Entry tab per author (for `author`). |
| `maxEntriesPerAuthor` | integer `>= 0` | `0` or omitted means unlimited. |
| `entryOrder` | `"default"` (oldest first), `"newest"`, `"nice"`, `"dailynice"`, `"popular"` | Applies to `topics`, `search`, `popular`, `today`, `onThisDay`, `channel`. |
| `entryDateFrom` | `YYYY-MM-DD` or relative (e.g. `"7 days"`) | Inclusive lower bound in UTC. |
| `entryDateTo` | `YYYY-MM-DD` or relative (e.g. `"1 day"`) | Inclusive upper bound in UTC. |
| `entryKeywords` | `string[]` | Keeps entries matching at least one word (case- and diacritic-insensitive). |
| `maxEntriesPerTopic` | integer `>= 0` | `0` or omitted means unlimited. |
| `monitorName` | string | Persists last collected `createdAt` per name in key-value store `eksi-sozluk-scraper-monitors`. |

### Topic options (`resultType: "topics"`)

| Field | Values / Format | Notes |
| --- | --- | --- |
| `findTopicsFrom` | `"trending"` (default), `"popular"`, `"today"`, `"onThisDay"`, `"search"`, `"channel"` | Selects topic list source. |

### Shared options

| Field | Values / Format | Notes |
| --- | --- | --- |
| `searchQueries` | `string[]` | Keywords for `search` mode. |
| `searchAuthor` | string | Filter search topics by author username. |
| `searchDateFrom` | `YYYY-MM-DD` | Filter search topics on or after date. |
| `searchDateTo` | `YYYY-MM-DD` | Filter search topics on or before date. |
| `searchNiceOnly` | boolean (`false` default) | Keep only topics with nice entries. |
| `searchSort` | `"date"` (default), `"count"`, `"topic"` | Sort order for search topics. |
| `channels` | `string[]` | Channel slugs (e.g. `"spor"`, `"siyaset"`, `"teknoloji"`, `"haber"`, `"ekonomi"`, `"bilim"`, `"sinema"`, `"müzik"`, `"edebiyat"`, `"tarih"`, `"oyun"`, `"ilişkiler"`). |
| `onThisDayYears` | `string[]` (`YYYY`) | Past years for `onThisDay`; omit for site default. |
| `authors` | `string[]` | Usernames or profile URLs (for `authorProfiles` and `findEntriesBy: "author"`). |
| `maxItems` | integer `>= 0` | Global item cap; `0` or omitted means unlimited. |
| `maxTopicsPerList` | integer `>= 0` | Topic cap per query, channel, or list; `0` or omitted means unlimited. |

## Output rows

Every dataset item includes a `type` discriminator: `"entry"`, `"topic"`, or `"authorProfile"`.

### Entry row (`type: "entry"`)

- Required fields: `type`, `entryId` (integer), `url`, `text`, `topicTitle`, `topicUrl`.
- Optional fields: `createdAt` (ISO 8601; very old entries may be date-only), `editedAt` (omitted if unedited), `favoriteCount`, `commentCount`, `isPinned`, `topicId`, `channels` (`string[]`), `outsideLinks` (`string[]`), `seeAlsoTopics` (`string[]`).
- `author` object: `username` (required), `authorId`, `profileUrl`, `imageUrl`.

### Topic row (`type: "topic"`)

- Required fields: `type`, `title`, `url`.
- Optional fields: `topicId` (integer), `entryCount` (integer; for trending/popular, count of entries written today).

### Author profile row (`type: "authorProfile"`)

- Required fields: `type`, `username`, `url`.
- Optional fields: `authorId`, `imageUrl`, `entryCount`, `followerCount`, `followingCount`, `badges` (`string[]`), `isVerified` (boolean), `rank`, `rankScore` (number), `registeredAt` (ISO 8601), `channelStats` (`{ channel, entryCount }[]`), `mostFavoritedAuthors` (`{ username, profileUrl }[]`).
