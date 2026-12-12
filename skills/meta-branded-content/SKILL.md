---
name: meta-branded-content
description: "Gets Instagram and Facebook paid partnership posts, reels, and stories from the Meta Branded Content Library with an Apify Actor: the creators a brand paid, or the brands that paid a creator, with dates, links, and optional captions, likes, comments, and reel plays. Use when researching a competitor's influencer partners, vetting a creator's past sponsors, collecting branded content examples, or monitoring new paid partnerships on a schedule."
---

# Meta Branded Content & Paid Partnerships Scraper

Runs the Apify Actor [Meta Branded Content & Paid Partnerships Scraper](https://apify.com/maximedupre/meta-branded-content?fpr=qn4m5w) to read the Meta Branded Content Library. Each input entry is one brand or creator. For a brand, the rows are partnerships with the creators it paid. For a creator, the rows are partnerships with the brands that paid it. Each dataset row is one partnership post, reel, or story.

## Run protocol

Every use case uses these steps. The token must be in the `APIFY_TOKEN` environment variable; send it only in the header, so it stays out of URLs and logs.

1. Start the run with the use case's input:

   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~meta-branded-content/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d '{"accounts":["nike"],"maxItems":20}'
   ```

   Save `data.id` (the run id) and `data.defaultDatasetId` from the response.
2. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   A run with many accounts or extra Instagram data can take several minutes. Keep polling; there is no time limit.
3. Fetch the rows:

   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. If the status is not `SUCCEEDED`, or the dataset is empty, read the run log for the per-entry warnings: `GET https://api.apify.com/v2/actor-runs/<runId>/log` with the same header.

Every input field, with defaults, is on the [input schema tab](https://apify.com/maximedupre/meta-branded-content/input-schema?fpr=qn4m5w). API details are on the [API tab](https://apify.com/maximedupre/meta-branded-content/api?fpr=qn4m5w).

## Cost

The Actor charges per event: a run start, each partnership row, and each extra Instagram data item (post details, reel play count, Instagram profile) only when its option is on. Set `maxItems` or `maxResultsPerAccount` to cap the cost of a run, because an empty limit returns every partnership, and a large brand can have thousands. For current prices, see the [pricing tab](https://apify.com/maximedupre/meta-branded-content/pricing?fpr=qn4m5w).

## Use case 1: Find the creators a brand paid

Use this for competitor influencer research: which creators a brand works with, how often, and on which platform.

1. Put the brand handles or profile URLs in `accounts`. Add `dateFrom` / `dateTo` (format `YYYY-MM-DD`) for a period.
2. Run the Actor with the run protocol:

   ```json
   {"accounts": ["gymshark"], "platform": "instagram", "dateFrom": "2026-06-01", "maxResultsPerAccount": 200}
   ```

3. Group the rows by `creator.handle` to rank creators by partnership count. Run `python3 scripts/summarize_partners.py rows.json` to get this ranking as JSON (`--help` for options).
4. Report each creator with the count, the latest `publishedAt`, and one `contentUrl` as an example.

## Use case 2: Check which brands paid a creator

Use this before hiring a creator: past sponsors, competitor deals, and how often they post paid content.

1. Put the creator handles or profile URLs in `accounts`.
2. Run the Actor:

   ```json
   {"accounts": ["https://www.instagram.com/biancarosestephenson/"], "platform": "both", "maxResultsPerAccount": 100}
   ```

3. Collect every `brandPartners[].handle` from the rows. Run `python3 scripts/summarize_partners.py rows.json --by brand` for a ranked list of brands.
4. Flag brands that compete with the user's brand, and report the date of the most recent deal with each.

## Use case 3: Collect branded content examples with engagement

Use this for a creative brief or a benchmark: which paid posts and reels got the most likes, comments, or plays.

1. Turn on `includePostDetails` for caption, `likeCount`, `commentCount`, exact time, and `coauthors`. Turn on `includeReelPlayCount` for `playCount` on reels. Both cost extra per item, so keep `maxItems` small.
2. Run the Actor:

   ```json
   {"accounts": ["nike"], "platform": "instagram", "includePostDetails": true, "includeReelPlayCount": true, "maxItems": 50}
   ```

3. Sort the rows by `likeCount` or `playCount`, and quote the top `caption` values with their `contentUrl`.

## Use case 4: Monitor new paid partnerships on a schedule

Use this to get alerts when watched brands or creators publish new paid partnerships.

1. Set `onlyNew` to `true`. The Actor then returns only partnerships that earlier runs of the same lookup did not return. A lookup is the same when it is the same saved Apify task, or else when `accounts`, `platform`, `dateFrom`, and `dateTo` are identical, so keep these four fields fixed between runs.
2. Run the Actor with the same input each time:

   ```json
   {"accounts": ["nike", "adidas"], "platform": "both", "onlyNew": true}
   ```

3. The first run returns all partnerships and stores them as seen. Later runs return only the new rows; an empty dataset means nothing new.
4. To run it on a schedule, create a saved task and a schedule in [Apify Console](https://console.apify.com/?fpr=qn4m5w).

## Input entries

`accounts` accepts a handle (`nike` or `@nike`), a display name, an Instagram profile URL, a Facebook page URL, or a Branded Content Library URL. Prefer a handle or a profile URL: a display name is found only when the library's top search results hold an account with that exact name.

`includeInstagramProfile` adds the bio, account type, following and post counts, website, and bio links of each searched account to `searchedAccount` in its rows, charged once per account.

## Gotchas

- The library shows at most 20 partnerships per account, platform, and day. On a busier day the extra rows are missing, and the run log says how many days hit this limit.
- Post details and play counts exist only for Instagram posts and reels. Stories and Facebook rows keep the base fields.
- A reel has no `playCount` when it is older than the reel pages the Actor checks. Raise `maxReelPagesPerOwner` (12 reels per page) to look further back.
- `publishedAt` is a day only, unless post details give the exact time of an Instagram post or reel.
- Facebook labels its content `post`, also when the link is a reel link.
- A field is left out of a row when it has no value or its option is off. Read optional fields with a fallback.
- An Instagram or Facebook URL is skipped when `platform` excludes its platform. One failed entry gives a log warning and the run continues with the next entry.
