---
name: instagram-user-search-scraper
description: "Searches public Instagram accounts by keyword, niche, person, brand, or business with the Apify Actor maximedupre~instagram-user-search-scraper and returns one row per unique account with profile, follower counts, country, business category, and public email or phone. Use when an agent must find Instagram influencers or creators in a niche, build a lead list of Instagram business accounts with contact data, or look up the Instagram accounts of named brands or people."
---

# Instagram User Search Scraper

This skill runs the Apify Actor [Instagram User Search Scraper](https://apify.com/maximedupre/instagram-user-search-scraper?fpr=qn4m5w) over the Apify REST API with `curl`. You give search terms; the Actor returns one dataset row per unique public Instagram account that the terms find.

Requirements: `curl`, `jq`, and an Apify API token in the `APIFY_TOKEN` environment variable. The Actor id is `maximedupre~instagram-user-search-scraper`.

## Run protocol

Every use case below uses these three steps. Only the input body changes.

1. Start the run. Put the input JSON in `input.json`, then:

   ```bash
   RUN=$(curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~instagram-user-search-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data @input.json)
   RUN_ID=$(echo "$RUN" | jq -r '.data.id')
   ```

2. Poll the run until `data.status` is terminal: `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`.

   ```bash
   while :; do
     RUN=$(curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN")
     STATUS=$(echo "$RUN" | jq -r '.data.status')
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done
   DATASET_ID=$(echo "$RUN" | jq -r '.data.defaultDatasetId')
   ```

3. Fetch the rows:

   ```bash
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > accounts.json
   ```

   When the status is not `SUCCEEDED`, still fetch the rows (a stopped run can hold partial rows), then report the status to the user.

The [input schema tab](https://apify.com/maximedupre/instagram-user-search-scraper/input-schema?fpr=qn4m5w) lists every input field. The [API tab](https://apify.com/maximedupre/instagram-user-search-scraper/api?fpr=qn4m5w) shows other ways to call the Actor.

## Input fields

| Field | Type | Meaning |
| --- | --- | --- |
| `keywords` | array of strings, required | Search terms: niches, people, brands, or businesses. |
| `maxItems` | integer | Maximum unique accounts across all terms. `0` or no value returns all available results. |
| `minFollowers` / `maxFollowers` | integer | Follower count range. |
| `verifiedOnly` | boolean | `true` keeps only verified accounts. |
| `accountType` | string | `personal`, `business`, or `professional`. |

## Output row

Each row is one unique account: `userId`, `username`, `fullName`, `country`, `profilePictureUrl`, `isPrivate`, `isVerified`, `matchedKeyword`, `biography`, `websiteUrl`, `biographyLinks`, `followerCount`, `followingCount`, `postCount`, `isBusinessAccount`, `isProfessionalAccount`, `category`, `publicEmail`, `publicPhone`. Optional values are `null` when Instagram does not show them. `matchedKeyword` is the term that first found the account. The profile URL is `https://www.instagram.com/<username>/`.

## Use case 1: Find creators or influencers in a niche

Use this to build a creator list for a campaign, for example mid-size fitness accounts.

1. Turn the niche into several search terms. Instagram search matches names and usernames, so short terms like `"fitness coach"`, `"personal trainer"`, `"gym coach"` find more accounts than one long phrase.
2. Set the follower range the user asked for. Without a range, results mix tiny and huge accounts.
3. Start the run with this example input and follow the run protocol:

   ```json
   {"keywords": ["fitness coach", "personal trainer"], "minFollowers": 10000, "maxFollowers": 100000, "maxItems": 50}
   ```

4. Drop rows with `isPrivate: true` if the user needs accounts they can review. Sort by `followerCount` and show `username`, `fullName`, `followerCount`, `country`, and `category`.

## Use case 2: Build a lead list of local or B2B businesses

Use this for outreach research, for example roofing companies or dental clinics.

1. Use trade terms, optionally with a place: `"roofing"`, `"roofing contractor"`, `"dentist miami"`.
2. Set `accountType` to `business` to skip personal accounts.
3. Start the run with this example input and follow the run protocol:

   ```json
   {"keywords": ["roofing contractor", "roofing company"], "accountType": "business", "maxItems": 100}
   ```

4. Keep rows where `publicEmail`, `publicPhone`, or `websiteUrl` is not `null`, and report how many rows have each contact type. Contact fields exist only when the account publishes them, so many rows have none.
5. If the user needs one country, filter on `country`. It is `null` when Instagram does not show it, so tell the user how many rows had no country instead of dropping them silently.

## Use case 3: Find the official account of a brand or person

Use this when the user names a brand, public figure, or company and wants its Instagram handle.

1. Put each name as its own term. Set `verifiedOnly` to `true` for well-known brands and people, because impostor and fan accounts are usually unverified.
2. Start the run with this example input and follow the run protocol:

   ```json
   {"keywords": ["national geographic", "nasa"], "verifiedOnly": true, "maxItems": 10}
   ```

3. Group rows by `matchedKeyword`. For each name, pick the row whose `fullName` or `username` best matches and has the highest `followerCount`; show the other rows as alternatives. If a small brand returns nothing with `verifiedOnly`, run again without it.

## Cost

The Actor charges per unique account saved, plus a small start fee per run; the price depends on the user's Apify plan. See the [pricing tab](https://apify.com/maximedupre/instagram-user-search-scraper/pricing?fpr=qn4m5w). Always set `maxItems` to what the user needs, because `0` or no value returns every available account and charges for each one.

## Gotchas

- A run can end `SUCCEEDED` with 0 rows. A term with no matching accounts, or filters that remove all matches, adds no rows and the run still succeeds; terms that match keep their rows. Check the row count, and if it is 0, retry with broader or different terms or fewer filters before you tell the user nothing exists.
- `maxItems` is a cap, not a promised count. The run returns fewer rows when the terms have fewer public matches.
- An account found by two terms appears once, under the first term that found it. Do not count rows per term as the full match count of that term.
- Do not guess `country`, `publicEmail`, or `publicPhone` from other fields. The Actor leaves them `null` on purpose when Instagram does not publish them.
- A `FAILED` status means the Actor could not finish the search. Rows saved before the failure are still in the dataset; report the failure and offer to retry later.
