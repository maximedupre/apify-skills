---
name: forge-global
description: "Gets Forge Global data on private, pre-IPO companies through the Apify Forge Global Scraper: company profiles with funding rounds, valuations, investors, and daily Forge Price history; company lists by sector or collection with valuation filters; the IPO calendar; and change alerts. Use when the user asks about a private or pre-IPO company's valuation, funding, secondary share price, or Forge Price, wants to screen unicorns or startups by sector or valuation, track upcoming IPOs, or monitor private companies for new rounds or price moves."
---

# Forge Global Scraper

Runs the Apify Actor `maximedupre~forge-global` with curl. One run returns one result type: `companyProfile`, `companyListing`, or `ipoCalendarEntry`. The run reads only the input fields of the chosen result type and ignores the others.

- Store page: https://apify.com/maximedupre/forge-global?fpr=qn4m5w
- Every input field: https://apify.com/maximedupre/forge-global/input-schema?fpr=qn4m5w
- Cost per company: https://apify.com/maximedupre/forge-global/pricing?fpr=qn4m5w
- API reference: https://apify.com/maximedupre/forge-global/api?fpr=qn4m5w

## Run protocol

Every use case uses these steps. The `APIFY_TOKEN` environment variable must hold an Apify API token; get one at [Apify Console integrations](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the use case input to `input.json`, then start the run:
   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~forge-global/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```
   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the reply.
2. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
3. Fetch the rows:
   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```
4. If the status is not `SUCCEEDED`, or a name or sector is missing from the rows, read the run log: `GET https://api.apify.com/v2/actor-runs/<runId>/log` with the same header. Unmatched names and sectors are reported there.

Set `maxItems` on list runs to cap cost: with no value or `0`, the run returns every matching company.

## Use case 1: Research one or more private companies

Use when the user wants the valuation, funding history, investors, leadership, or Forge Price of named companies.

1. Prefer Forge Global slugs or page links (`spacex` or `https://forgeglobal.com/spacex_stock/`) with `profileSource: "companyPage"`. Use `profileSource: "companyName"` only when you have just a name; it must match the Forge Global name.
2. Run with:
   ```json
   {"resultType": "companyProfile", "profileSource": "companyPage", "companyPages": ["spacex", "stripe"]}
   ```
   By name: `{"resultType": "companyProfile", "profileSource": "companyName", "companyNames": ["Anduril"]}`
3. Answer from `fundingSummary` (last round, post-money valuation), `fundingRounds` (each round with price per share, valuation, investors, and share terms), and `forgePrice` (current price, `change6MonthsPercent`, `change1YearPercent`, and daily `history`).
4. To compare the Forge Price with the last round price, divide `forgePrice.priceUsd` by `fundingSummary.lastRoundPricePerShareUsd`.

Read [references/output-fields.md](references/output-fields.md) when you need a profile field not named here.

## Use case 2: Screen private companies by sector, collection, or valuation

Use when the user wants a list, such as "fintech unicorns over $10B" or "top Forge Price gainers".

1. Choose `listingSource`: `sector` with `sectors`, `collection` with `collections`, `listPageLink` with `listPageLinks`, or `allCompanies`.
2. Collections are `unicorns`, `activelyTraded`, `topGainers`, `mostViewed`, `recentlyAdded`, `upcomingIpo`.
3. Add `minValuationUsd` and `maxValuationUsd` (whole US dollars) to filter on the last round post-money valuation.
4. Run with:
   ```json
   {"resultType": "companyListing", "listingSource": "sector", "sectors": ["Fintech"], "minValuationUsd": 10000000000, "maxItems": 50}
   ```
   Collection example: `{"resultType": "companyListing", "listingSource": "collection", "collections": ["topGainers"], "maxItems": 20}`
5. Each row has `rank`, `companyName`, `forgeUrl`, `sector`, `forgePrice`, `fundingSummary`, and `marketActivity`. For deeper data on a few rows, pass their `forgeUrl` values to use case 1.

## Use case 3: Track the IPO pipeline

Use when the user asks which private companies are going public, have filed, or are rumored to IPO.

1. Optionally narrow `ipoStatuses` to `announced`, `confidentiallyFiled`, `s1Filed`, or `newsMentioned`; leave it out for every status.
2. Run with:
   ```json
   {"resultType": "ipoCalendarEntry", "ipoStatuses": ["s1Filed", "announced"], "minValuationUsd": 1000000000}
   ```
3. Report `companyName`, `ipoStatus`, `estimatedIpoDate`, `ticker`, `exchange`, and `postMoneyValuationUsd`. These fields appear only when Forge Global shows them.

## Use case 4: Monitor companies for new rounds or price moves

Use when the user wants alerts on a watchlist, sector, or the IPO calendar on a schedule.

1. Build the input of use case 1, 2, or 3 and add `"onlyChanges": true`. Add `minPriceChangePercent` to ignore small Forge Price moves.
   ```json
   {"resultType": "companyProfile", "profileSource": "companyPage", "companyPages": ["spacex", "openai"], "onlyChanges": true, "minPriceChangePercent": 5}
   ```
2. Run the same input each time. The first run returns every company, because all are new; later runs return only new or changed companies, so an empty dataset means nothing changed.
3. Keep the input identical between runs, because a different input starts a new baseline. `maxItems` and `minPriceChangePercent` do not count as a different input.

## Gotchas

- Fields with no value on Forge Global are left out of the row, not set to `null`. Check that a field exists before you use it.
- `listPageLinks` accepts only Forge Global company list links whose path starts with `search-companies`, for example a sector or valuation page copied from the browser. Other links are skipped.
- A sector name must match the Sector column of Forge Global exactly, such as `Fintech`. When unsure, run `allCompanies` with a small `maxItems` and read the `sector` values.
- If the option list of the chosen source is empty, such as `companyPages` with `profileSource: "companyPage"`, the run fails and asks for at least one item.
- The profile `forgePrice.history` can hold years of daily prices; summarize it instead of printing it whole.
- Forge Price is an estimate by Forge Global, not a traded price. Present the data as research, not investment advice.
