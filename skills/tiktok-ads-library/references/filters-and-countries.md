# Filters and Supported Countries

Consult this reference when setting `countries`, `libraryUrls`, or audience/content filters in `tiktok-ads-library` inputs. For the full input schema, see the [Input schema](https://apify.com/maximedupre/tiktok-ads-library/input-schema?fpr=qn4m5w).

## Supported Countries

`countries` accepts only these exact values (TikTok Ads Library covers Brazil, the EU, EEA, Switzerland, the United Kingdom, and Türkiye; the US is not available):

`All countries`, `Austria`, `Belgium`, `Brazil`, `Bulgaria`, `Croatia`, `Cyprus`, `Czech Republic`, `Denmark`, `Estonia`, `Finland`, `France`, `Germany`, `Greece`, `Hungary`, `Iceland`, `Ireland`, `Italy`, `Latvia`, `Liechtenstein`, `Lithuania`, `Luxembourg`, `Malta`, `Netherlands`, `Norway`, `Poland`, `Portugal`, `Romania`, `Slovakia`, `Slovenia`, `Spain`, `Sweden`, `Switzerland`, `Türkiye`, `United Kingdom`.

- Pick `All countries` on its own; combining it with specific countries is invalid.
- Use `Slovakia` (not `Slovak`) and `Türkiye` (not `Turkey`).

## Filter Enums and Constraints

| Field | Allowed values | Notes |
| --- | --- | --- |
| `adSortBy` | `lastShown`, `published`, `reach` | Ads only. Broad keyword searches rank by relevance first; this breaks ties. |
| `sortOrder` | `descending`, `ascending` | Ads only. Default is `descending`. |
| `phraseMatch` | `broad`, `phrase` | Keyword searches only. `phrase` keeps words together, ignoring case and punctuation. |
| `deliveryStatus` | `all`, `running`, `stopped` | Empty defaults to `all` (or `running` for a search `libraryUrl` with no status). |
| `creativeFormats` | `all`, `video`, `image`, `text` | Pick `all` on its own. `adCounts` allows only one value. `text` may return 0 ads. |
| `audienceAges` | `All ages`, `13 - 17`, `18 - 24`, `25 - 34`, `35 - 44`, `45 - 54`, `55+` | Pick `All ages` on its own. |
| `audienceGenders` | `All genders`, `Female`, `Male` | Pick `All genders` on its own. `adCounts` allows only one value. |
| `reachBands` | `All reach`, `Under 10K`, `10K - 100K`, `Over 100K` | Pick `All reach` on its own. |
| `lastShownFrom` / `lastShownTo` | `YYYY-MM-DD` or `<N> day(s)/week(s)/month(s)/year(s)` | Filtered by whole UTC day. TikTok retains ads for one year after last shown. |
| `timeZone` | IANA name, e.g. `Europe/Paris`, `UTC` | Defaults to `UTC`. |

## Library URL Rules

- Each entry in `libraryUrls` is an object `{"url": "https://library.tiktok.com/..."}`.
- Search links must include `query_type` when carrying a search term; otherwise TikTok ignores the term.
- Leave form filters empty when using a `libraryUrl`, or set identical values—conflicting form filters fail validation.
- All search links in one run must share the same filters.
- `adCounts` rejects `libraryUrls` that contain an advertiser business-ID filter.
- Ad-detail links ignore all search filters and work only with `resultType: "ads"`.
