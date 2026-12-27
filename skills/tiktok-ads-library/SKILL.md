---
name: tiktok-ads-library
description: "Searches the TikTok Ads Library via Apify to collect paid ad creatives, captions, video/image links, advertiser and payer details, targeting, reach, or matching-ad counts across Brazil, EU, EEA, Switzerland, UK, and Türkiye. Use when auditing a brand's TikTok ads, researching top-reaching niche creatives by keyword, sizing ad volume before scraping, looking up TikTok ad IDs or library URLs, or monitoring new competitor ads."
---

# TikTok Ads Library Scraper

Run the [TikTok Ads Library Scraper](https://apify.com/maximedupre/tiktok-ads-library?fpr=qn4m5w) (`maximedupre~tiktok-ads-library`) through the Apify HTTP API using `curl` and `APIFY_TOKEN`.

For full field definitions, check the [Input schema](https://apify.com/maximedupre/tiktok-ads-library/input-schema?fpr=qn4m5w), [Pricing](https://apify.com/maximedupre/tiktok-ads-library/pricing?fpr=qn4m5w), and [API reference](https://apify.com/maximedupre/tiktok-ads-library/api?fpr=qn4m5w).

## Run Protocol

Requires `APIFY_TOKEN` in the environment. Always set `maxItems` explicitly on exploratory runs because omitting it collects all matching results.

1. Start the run with `POST` and capture `runId` and `defaultDatasetId`:

```bash
RUN_JSON=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~tiktok-ads-library/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "resultType": "ads",
    "findAdsBy": "country",
    "countries": ["France"],
    "maxItems": 5
  }')
RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_JSON" | jq -r '.data.defaultDatasetId')
```

2. Poll `GET /v2/actor-runs/<runId>` until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
echo "Run finished with status: $STATUS"
```

3. Fetch the dataset items when `STATUS` is `SUCCEEDED`:

```bash
curl -sS \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use Cases

Read [`references/filters-and-countries.md`](references/filters-and-countries.md) before setting `countries`, `libraryUrls`, or audience/content filters so every enum value is valid.

### 1. Audit a Brand's Active TikTok Ads

Collect currently running ads for one or more exact advertiser names to review captions, media assets, payer details, and targeting.

1. Confirm the exact advertiser name as TikTok displays it (case, punctuation, and trailing spaces matter). If unsure, run Use Case 2 with the brand name as a `keyword` first and read `advertiser.name` and `advertiser.businessId` from the results.
2. Start a run with `resultType: "ads"`, `findAdsBy: "advertiser"`, `advertiserNames`, `countries`, and `deliveryStatus: "running"`:

```json
{
  "resultType": "ads",
  "findAdsBy": "advertiser",
  "advertiserNames": ["OpenAI, Inc."],
  "countries": ["France", "Germany"],
  "deliveryStatus": "running",
  "adSortBy": "lastShown",
  "sortOrder": "descending",
  "maxItems": 25
}
```

3. Poll until terminal and fetch the dataset. Inspect `caption`, `creativeFormat`, `media.videos[].downloadUrl`, `media.images[].downloadUrl`, `advertiser`, `payer`, `firstShown`, `lastShown`, `reachBand`, and `targetAudience`.
4. If multiple businesses share the same name, re-run with `advertiserBusinessIds` set to the target `advertiser.businessId`.

### 2. Discover Top-Reaching Ads in a Niche by Keyword

Find high-reach creatives for a product category or phrase, sorted by audience reach.

1. Choose `keywords` and set `phraseMatch` to `"phrase"` (words kept together) or `"broad"` (TikTok relevance-first matching).
2. Start a run with `resultType: "ads"`, `findAdsBy: "keyword"`, `adSortBy: "reach"`, and `sortOrder: "descending"`:

```json
{
  "resultType": "ads",
  "findAdsBy": "keyword",
  "keywords": ["skin care routine"],
  "phraseMatch": "phrase",
  "countries": ["United Kingdom"],
  "creativeFormats": ["video"],
  "reachBands": ["Over 100K"],
  "adSortBy": "reach",
  "sortOrder": "descending",
  "maxItems": 20
}
```

3. Poll until terminal and fetch the dataset. Review `rank`, `searchValue`, `caption`, `reachBand`, `reachBreakdowns`, and `media.videos` to identify top-performing creatives.

### 3. Estimate Ad Volume Before Scraping

Count matching ads without saving individual ad rows, useful for sizing a market or budgeting a larger scrape.

1. Pick `resultType: "adCounts"` and set `findAdCountsBy` to `"advertiser"`, `"keyword"`, `"country"`, or `"libraryUrl"`.
2. Start a run with the target search terms and date/country filters:

```json
{
  "resultType": "adCounts",
  "findAdCountsBy": "keyword",
  "keywords": ["running shoes", "trail shoes"],
  "phraseMatch": "phrase",
  "countries": ["France"],
  "lastShownFrom": "30 days",
  "deliveryStatus": "running"
}
```

3. Poll until terminal and fetch the dataset. Each row returns `matchingAdCount` and `countAccuracy` (`"exact"`, `"capped"`, or `"unspecified"`). When `countAccuracy` is `"capped"`, the real total can be higher than `matchingAdCount`.

### 4. Inspect Specific Ads by ID or Library URL

Retrieve full metadata for known TikTok ad IDs or reproduce a filtered search URL copied from the TikTok Ads Library.

1. For known ad IDs, set `findAdsBy: "adId"` and pass digit-only strings in `adIds` (search filters are ignored):

```json
{
  "resultType": "ads",
  "findAdsBy": "adId",
  "adIds": ["1829384756192837"]
}
```

2. For a TikTok Ads Library search or ad-detail link, set `findAdsBy: "libraryUrl"` and pass objects with `url` in `libraryUrls`. Leave form filters empty so they do not conflict with the URL:

```json
{
  "resultType": "ads",
  "findAdsBy": "libraryUrl",
  "libraryUrls": [
    {
      "url": "https://library.tiktok.com/ads?region=FR&start_time=1735689600000&end_time=1738368000000&adv_name=OpenAI&query_type=1"
    }
  ],
  "maxItems": 20
}
```

3. Poll until terminal and fetch the dataset. Check `moderationStatus` and `rejections` if investigating removed or rejected ads.

### 5. Monitor New Competitor Ads Over Time

Track newly launched ads on recurring runs without re-saving ads already collected in earlier runs.

1. Use `onlyNewAds: true` with a relative `lastShownFrom` window (such as `"7 days"`) so each run checks recent activity and saves only unseen ads:

```json
{
  "resultType": "ads",
  "findAdsBy": "advertiser",
  "advertiserNames": ["OpenAI, Inc."],
  "countries": ["All countries"],
  "lastShownFrom": "7 days",
  "onlyNewAds": true,
  "maxItems": 50
}
```

2. Poll until terminal and fetch the dataset. Only ads not saved by earlier runs appear in the output.

## Gotchas

- **Country coverage**: TikTok Ads Library only publishes ads for Brazil, the EU, EEA, Switzerland, the United Kingdom, and Türkiye. US ads are not available. Use `Türkiye` (not `Turkey`) and `Slovakia` (not `Slovak`).
- **Exclusive "All" choices**: `All countries`, `All ages`, `All genders`, `All reach`, and `all` (in `creativeFormats`) must be passed alone; combining them with specific values fails validation.
- **Single-choice limits in `adCounts`**: `audienceGenders` and `creativeFormats` accept only one value in `adCounts` mode, and `libraryUrls` with a business-ID filter are rejected.
- **Expiring media links**: `media.videos[].downloadUrl`, `coverUrl`, and `media.images[].downloadUrl` expire at the timestamp in `downloadUrlExpiresAt` / `coverUrlExpiresAt`. Download needed files before expiry.
- **Broad keyword ordering**: With `phraseMatch: "broad"`, TikTok ranks by relevance first; `adSortBy` and `sortOrder` only break ties between equally relevant ads.
- **Missing fields**: TikTok does not publish every attribute for every ad; omitted fields mean TikTok did not provide that data.
