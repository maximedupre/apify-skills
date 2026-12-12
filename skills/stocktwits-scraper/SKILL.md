---
name: "stocktwits-scraper"
description: "Collects public Stocktwits posts, ranked trending symbols, and ticker sentiment reports through Apify. Use when tracking Stocktwits discussion for a ticker, building a trending watchlist, or comparing daily bullish readings and recent post sentiment across tickers."
---

# Stocktwits Scraper

Choose a workflow below and save its example as `input.json`, with the user's tickers and limits where applicable. Use the exact Stocktwits ticker, including any suffix. Run the Actor with `curl` and an `APIFY_TOKEN` set in the environment.

See the [Actor Store page](https://apify.com/maximedupre/stocktwits-scraper?fpr=qn4m5w), the [input schema](https://apify.com/maximedupre/stocktwits-scraper/input-schema?fpr=qn4m5w) for all fields, [pricing](https://apify.com/maximedupre/stocktwits-scraper/pricing?fpr=qn4m5w) for cost questions, and the [API tab](https://apify.com/maximedupre/stocktwits-scraper/api?fpr=qn4m5w) for API details.

## Run the Actor

1. For a new run, send `input.json` with the command below. Read `data.id` from the JSON response and save it as the run ID. To resume an existing run, skip this step and use its saved run ID in step 2.

   ```bash
   curl -fsS -X POST 'https://api.apify.com/v2/acts/maximedupre~stocktwits-scraper/runs' \
     -H "Authorization: Bearer ${APIFY_TOKEN:?Set APIFY_TOKEN}" \
     -H 'Content-Type: application/json' --data-binary @input.json
   ```

2. Set `run_id` to the saved run ID and poll with the command below. Read `data.status` from each JSON response. Wait five seconds between requests until the status is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. On a terminal status other than `SUCCEEDED`, report the status and run ID and stop.

   ```bash
   run_id='PASTE_RUN_ID_HERE'
   curl -fsS "https://api.apify.com/v2/actor-runs/$run_id" \
     -H "Authorization: Bearer ${APIFY_TOKEN:?Set APIFY_TOKEN}"
   ```

3. On `SUCCEEDED`, copy `data.defaultDatasetId` from that response and use it to save the dataset items to `results.json`.

   ```bash
   dataset_id='PASTE_DATASET_ID_HERE'
   curl -fsS "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     -H "Authorization: Bearer ${APIFY_TOKEN:?Set APIFY_TOKEN}" -o results.json
   ```

## Monitor discussion for a ticker

1. Choose one ticker and a post limit. This example collects up to 20 matching posts about AAPL earnings.

   ```json
   {"resultType":"posts","mode":"symbol","symbols":["AAPL"],"keywords":["earnings"],"maxMessagesPerTarget":20}
   ```

2. Run the Actor with this input.
3. Keep rows with `recordType` equal to `message`. Use `body` and `createdAt` to summarize the discussion and retain `messageId` for traceability. Use `sourceSentiment` for author labels.

## Build a watchlist from trending symbols

1. Choose a symbol limit. This example takes up to 20 trending equities. Omit `equitiesOnly` to include other asset types.

   ```json
   {"resultType":"trending-symbols","maxTrendingSymbols":20,"equitiesOnly":true}
   ```

2. Run the Actor with this input.
3. Keep rows with `recordType` equal to `trendingSymbol` and sort by `rank` ascending. Report `symbol`, `exchange`, and `rank` so users can distinguish listings and see their Stocktwits order. If the watchlist includes market caps, read [market cap and listing currency](references/market-cap.md) before labeling or comparing amounts.

## Compare ticker sentiment

1. List the tickers to compare and choose `sentimentSampleSize`, the number of recent posts to count per ticker (30 to 1,000; empty uses 30). A larger sample covers a longer period. This example requests reports for two tickers with 100 posts each.

   ```json
   {"resultType":"ticker-sentiment","symbols":["AAPL","TSLA"],"sentimentSampleSize":100}
   ```

2. Run the Actor with this input.
3. Keep rows with `recordType` equal to `tickerSentiment` and identify each ticker by `symbol`. Compare `dailySentiment` readings by matching `date` and using `bullishPercent`. Report `recentPostSentiment` separately, with bullish, bearish, and unlabeled counts and `oldestPostAt` to show the sample's coverage. Mark missing tickers or sections as unavailable.

## Gotchas

- `resultType` selects the output. Use `mode` to choose a post source when `resultType` is `posts`.
- Use positive result limits when you need a bounded collection. A limit of zero removes that limit.
- Treat a missing post sentiment label as unlabeled so that silence is counted separately from bullish and bearish labels.
