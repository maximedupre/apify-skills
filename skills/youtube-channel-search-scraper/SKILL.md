---
name: youtube-channel-search-scraper
description: "Finds public YouTube channels and creators by keyword, search URL, known channel, or seed channel with the Apify Actor maximedupre~youtube-channel-search-scraper, returning channel IDs, handles, subscribers, country, profile links and emails, and optional recent videos. Use when building a YouTube influencer or creator list, looking up details of known YouTube channels, finding channels similar to a seed channel, or tracking newly appearing channels for a niche."
---

# YouTube Channel Search Scraper

Run the Apify Actor `maximedupre~youtube-channel-search-scraper` over the Apify API with curl. It reads public YouTube pages, so it needs no YouTube login or API key. Each dataset row is one unique channel.

Links: [Store page](https://apify.com/maximedupre/youtube-channel-search-scraper?fpr=qn4m5w), [input schema](https://apify.com/maximedupre/youtube-channel-search-scraper/input-schema?fpr=qn4m5w) (every input field), [pricing](https://apify.com/maximedupre/youtube-channel-search-scraper/pricing?fpr=qn4m5w) (cost questions), [API](https://apify.com/maximedupre/youtube-channel-search-scraper/api?fpr=qn4m5w).

## Run protocol

Every use case below uses these steps. `APIFY_TOKEN` must be set in the environment; get one in [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the use case's input JSON to `input.json`.
2. Start the run and keep its ids:
   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~youtube-channel-search-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json); DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```
3. Poll every 15 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Large keyword lists can run for hours, so keep polling instead of giving up:
   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status, .data.statusMessage'
   ```
4. Fetch the rows, also after `FAILED`, `ABORTED`, or `TIMED-OUT`, because rows saved before the stop stay in the dataset:
   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```
5. Report the row count, the final status and status message, and any warnings from the log (`GET https://api.apify.com/v2/actor-runs/$RUN_ID/log`).

To map or flatten row fields, read [references/output-fields.md](references/output-fields.md).

## Use case 1: Build an influencer list from keywords

Find creators in a niche, filtered by audience size and country.

1. Put niche keywords in `searchTerms` (up to 500). Quotes give an exact phrase and `-word` leaves a word out. Full YouTube `/results?search_query=` URLs and hashtags also work and keep their own filters.
2. Set `discoveryMode` to `both` (video results, then channel-only search) for the widest reach.
3. Add filters: `minSubscribers`/`maxSubscribers`, `channelCountries` (owner-stated country), `recentUploadDays` for active channels, `businessEmailButtonOnly` for contactable channels.
4. Cap cost with `maxTotalResults` and `maxChannelsPerSearchTerm`.
5. Run the protocol.

```json
{
  "discoveryMode": "both",
  "searchTerms": ["business coach", "\"sales coaching\" -course"],
  "countryHint": "US",
  "languageHint": "en",
  "channelCountries": ["US", "CA"],
  "minSubscribers": 10000,
  "maxSubscribers": 100000,
  "recentUploadDays": 30,
  "maxChannelsPerSearchTerm": 20,
  "maxTotalResults": 100
}
```

## Use case 2: Look up known channels

Get full details for channels you already have as handles, channel IDs, channel URLs, or video/Shorts links (a video link resolves to its channel).

1. Set `discoveryMode` to `channelReferences` and list one reference per entry in `channelReferences`.
2. Add `includeRecentVideos: true` with `maxRecentVideos` when the user wants recent upload titles and views.
3. Run the protocol. Compare the row count with the input count and report references that returned no row.

```json
{
  "discoveryMode": "channelReferences",
  "channelReferences": ["@mkbhd", "UCBJycsmduvYEL83R_U4JriQ", "https://www.youtube.com/watch?v=dQw4w9WgXcQ"],
  "includeRecentVideos": true,
  "maxRecentVideos": 5
}
```

## Use case 3: Find channels similar to a seed channel

Expand from channels the user already likes.

1. Put seed handles, IDs, or channel URLs in `seedChannels`.
2. Choose `discoveryMode`: `featuredChannels` reads the channels each seed features on its profile (few, closely related); `seedKeywords` searches YouTube with each seed's own channel keywords (more, broader).
3. Limit with `maxChannelsPerSeed` and `maxTotalResults`; add the same filters as use case 1 if needed. Put the seeds in `excludedChannels` to keep them out of the result.
4. Run the protocol.

```json
{
  "discoveryMode": "seedKeywords",
  "seedChannels": ["@aliabdaal"],
  "excludedChannels": ["@aliabdaal"],
  "minSubscribers": 5000,
  "maxChannelsPerSeed": 50,
  "maxTotalResults": 50
}
```

## Use case 4: Track new channels in a niche on a schedule

1. Use a fixed use case 1 input and add `newChannelsOnly: true`, so only channels this same search never returned before are saved and charged.
2. Run it with the exact same input each time (for example from an Apify schedule or cron). Any input change starts a new comparison.
3. Run the protocol. Rows that were new against an earlier complete run carry `monitoring.firstFoundAt`.
4. To skip channels the user already contacted, add them to `excludedChannels` (up to 1,000).

## Gotchas

- Each saved channel is charged once, and each added recent video is charged too. Set `maxTotalResults` before large runs; see [pricing](https://apify.com/maximedupre/youtube-channel-search-scraper/pricing?fpr=qn4m5w).
- `minSubscribers`, `maxSubscribers`, `channelCountries`, `createdAfter`/`createdBefore`, `minVideos`/`maxVideos` drop channels that hide that value, so strict filters return fewer rows than expected.
- `countryHint` and `languageHint` set the YouTube search locale; `channelCountries` filters the channel owner's stated country. They are different filters.
- `profile.emails` holds only emails written in public profile text. The business-email button address is never returned.
- `subscribers` is YouTube's rounded figure, not an exact count.
- A `SUCCEEDED` run can still have unfinished sources; check the log for warnings before claiming full coverage.
- A channel appears once per run even when many keywords find it; `discoverySource` shows only the first match.
