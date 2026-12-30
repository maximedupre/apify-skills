# Top Ads output fields

Key nested fields returned for `resultType: "topAds"`. Optional fields are omitted when TikTok does not provide them.

## Identity and creative

- `adId`, `rank`, `market`, `sourceUrl`: source identifier, reported rank, country code, and Creative Center URL.
- `title`, `caption`, `callToAction`, `adFormat`, `industry`, `campaignObjective`: creative text and classification.
- `advertiser.name`: advertiser or brand name.
- `contentTags`, `keywords`, `hashtags`, `mentions`, `targetCountries`: arrays of strings.
- `spendTier`, `voiceOver`, `videoDurationSeconds`, `videoDimensions` (`width`, `height`).

## Performance and benchmarks

- `performance`: `ctr` (top-percentile value; lower is better), `likes`, `comments`, `shares`, `relativeCost`.
- `performanceCurves`: per-second arrays of `{ rank, second, value }` under `ctr`, `conversionRate`, `clicks`, `conversions`, and `retention`.
- `percentileBenchmarks`: `periodDays` (`7`, `30`, or `180`), `ctr`, `conversionRate`, `clicks`, `conversions`, `retention`.

## Media and landing page

- `media.coverImageUrl`, `media.coverImageUrlExpiresAt`: cover image CDN link and ISO 8601 expiry.
- `media.videoUrl`, `media.videoUrlExpiresAt`, `media.alternateVideoUrls`: primary video CDN link, ISO 8601 expiry, and alternate resolution URLs.
- `landingPage.url`, `landingPage.title`: destination URL and (only when `includeLandingPageTitle` is `true`) fetched page title.
