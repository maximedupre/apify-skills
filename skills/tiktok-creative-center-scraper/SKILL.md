---
name: tiktok-creative-center-scraper
description: "Collect ranked public TikTok Creative Center Top Ads, trending hashtags, and trending videos with performance curves, percentile benchmarks, and media links via the Apify API. Use when researching winning TikTok ad creatives by market or keyword, inspecting specific or related ad IDs, tracking trending hashtags, or discovering trending TikTok videos."
---

# TikTok Creative Center Scraper

Run the public [TikTok Creative Center Scraper](https://apify.com/maximedupre/tiktok-creative-center-scraper?fpr=qn4m5w) Actor (`maximedupre~tiktok-creative-center-scraper`) on Apify to collect ranked public Top Ads, trending hashtags, and trending videos without a TikTok account or API key.

## Run protocol

Requires `APIFY_TOKEN` in the environment. See the [API tab](https://apify.com/maximedupre/tiktok-creative-center-scraper/api?fpr=qn4m5w) for full endpoint details and the [Input schema](https://apify.com/maximedupre/tiktok-creative-center-scraper/input-schema?fpr=qn4m5w) for every field.

1. Start the run with a JSON input body:
   ```bash
   RUN=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~tiktok-creative-center-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d '<INPUT_JSON>')
   RUN_ID=$(echo "$RUN" | jq -r '.data.id')
   DATASET_ID=$(echo "$RUN" | jq -r '.data.defaultDatasetId')
   ```
2. Poll the run until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):
   ```bash
   while true; do
     STATUS=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID" \
       -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
     case "$STATUS" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
       *) sleep 5 ;;
     esac
   done
   ```
3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:
   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

## Use cases

### 1. Benchmark top-performing ads by market and ranking signal

Use this when you want ranked public Top Ads for one or more countries, ordered by CTR, likes, reach, view rates, or conversion rate.

1. Set `resultType` to `"topAds"` and `adDiscovery` to `"markets"`.
2. Pass one or more Creative Center country codes in `market` (for example `["US", "GB"]`).
3. Pick `topAdsRanking` (`"ctr"`, `"forYou"`, `"likes"`, `"reach"`, `"twoSecondViewsRate"`, `"sixSecondViewsRate"`, or `"conversionRate"`), `timeWindow` (`"7d"`, `"30d"`, or `"180d"`), and `topAdsFormat` (`"all"`, `"spark"`, or `"nonSpark"`).
4. Optionally narrow by `topAdsIndustry`, `topAdsObjective`, `topAdsLanguage`, or `topAdsLikesBand`, and set `maxItems` to cap returned rows.
5. Run via the Run protocol above. Read [references/top-ads-fields.md](references/top-ads-fields.md) when you need the exact paths for per-second performance curves, percentile benchmarks, or media expiry fields.

Example input:
```json
{
  "resultType": "topAds",
  "adDiscovery": "markets",
  "market": ["US"],
  "topAdsRanking": "ctr",
  "topAdsFormat": "all",
  "timeWindow": "7d",
  "adPercentilePeriod": "30d",
  "maxItems": 25
}
```

### 2. Research competitor or product ads by keyword

Use this when you want Top Ads matching specific brand or product phrases, optionally with their landing-page titles.

1. Set `resultType` to `"topAds"` and `adDiscovery` to `"keywords"`.
2. Put each exact brand or product phrase as its own string in `topAdsKeyword` (spaces and punctuation are part of the phrase).
3. Set `market`, `topAdsRanking`, `timeWindow`, and `maxItems`.
4. Set `includeLandingPageTitle` to `true` only if you need the HTML `<title>` of each ad's destination URL (it incurs an extra per-item event charge; see the [Pricing tab](https://apify.com/maximedupre/tiktok-creative-center-scraper/pricing?fpr=qn4m5w)).
5. Run via the Run protocol above. Read [references/top-ads-fields.md](references/top-ads-fields.md) if you need the nested landing-page or creative field names.

Example input:
```json
{
  "resultType": "topAds",
  "adDiscovery": "keywords",
  "market": ["US"],
  "topAdsKeyword": ["skincare", "serum"],
  "topAdsRanking": "likes",
  "timeWindow": "30d",
  "includeLandingPageTitle": false,
  "maxItems": 20
}
```

### 3. Inspect specific ad IDs, related ads, or Spotlight ads

Use this when you already have Creative Center ad IDs to inspect or expand into similar creatives, or when you want curated Spotlight ads.

1. Set `resultType` to `"topAds"`.
2. Choose `adDiscovery`:
   - `"adIds"`: pass the target IDs in `adIds`.
   - `"related"`: pass seed IDs in `adIds` and provide `topAdsIndustry` (required for related ads).
   - `"spotlight"`: omit `adIds`; optionally filter with `market` and `topAdsIndustry`.
3. Set `adPercentilePeriod` (`"7d"`, `"30d"`, or `"180d"`) and `maxItems`.
4. Run via the Run protocol above. Read [references/top-ads-fields.md](references/top-ads-fields.md) when extracting `performanceCurves`, `percentileBenchmarks`, or `media` links.

Example input (related ads):
```json
{
  "resultType": "topAds",
  "adDiscovery": "related",
  "adIds": ["7721590740006207506"],
  "topAdsIndustry": "label_28100000000",
  "adPercentilePeriod": "30d",
  "maxItems": 15
}
```

### 4. Track trending hashtags by market and category

Use this when you need ranked public TikTok hashtags with video counts, popularity curves, and top creators.

1. Set `resultType` to `"trendingHashtags"`.
2. Set `market` to one or more country codes and `hashtagTimeWindow` to `"7d"`, `"30d"`, or `"90d"`.
3. Optionally set `trendingHashtagCategory` to a Creative Center industry or category value, and set `maxItems`.
4. Run via the Run protocol above. Each returned item includes `hashtag`, `rank`, `market`, `popularity` (`videoCount`, `viewCount`), `sourceUrl`, and when available `popularityCurve`, `topCreators`, and `analyticsUrl`.

Example input:
```json
{
  "resultType": "trendingHashtags",
  "market": ["US"],
  "hashtagTimeWindow": "30d",
  "maxItems": 25
}
```

### 5. Discover trending TikTok videos by country and content tag

Use this when you want ranked public trending videos with view, engagement, and six-second view metrics plus creator profiles.

1. Set `resultType` to `"trendingVideos"`.
2. Set `videoMarkets` to one or more supported codes: `"US"`, `"JP"`, `"VN"`, `"TH"`, or `"ID"`.
3. Set `videoTimeWindow` (`"7d"` or `"30d"`) and `videoRanking` (`"views"`, `"engagement"`, or `"sixSecondViews"`).
4. Optionally filter with `videoContentTags` (`"Beauty and Care"`, `"Fashion"`, `"Food and Beverage"`, `"Lifestyle and Leisure"`, `"Technology and Finance"`) and set `maxItems`.
5. Run via the Run protocol above. Each returned item includes `videoId`, `rank`, `market`, `title`, `caption`, `performance` (`views`, `engagement`, `sixSecondViews`, plus `likes`, `comments`, `shares` when available), `creator`, and `sourceUrl`.

Example input:
```json
{
  "resultType": "trendingVideos",
  "videoMarkets": ["US"],
  "videoTimeWindow": "7d",
  "videoContentTags": ["Beauty and Care"],
  "videoRanking": "engagement",
  "maxItems": 20
}
```

## Gotchas

- **`performance.ctr` is a top-percentile rank, not a raw click rate**: a lower number means a higher CTR rank (for example, `0.58` means top 0.58% CTR). Under `topAdsRanking: "ctr"`, `performance.ctr` rises from rank 1 to rank 20—do not re-sort descending.
- **One result type and discovery mode per run**: filters belonging to other `resultType` or `adDiscovery` values are silently ignored, so run separate jobs when you need both Top Ads and trending hashtags.
- **Different market fields by result type**: `topAds` and `trendingHashtags` use `market` (array of country codes), while `trendingVideos` uses `videoMarkets` (limited to `US`, `JP`, `VN`, `TH`, `ID`).
- **Expiring media URLs**: `media.videoUrl` and `media.coverImageUrl` are signed TikTok CDN links. Check `media.videoUrlExpiresAt` and `media.coverImageUrlExpiresAt` and download promptly if you need persistent copies.
- **Omitted optional fields**: when TikTok does not expose a metric or attribute, the key is omitted rather than set to `0` or `null`. Guard field access accordingly.
- **Pricing**: the Actor charges a one-time start event plus per-item events (and an extra event per landing-page title when `includeLandingPageTitle` is `true`). Check the [Pricing tab](https://apify.com/maximedupre/tiktok-creative-center-scraper/pricing?fpr=qn4m5w) before large runs, and set `maxItems` to bound cost (`0` or omitted returns all available rows).
