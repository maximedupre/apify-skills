---
name: google-rank-tracking
description: "Checks where websites, pages, and local businesses rank on Google, using the Apify Actor maximedupre/google-rank-tracking. Use when the user asks for keyword rank tracking or SERP positions on desktop or mobile, a Google Maps local grid rank or local pack check, whether AI Overview or AI Mode cites a website, People Also Ask answers, rank changes between checks, or business details by Google business ID or Place ID."
---

# Google Rank Tracking

Runs the [Google Rank Tracking Actor](https://apify.com/maximedupre/google-rank-tracking?fpr=qn4m5w) to read public Google Search and Google Maps results. It has no access to Google Search Console or other private analytics.

Requires `curl` and an Apify API token in `APIFY_TOKEN`. Runs are paid, so put all keywords and locations that share settings into one run: the rank report is charged once per run.

All input fields are in the [input schema](https://apify.com/maximedupre/google-rank-tracking/input-schema?fpr=qn4m5w). For cost questions, read the [pricing](https://apify.com/maximedupre/google-rank-tracking/pricing?fpr=qn4m5w) tab. API details are on the [API](https://apify.com/maximedupre/google-rank-tracking/api?fpr=qn4m5w) tab.

## Run the Actor

Every use case below supplies the JSON input for these steps. Save it as `input.json`.

1. Start the run. Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~google-rank-tracking/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     --data @input.json
   ```

   To cap spending, add `?maxTotalChargeUsd=<amount>` to the URL. A cap that is too low leaves out AI Mode citations, answers, businesses, or the whole report.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. `waitForFinish` makes each call wait up to that many seconds.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the results. They can hold saved data even when the run did not succeed.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. If the list is empty or shorter than expected, read the log before you answer. A `SUCCEEDED` run can save nothing, for example on invalid input, an unknown ID, or an unavailable country.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

The run is done when you have checked the status, the items, and, for rank reports, the coverage described in Gotchas.

## Check keyword rankings for websites and pages

For "where do we rank for these keywords?" and for seeing who ranks instead.

1. Collect the keywords, the target domains or exact page URLs, the country, language, and device. Ask for a location only if the user cares about one.
2. Run the Actor with `resultType` `organic`. Leave out `websiteDomains` and `pageUrls` to get the results without tracking a site.

   ```json
   {
     "resultType": "organic",
     "keywords": ["best running shoes", "trail running shoes"],
     "websiteDomains": ["runnersworld.com"],
     "pageUrls": [{"url": "https://www.runnersworld.com/uk/gear/shoes/a776671/best-running-shoes/"}],
     "countryCode": "GB",
     "languageCode": "en-GB",
     "googleDomain": "google.co.uk",
     "device": "desktop",
     "organicDepth": 30
   }
   ```

3. Report each keyword's `trackedWebsites[].position` and `rankingPageUrl`, `trackedPages[].position`, and the leading `organicResults`.

Read [the organic report fields](references/organic-report.md) when you parse the report, including ads, local pack, and related queries.

## Check AI citations and People Also Ask

For "does Google's AI cite our site?" and for finding the questions and sources around a topic.

1. Collect the questions or keywords and the domains to look for.
2. Run the Actor with `resultType` `organic` and turn on only the extras the user needs, because each one is charged for each search that returns it.

   ```json
   {
     "resultType": "organic",
     "keywords": ["how to choose running shoes"],
     "websiteDomains": ["runnersworld.com"],
     "includeAiModeCitations": true,
     "maxAiModeSourcesPerSearch": 0,
     "includePeopleAlsoAskAnswers": true,
     "maxPeopleAlsoAskAnswersPerSearch": 4
   }
   ```

3. Report AI Overview citations (`aiOverviewCitationPosition`, `aiOverview.sources`) separately from AI Mode citations (`aiModeCitationPosition`, `aiMode.sources`). They are different Google products.

`maxAiModeSourcesPerSearch` `0` lists every source. `maxPeopleAlsoAskAnswersPerSearch` `0` answers only the questions shown when the page first loads. Question text is returned even with answers off. Read [the organic report fields](references/organic-report.md) when you parse the report.

## Check local rankings on a map grid

For "where does our business rank around here, and who beats us?"

1. Collect the keywords, at least one location, and the business to track. Identify the business by `googleId` (business ID or Place ID) when you have it: it alone decides the match. Without it, every detail you give (`name`, `websiteDomain`, `address`) must match the listing.
2. Give each location as `placeName`, or as `latitude` with `longitude`, not both.
3. Run the Actor with `resultType` `local`. Choose `localGridResolution` `1x1`, `3x3`, `5x5` (default), or `7x7`, and `localScanRadiusKm` for how far the grid reaches.

   ```json
   {
     "resultType": "local",
     "keywords": ["coffee shop"],
     "locations": [{"latitude": 47.6097, "longitude": -122.3421}],
     "trackedBusinesses": [{"googleId": "0x54906ab2f0c61d05:0x771b2a7dce963d58"}],
     "localGridResolution": "3x3",
     "localScanRadiusKm": 1,
     "countryCode": "US"
   }
   ```

4. Report the average position and top 3 share of each tracked business, the points in `opportunityAreas`, and the leaders in `topThreeBusinesses`.

Leave out `trackedBusinesses` to study a market without a business of your own. `localPrioritization` (`opportunity`, `visibility`, `competition`) orders the market report and keyword results.

Read [the local report fields](references/local-report.md) when you parse the report or plot the grid as a map.

## Look up business details

For address, website, phone, rating, review count, category, and opening hours of known businesses.

1. Collect Google business IDs or Place IDs. A local report gives both as `business.googleId` and `business.placeId`. This result type has no name search, so find an unknown ID with a local run first.
2. Run the Actor with `resultType` `businessDetails`.

   ```json
   {
     "resultType": "businessDetails",
     "businessIds": ["0x54906ab2f0c61d05:0x771b2a7dce963d58"],
     "countryCode": "US",
     "languageCode": "en"
   }
   ```

3. Read one item per business found: `name`, `address`, `website`, `phone`, `location`, `rating`, `reviewCount`, `category`, `description`, `openStatus`, `openingHours`, `googleId`, `placeId`, `mapsUrl`, `bookingUrl`. Fields other than `name` can be absent. Tell the user which IDs returned nothing.

## Track changes over time

For repeat checks of positions, competitors, ratings, and review counts.

1. Run an organic or local check with the input you intend to repeat, and keep that input. Organic changes are tracked only for `websiteDomains`, so include the domains to watch.

   ```json
   {
     "resultType": "organic",
     "keywords": ["best running shoes"],
     "websiteDomains": ["runnersworld.com"],
     "countryCode": "US",
     "organicMovementThreshold": 1
   }
   ```

2. Later, run it again with the same Apify account. The comparison is with the previous run that used the same keyword, location, country, language, Google domain, and device, plus `organicDepth` for organic, or grid resolution and radius for local. Changing any of these starts a new baseline.
3. Report organic `history` and `movementAlerts` (inside `trackedWebsites`), or local `history` and `changeAlerts`. `organicMovementThreshold` (default 3) sets how many positions count as an organic gain or loss. Use 1 to flag every move.

The first run has no history. For a fixed cadence, save the input as an Apify Task and add a Schedule.

## Gotchas

- A rank report is one dataset item for the whole run, not one item per keyword. Iterate over `items[0].keywordResults`.
- Paid places in a local pack or on the map (`isPaidPlacement`) are numbered separately from other positions.
- A `null` position means "not seen in the results checked", not "not indexed". Say which depth or grid was checked. A missing position field, tracked website, or tracked page means its position could not be determined.
- Check `coverage.status` and each `accessStatus` before reporting. `partial` results are real but incomplete. Organic results often stop near 28 to 30, which alone marks a search partial at the default depth of 30.
- An organic search with a location is skipped when Google shows a local pack without using that place, and an unrecognized place name is skipped too. A local keyword and location whose every grid point failed is also left out. Compare the keywords and locations you sent with the returned `keywordResults`.
- `websiteDomains` takes bare domains such as `example.com`, with no `https://` or path. Subdomains count. Use `pageUrls` for exact pages.
- Set `countryCode`, `languageCode`, and `googleDomain` to the user's market. The defaults are `US`, `en`, and `google.com`.
