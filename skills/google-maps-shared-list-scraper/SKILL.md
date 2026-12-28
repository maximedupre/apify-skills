---
name: google-maps-shared-list-scraper
description: "Exports every place from public Google Maps shared lists, single place links, or place IDs to structured rows with address, rating, phone, website, hours, and list context, with optional website emails, social links, company contacts, VAT IDs, reviews, photos, and busy times. Use when a user shares a maps.app.goo.gl or google.com/maps list link, wants a saved list as CSV or JSON, builds a lead list or finds business contacts from a curated list, compares listed places by reviews or opening hours, or needs details for specific Google Maps places."
---

# Google Maps Shared List Scraper

This skill runs the Apify Actor [Google Maps Shared List Scraper](https://apify.com/maximedupre/google-maps-shared-list-scraper?fpr=qn4m5w) (Actor id `maximedupre~google-maps-shared-list-scraper`) through the Apify REST API with `curl`. Each dataset row is one place.

The list must be public: it has to open without a Google login. Ask the user for a share link when they only give a list name.

## Run protocol

Every use case below uses these three steps. The `APIFY_TOKEN` environment variable must hold an Apify API token; it is sent as a header so it stays out of URLs and logs.

1. Start the run with the use case's input in `input.json`:

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~google-maps-shared-list-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data @input.json
   ```

   Save `data.id` (the run ID) and `data.defaultDatasetId` from the response.

2. Poll every 15 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   Large lists and add-ons take longer. Keep polling until the status is terminal; a `RUNNING` run is still working.

3. Fetch the rows:

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o places.json
   ```

   Use `format=csv` for a spreadsheet. Fetch the rows also after `FAILED` or `TIMED-OUT`: rows saved before the stop stay in the dataset.

In every `max...PerPlace` limit, `0` means all. All input fields and their limits are on the [input schema tab](https://apify.com/maximedupre/google-maps-shared-list-scraper/input-schema?fpr=qn4m5w). For examples in other languages, see the [API tab](https://apify.com/maximedupre/google-maps-shared-list-scraper/api?fpr=qn4m5w).

## Use case 1: Export a shared list

The user has one or more list links and wants the places as a table.

1. Put every link in `listUrls`. Short `maps.app.goo.gl` links and full `google.com/maps` list links both work.
2. Leave `maxPlacesPerList` and `maxResults` empty to get every place. Set them only when the user asks for a sample.
3. Run the [run protocol](#run-protocol) with:

   ```json
   {
     "listUrls": ["https://maps.app.goo.gl/RokrZ6ZxUJTnt5hu8"]
   }
   ```

4. Check that the row count matches `listPlaceCount` on the rows. A smaller count is normal when filters or limits are set, when the list holds map pins that are not places, or when a place was already saved from an earlier list in the same run: each place is saved once, with the context of its first list.
5. Give the user the rows. `sourceListName`, `sourceIndex` (position in the list), `note`, and `savedAt` keep the list context.

Read [references/place-fields.md](references/place-fields.md) before you reshape, join, or deduplicate rows, or when the user asks about CIDs, overnight hours, or odd values.

## Use case 2: Build a lead list from a curated list

The user wants contactable businesses from a list, for example for outreach.

1. Add filters that match the request: `websitePresence` (`withWebsite`, `withoutWebsite`, or `any`), `requirePhone`, `minRating` (1 to 5), `minReviewCount`, `categories` (Google Maps category names, matched in the run language), `country` (a two-letter code such as `DE`), and `excludePermanentlyClosed`.
2. Turn on the contact data the user needs:
   - `includeWebsiteEmails`: public emails from each place's own website (`maxEmailsPerPlace`, default 3).
   - `includeSocialLinks`: social profile and community links from Google Maps and the website (`maxSocialLinksPerPlace`, default 10).

   For named people at the company, email deliverability checks, social follower counts, or VAT and registration numbers, read [references/add-ons.md](references/add-ons.md).
3. Run the [run protocol](#run-protocol) with:

   ```json
   {
     "listUrls": ["https://maps.app.goo.gl/RokrZ6ZxUJTnt5hu8"],
     "websitePresence": "withWebsite",
     "minRating": 4,
     "excludePermanentlyClosed": true,
     "includeWebsiteEmails": true,
     "maxEmailsPerPlace": 3,
     "includeSocialLinks": true
   }
   ```

4. Use `name`, `phone`, `website`, `emails`, `socialLinks`, `city`, and `countryCode` for the lead table.

## Use case 3: Compare or describe places

The user wants to compare or describe the places, not just list them.

1. Turn on only the add-ons the user needs: `includeReviews` (`maxReviewsPerPlace`, default 5), `includePhotos` (`maxPhotosPerPlace`, default 10), `includeServiceOptions` (`maxServiceOptionsPerPlace`, default 10). Low review and photo limits keep the cost down; see [Cost](#cost). For busy times, questions, customer updates, related places, amenities, payment or dining options, and other place facts, read [references/add-ons.md](references/add-ons.md).
2. Set `language` (for example `de`) when categories and hours must be in another language. English is the default.
3. Run the [run protocol](#run-protocol) with:

   ```json
   {
     "listUrls": ["https://maps.app.goo.gl/RokrZ6ZxUJTnt5hu8"],
     "includeReviews": true,
     "maxReviewsPerPlace": 3,
     "includePhotos": true,
     "maxPhotosPerPlace": 2,
     "includeServiceOptions": true
   }
   ```

4. Read `reviews[]` (each with its own `rating`, `text`, `publishedAt`), `photos[]` (image URLs), and `serviceOptions[]` (`name` with `availability` `yes` or `no`).

## Use case 4: Look up single places

The user has Google Maps place links or `ChIJ...` place IDs, not a list. A bare `/g/...` ID or CID is skipped; give a place link for those places instead.

1. Put each place link or place ID in `listUrls`. Lists, place links, and place IDs can be mixed in one run.
2. Run the [run protocol](#run-protocol) with:

   ```json
   {
     "listUrls": ["ChIJaT0kpSJPqEcR065a95mn3Zo"]
   }
   ```

3. Rows from a place link or ID have no list fields such as `sourceListName` or `sourceIndex`.

## Cost

The Actor charges a small fee for each run start and for each saved place. Add-ons cost extra, charged per saved item or once per place where something is found. Current prices are on the [pricing tab](https://apify.com/maximedupre/google-maps-shared-list-scraper/pricing?fpr=qn4m5w). To cap the spend of one run, add `?maxTotalChargeUsd=2` to the start URL in step 1 of the run protocol. When the cap leaves no room for an add-on, rows lack that add-on's data.

## Gotchas

- A run can end `FAILED` with 0 rows and the log line "Google Maps was temporarily unavailable for all submitted sources". Start the same input again a few minutes later.
- A `SUCCEEDED` run can still miss rows or details. Check the log (`GET https://api.apify.com/v2/logs/<runId>` with the same header) for lines that start with `⚠️` and tell the user what is missing.
- Private or login-protected lists give no rows. Ask the user to make the list public or to share a new link.
- Fields that Google does not show for a place are absent from that row, not `null`. Check for a missing key before you read a value.
