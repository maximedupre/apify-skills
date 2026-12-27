---
name: wattpad
description: "Scrapes public Wattpad stories, chapter text, reader comments, author profiles, and creator contact emails via the Apify Wattpad Story Scraper Actor. Use when searching Wattpad by keyword, tag, tag combination, hashtag, or genre, fetching story metadata or readable chapter text, extracting author catalogs, tracking story metadata changes across runs, or collecting public creator emails."
---

# Wattpad Story Scraper

Run the [Wattpad Story Scraper](https://apify.com/maximedupre/wattpad?fpr=qn4m5w) Apify Actor (`maximedupre~wattpad`) over HTTP using `curl` and `APIFY_TOKEN`. Check the [input schema](https://apify.com/maximedupre/wattpad/input-schema?fpr=qn4m5w) for every field, the [pricing tab](https://apify.com/maximedupre/wattpad/pricing?fpr=qn4m5w) for pay-per-event costs, and the [API tab](https://apify.com/maximedupre/wattpad/api?fpr=qn4m5w) for endpoint details.

## Run protocol

Every use case follows this three-step HTTP workflow with `APIFY_TOKEN` set in the environment:

1. Start the run with a JSON input body:
   ```bash
   RUN_JSON=$(curl -sS -X POST \
     "https://api.apify.com/v2/acts/maximedupre~wattpad/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d '<INPUT_JSON>')
   RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
   ```
2. Poll the run until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):
   ```bash
   while true; do
     STATUS_JSON=$(curl -sS \
       "https://api.apify.com/v2/actor-runs/$RUN_ID" \
       -H "Authorization: Bearer $APIFY_TOKEN")
     STATUS=$(echo "$STATUS_JSON" | jq -r '.data.status')
     case "$STATUS" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 5
   done
   ```
3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:
   ```bash
   DATASET_ID=$(echo "$STATUS_JSON" | jq -r '.data.defaultDatasetId')
   curl -sS \
     "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

Always set `maxItems` explicitly so a broad query does not exhaust the entire feed and overspend.

## Use cases

### 1. Discover and filter public stories

Use when finding Wattpad stories by keyword, tag, tag combination, hashtag search, genre, or public selection. Read `references/filters-and-monitoring.md` when you need exact `genresOrCategories` values or `language` codes.

1. Set `target` to `"stories"` and pick one `storyMethod`:
   - `searchByKeyword` with `keywords` (uses Wattpad's default order)
   - `searchByHashtag` with `keywords` (supports `sortBy`)
   - `searchByTag` with `tags` (each tag is a separate search)
   - `combinedTags` with `tagCombinations` (`[{"tags": ["tag1", "tag2"]}]` requires every tag in the group)
   - `browseGenreOrCategory` with `genresOrCategories`
   - `publicSelection` (browses without a keyword or tag)
2. Add optional filters: `language`, `completion` (`completed` or `ongoing`), `access` (`free` or `paywalled`), `maturity` (`general` or `mature`), `minimumReads`, `minimumVotes`, `filterTags`, and `sortBy` (`relevance`, `popular`, or `recentlyUpdated` — not used by `searchByKeyword`).
3. Run the Actor using the Run protocol and read `storyId`, `title`, `storyUrl`, `author`, `tags`, `engagement`, and `publication` from the returned rows.

Example input (completed free English fantasy stories with at least 10,000 reads, ordered by popularity):

```json
{
  "target": "stories",
  "storyMethod": "combinedTags",
  "tagCombinations": [
    { "tags": ["fantasy", "slowburn"] }
  ],
  "language": "en",
  "completion": "completed",
  "access": "free",
  "minimumReads": 10000,
  "sortBy": "popular",
  "maxItems": 25
}
```

### 2. Fetch full story details and chapter lists from URLs or IDs

Use when you already have Wattpad story IDs, story URLs, or chapter URLs and need their metadata and chapter list.

1. Set `target` to `"stories"`, `storyMethod` to `"storyDetails"`, and pass up to 500 references in `storyIdsOrUrls` (a chapter URL resolves to its parent story).
2. Run the Actor using the Run protocol.
3. Inspect each row's `chapters` array for `chapterId`, `title`, `chapterUrl`, `position`, `wordCount`, and `engagement`.

Example input:

```json
{
  "target": "stories",
  "storyMethod": "storyDetails",
  "storyIdsOrUrls": [
    "411295450",
    "https://www.wattpad.com/story/411295450-sprz%C4%85taczka-chaosu-urban-fantasy"
  ],
  "maxItems": 10
}
```

### 3. Extract readable chapter text and reader comments

Use when you need the actual text, split paragraphs, attached media, or public reader comments for chapters or whole stories.

1. Set `target` to `"chapterText"` and pass up to 500 public chapter IDs, chapter URLs, or story URLs in `chapterIdsOrUrls` (a story URL collects its available public chapters in reading order).
2. To include comments, set `includeComments: true`, choose `commentScope` (`endOfChapter`, `inline`, or `both`), and set `maxComments` (`0` for all). To include replies, also set `includeReplies: true` and `maxReplies`.
3. Run the Actor using the Run protocol and read `paragraphs`, `images`, `videos`, and `comments` from each chapter row.

Example input:

```json
{
  "target": "chapterText",
  "chapterIdsOrUrls": [
    "https://www.wattpad.com/1628676955-sprz%C4%85taczka-chaosu-urban-fantasy-o-sprz%C4%85taczce"
  ],
  "includeComments": true,
  "commentScope": "both",
  "maxComments": 20,
  "includeReplies": true,
  "maxReplies": 10,
  "maxItems": 5
}
```

### 4. Profile authors and collect published catalogs

Use when researching Wattpad creators, their engagement metrics, or their published story lists.

1. Set `target` to `"authorStories"` and pass up to 500 public usernames or profile URLs in `usernames`.
2. Set `includePublishedStories: true` and `maxPublishedStories` (default `10`, or `0` for all) if you need the author's story list.
3. Run the Actor using the Run protocol and read profile details, follower/reading-list counts, and published stories from each row.

Example input:

```json
{
  "target": "authorStories",
  "usernames": [
    "elusive_writes"
  ],
  "includePublishedStories": true,
  "maxPublishedStories": 20,
  "maxItems": 10
}
```

### 5. Track story metadata changes over time

Use when monitoring a fixed set of stories or a recurring discovery query for title, tag, chapter-list, or completion edits across runs. Read `references/filters-and-monitoring.md` when choosing specific `compareFields` or parsing `monitoring` output.

1. Configure a `target: "stories"` run with `monitorChanges: true` and keep the same task and settings across runs so comparisons match prior observations.
2. Set `compareFields` to `["all"]` alone, or to a specific list of fields (for example `["chapters", "completionStatus", "tags"]`).
3. Set `includeUnchanged: false` to return only `new`, `changed`, `returning`, or no-longer-matching stories.
4. Run the Actor using the Run protocol; the first run establishes the baseline and later runs populate `monitoring.changes`.

Example input:

```json
{
  "target": "stories",
  "storyMethod": "storyDetails",
  "storyIdsOrUrls": [
    "411295450"
  ],
  "monitorChanges": true,
  "compareFields": ["chapters", "completionStatus"],
  "includeUnchanged": false,
  "maxItems": 50
}
```

### 6. Find publicly listed creator contact emails

Use when building outreach lists from publicly listed Wattpad creator contact emails.

1. Set `target` to `"creatorEmails"` and pass words or phrases in `keywords`.
2. Optionally set `emailDomains` to bare domains without `@` (for example `["gmail.com"]`) to restrict results.
3. Run the Actor using the Run protocol and read the contact email, creator profile, and surrounding page context from each row.

Example input:

```json
{
  "target": "creatorEmails",
  "keywords": [
    "fantasy author"
  ],
  "emailDomains": [
    "gmail.com"
  ],
  "maxItems": 25
}
```

## Gotchas

- **One target and one method per run**: Inputs belonging to another `target` or `storyMethod` are silently ignored, because each run executes a single task shape.
- **`searchByKeyword` ignores `sortBy`**: Keyword search always uses Wattpad's default order. Switch to `searchByHashtag`, `searchByTag`, `combinedTags`, `browseGenreOrCategory`, or `publicSelection` when you need `sortBy: "popular"` or `"recentlyUpdated"`.
- **`maxItems` defaults to unlimited in API calls**: Omitting `maxItems` (or setting `0`) scrapes until the source is exhausted; only the Console UI prefills `2`.
- **`compareFields` rejects mixing `"all"` with other fields**: Pass `["all"]` alone or list only specific fields, otherwise input validation fails.
- **`emailDomains` takes bare domains**: Pass `"gmail.com"`, not `"@gmail.com"`, or validation rejects the input.
- **Boolean switches gate their limits**: `maxPublishedStories`, `maxComments`, and `maxReplies` do nothing unless `includePublishedStories`, `includeComments`, and `includeReplies` are `true` (and `includeReplies` also requires `includeComments: true`).
- **Public data only**: Paywalled, login-gated, removed, or mature-gated content is skipped rather than unlocked.
