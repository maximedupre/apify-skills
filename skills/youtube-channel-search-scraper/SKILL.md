---
name: youtube-channel-search-scraper
description: "Finds public YouTube channels and creators by keyword, search URL, known channel, or seed channel with the Apify Actor maximedupre~youtube-channel-search-scraper, returning channel IDs, handles, subscribers, average recent views, country, links, public emails and phone numbers, and optional recent videos. Use when building a YouTube influencer or creator list, looking up details of known YouTube channels, collecting creator contact details for outreach, finding channels similar to a seed channel, or tracking newly found channels for a niche."
---

# YouTube Channel Search Scraper

Run the Apify Actor `maximedupre~youtube-channel-search-scraper` over the Apify API with curl. It reads public YouTube pages, so it needs no YouTube login or API key. Each dataset row is one unique channel, even when several inputs find it.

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
5. Report the row count, the final status and status message, and any warnings from the log (`GET https://api.apify.com/v2/actor-runs/$RUN_ID/log`). A `SUCCEEDED` run can still have unfinished sources, and only the log warnings show them.

To map or flatten row fields, read [references/output-fields.md](references/output-fields.md).

## Use case 1: Build an influencer list from keywords

Find creators in a niche, filtered by audience size and country.

1. Put niche keywords in `searchTerms`, one search per entry. Check the spelling, because terms are searched exactly as typed. Hashtags and full YouTube `/results?search_query=` URLs also work; a URL keeps its own filters and sort order.
2. Set `discoveryMode` to `both` (video results, then channel-only search) for the widest reach. Hashtags need `both` or `videoResults`, because YouTube hashtag pages list only videos.
3. Add filters: `minSubscribers`/`maxSubscribers`, `channelCountries` (capital two-letter codes), `recentUploadDays` for active channels, `minRecentAverageViews` for real reach, `excludedWords` to drop channels by words in their name, description, or keywords.
4. Cap cost with `maxTotalResults` and `maxChannelsPerSearchTerm`.
5. Run the protocol.

```json
{
  "discoveryMode": "both",
  "searchTerms": ["business coach", "sales coaching"],
  "countryHint": "US",
  "languageHint": "en",
  "channelCountries": ["US", "CA"],
  "minSubscribers": 10000,
  "maxSubscribers": 100000,
  "recentUploadDays": 30,
  "minRecentAverageViews": 1000,
  "excludedWords": ["course"],
  "maxChannelsPerSearchTerm": 20,
  "maxTotalResults": 100
}
```

## Use case 2: Look up known channels

Get full details for channels you already have as handles, channel IDs, channel URLs, or video/Shorts links (a video link resolves to its channel).

1. Set `discoveryMode` to `channelReferences` and list one reference per entry in `channelReferences`.
2. Add `includeRecentVideos: true` with `maxRecentVideos` when the user wants recent upload titles and views. Only long-form videos are added unless `videoTypes` is `all`, which includes Shorts.
3. Run the protocol. Compare each row's `discoverySource.value` with the input list and report references that returned no row. A reference can also lack a row because another one led to the same channel.

```json
{
  "discoveryMode": "channelReferences",
  "channelReferences": ["@mkbhd", "UCBJycsmduvYEL83R_U4JriQ", "https://www.youtube.com/watch?v=dQw4w9WgXcQ"],
  "includeRecentVideos": true,
  "maxRecentVideos": 5
}
```

## Use case 3: Collect public contact details for outreach

Get emails and phone numbers for known channels or for a new search.

1. Start from a use case 2 input for known channels, or a use case 1 input for a new search. Add `businessEmailButtonOnly: true` only when the user wants channels that show YouTube's business-email button.
2. Emails and phone numbers that channels publish on YouTube come with every row. For more, set `includeLinkedPageEmails` and `includeWebsitePhoneNumbers`, which read the websites and link-in-bio pages each channel links to.
3. Set `includeMailServerCheck: true` to learn whether each email's domain has a mail server.
4. Run the protocol.
5. Read addresses from `profile.emails[].address` and numbers from `profile.phoneNumbers`. Drop emails with `isDisposable: true` or `hasMailServer: false`, and keep `sources` so the user can see where each address is published.

```json
{
  "discoveryMode": "channelReferences",
  "channelReferences": ["@SweetMariasCoffee", "@mkbhd"],
  "includeLinkedPageEmails": true,
  "maxLinkedPageEmails": 5,
  "includeWebsitePhoneNumbers": true,
  "maxWebsitePhoneNumbers": 2,
  "includeMailServerCheck": true
}
```

## Use case 4: Find channels similar to a seed channel

Expand from channels the user already likes.

1. Put seed handles, IDs, or channel URLs in `seedChannels`.
2. Choose `discoveryMode`: `featuredChannels` reads the channels each seed features on its profile (few, closely related); `seedKeywords` searches YouTube with each seed's own channel keywords (more, broader); `seedTopicVideos` searches YouTube videos for those keywords and returns the channels behind them (finds channels by what they publish).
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

## Use case 5: Track new channels in a niche on a schedule

1. Take a use case 1 input and add `newChannelsOnly: true`, so only channels that this same search never saved before are saved and charged.
2. Put channels the user already knows in `excludedChannels` before the first run.
3. Run the protocol, then repeat it with the same input (for example from an Apify schedule or cron). On the first run, every match counts as new.
4. Keep the search, filters, and exclusions unchanged between runs, because changing them starts a new history and returns old channels again. Result limits and the recent-video and contact options can change safely.
5. Report rows with `monitoring.firstFoundAt` as new since the last complete run. New means new to this search, not newly created; use `createdAfter` for young channels.

```json
{
  "discoveryMode": "both",
  "searchTerms": ["home espresso"],
  "minSubscribers": 1000,
  "newChannelsOnly": true,
  "excludedChannels": ["@SweetMariasCoffee"],
  "maxTotalResults": 50
}
```

## Gotchas

- Each saved channel is charged, and so is each added recent video, linked-page email, website phone number, and mail server check. Leaving out `maxTotalResults` or setting `0` means no total limit, so set it before every search.
- Subscriber, video, view, country, and creation date filters drop channels that hide that value, so strict filters return fewer rows than expected.
- `recentUploadDays` and `minRecentAverageViews` count only long-form videos by default, so they drop channels that post only Shorts. Set `activityType` to `all` to count Shorts too.
- A `SUCCEEDED` run with no rows can mean invalid input, such as an empty list for the chosen `discoveryMode` or a minimum above its maximum. Read `data.statusMessage`, fix the input, and run again.
- `countryHint` and `languageHint` set the YouTube search locale; `channelCountries` filters the channel owner's stated country. They are different filters.
- The address behind YouTube's business-email button is never returned; `profile.hasBusinessEmailButton` only says that the button exists.
- `hasMailServer: true` does not prove that the mailbox exists.
- `subscribers` is YouTube's rounded figure, not an exact count.
- `discoverySource` shows only the first match, not every keyword that found the channel.
