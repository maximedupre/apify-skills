---
name: simply-wall-street
description: "Collects Simply Wall St company reports, ticker and ISIN matches, investment narratives, and contributor profiles through Apify. Use when an agent needs structured stock research, listing identifiers, community investment theses, or public author data from Simply Wall St."
---

# Simply Wall Street

Run [Simply Wall Street](https://apify.com/maximedupre/simply-wall-street?fpr=qn4m5w) to collect public source records. No Simply Wall St member login is needed. An Apify token in `APIFY_TOKEN` is required; keep it in the environment and out of saved files and logs.

Choose one workflow below and save its JSON as `input.json`. Each run collects one result type. Check the [input schema](https://apify.com/maximedupre/simply-wall-street/input-schema?fpr=qn4m5w) when changing any input field. For cost questions, consult [pricing](https://apify.com/maximedupre/simply-wall-street/pricing?fpr=qn4m5w); charges distinguish saved result types and a run-start event. Use a small positive `maxItems` for an initial run.

## Run and retrieve results

Use this protocol for every workflow. It requires curl and jq, with no MCP setup. Run in a working directory where the following output files can be created.

1. Start the run once with the selected input. Preserve the returned run ID so an interrupted polling session can resume without starting another paid run.

   ```sh
   : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
   curl --fail --silent --show-error \
     --request POST \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     --header 'Content-Type: application/json' \
     --data-binary @input.json \
     'https://api.apify.com/v2/acts/maximedupre~simply-wall-street/runs' \
     --output run.json
   run_id=$(jq -er '.data.id' run.json)
   ```

2. Poll until the run reaches a terminal status. This loop imposes no local time limit. If a request fails, retain `run_id` and resume polling that run.

   ```sh
   while :; do
     curl --fail --silent --show-error \
       --header "Authorization: Bearer $APIFY_TOKEN" \
       "https://api.apify.com/v2/actor-runs/$run_id" \
       --output status.json || break
     status=$(jq -er '.data.status' status.json) || break
     case "$status" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 5
   done
   jq '.data | {id, status, statusMessage, defaultDatasetId}' status.json
   ```

3. Confirm `status.json` reports a terminal status before fetching its dataset. `SUCCEEDED` is the successful completion state. For `FAILED`, `ABORTED`, or `TIMED-OUT`, report the status and message, and label any saved records as partial. On an HTTP or JSON error, resolve the error and resume step 2 first.

   ```sh
   dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
   curl --fail --silent --show-error \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     --output results.json
   jq 'length' results.json
   ```

4. Inspect the records and report the run status, row count, and any missing requested data. An empty dataset means no records were collected, even if the run succeeded. The [API tab](https://apify.com/maximedupre/simply-wall-street/api?fpr=qn4m5w) provides the Actor's API entry points.

## Company reports for a research watchlist

1. Choose company report URLs when known. This example collects one report without relying on search ambiguity:

   ```json
   {
     "resultType": "companyReports",
     "companyDiscovery": "companyUrls",
     "companyUrls": [{"url": "https://simplywall.st/stocks/us/tech/nasdaq-aapl/apple"}],
     "maxItems": 1
   }
   ```

2. For ticker lookup or discovery by company search words, read [company search](references/company-search.md) before replacing the URL input.
3. Follow **Run and retrieve results**. Inspect `companyId`, `ticker`, `exchange`, and `reportUrl` to verify the listing, then use available `market`, `financials`, `valuation`, `forecasts`, and `scores` fields for the requested comparison.
4. Preserve source dates and currencies in the report. Treat source fair values and forecasts as estimates, and identify missing fields rather than filling them with zero.

## Resolve ticker or ISIN identifiers

1. Supply the identifiers to resolve. Exchange-qualified tickers help select the intended listing:

   ```json
   {
     "resultType": "securityMatches",
     "identifiers": ["NASDAQ:AAPL", "US5949181045"],
     "maxItems": 2
   }
   ```

2. Follow **Run and retrieve results**. Inspect `name`, `ticker`, `exchange`, `isin`, `companyId`, and `reportUrl` where available.
3. Match each returned listing to the requested identifier before using it as a join key. A bare ticker can match multiple companies; the Actor selects the first exact match. Report identifiers without a returned match as unresolved.

## Collect investment narratives for thesis research

1. Choose stock tickers to collect community theses for a stock:

   ```json
   {
     "resultType": "investmentNarratives",
     "narrativeDiscovery": "stockTickers",
     "stockTickers": ["NASDAQ:AAPL"],
     "maxItems": 3
   }
   ```

2. For country market rankings or a specific contributor's theses, read [narrative discovery](references/narrative-discovery.md) to choose the alternative input.
3. Follow **Run and retrieve results**. Use `narrativeId` and `url` for identity, and retain `company`, `author`, `thesis`, `assumptions`, `fairValue`, `currency`, and source dates when present.
4. Attribute each thesis to its author. Distinguish community fair values from company-report valuations, and compare estimates only when currencies and dates are compatible.

## Find public contributors for research attribution

1. Start with the top-author leaderboard when discovering contributors:

   ```json
   {
     "resultType": "contributorProfiles",
     "contributorDiscovery": "topAuthors",
     "maxItems": 5
   }
   ```

2. For known contributors, set `contributorDiscovery` to `handles` and supply `contributorHandles` as an array of the IDs after `/community/users/` in their public profile URLs. Keep `resultType` and the desired `maxItems` in the input.
3. Follow **Run and retrieve results**. Retain `handle`, `name`, and available biography, badges, counts, and `rank`. A leaderboard entry and a direct profile may expose different fields.
4. Use the returned handle when collecting that contributor's investment narratives; the narrative discovery reference above describes the input.

## Gotchas

- Send `resultType` explicitly. The Console form's prefilled company URL and `maxItems: 1` are not API defaults; provide the selected workflow's list in the JSON body.
- `maxItems` caps results across the whole run. Omission or `0` requests no limit, so broad discovery can collect far more than one result. Completion can also occur before the cap if the source runs out of eligible records.
- Only fields for the selected discovery mode are used. An empty matching list yields no inputs; `topAuthors` needs no list.
- Contributor handles are public IDs, not display names or full profile URLs.
- Dataset `resultType` values are singular (`companyReport`, `securityMatch`, `investmentNarrative`, `contributorProfile`), while input choices are plural.
