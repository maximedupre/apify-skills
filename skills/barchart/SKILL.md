---
name: barchart
description: "Fetch structured Barchart market quotes, unusual options activity, options chains, ticker option flow, most active options, and financial news via the Apify Barchart Scraper Actor. Use when the user asks for stock, ETF, index, futures, forex, crypto, mutual fund, or option quotes, options Greeks and IV, unusual options scans, intraday option flow, or symbol-specific financial news from Barchart."
---

# Barchart Scraper

Run the public Apify Actor [`maximedupre/barchart`](https://apify.com/maximedupre/barchart?fpr=qn4m5w) to collect structured point-in-time snapshots from Barchart.

- **Input schema**: [Barchart input schema](https://apify.com/maximedupre/barchart/input-schema?fpr=qn4m5w)
- **Pricing**: [Barchart pricing](https://apify.com/maximedupre/barchart/pricing?fpr=qn4m5w)
- **API reference**: [Barchart API](https://apify.com/maximedupre/barchart/api?fpr=qn4m5w)
- **Output field reference**: Read [references/output-fields.md](references/output-fields.md) when mapping, filtering, or validating dataset fields beyond the summary fields in each workflow.

## Run Protocol

Requires `APIFY_TOKEN` in the environment. Replace `<INPUT_JSON>` with the JSON payload from the matching use case below.

1. Start the run:

```bash
RUN_JSON=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~barchart/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>')
RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS_JSON=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN")
  STATUS=$(echo "$STATUS_JSON" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 3
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
DATASET_ID=$(echo "$STATUS_JSON" | jq -r '.data.defaultDatasetId')
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use Cases

### 1. Pull Market Quotes Across Asset Classes

Collect quotes, fundamentals, futures contract specs, technical opinion ratings, and volatility summaries for stocks, ETFs, indices, futures, forex, crypto, mutual funds, or single option contracts.

1. Set `target` to `"stock-etf-quote"`.
2. Pass one or more Barchart ticker symbols or Barchart quote page URLs in `symbols`.
3. Optionally set `maxItems` to cap the number of returned rows (omit or set `0` for all).
4. Execute the Run Protocol above and read rows where `recordType == "stockEtfQuote"`.

Example input:

```json
{
  "target": "stock-etf-quote",
  "symbols": ["AAPL", "SPY", "CLF27", "https://www.barchart.com/futures/quotes/ZCH27"],
  "maxItems": 10
}
```

### 2. Scan Unusual Options Activity

Find option contracts with elevated volume-to-open-interest ratios across the market or for specific underlying tickers.

1. Set `target` to `"unusual-options-activity"`.
2. Omit `symbols` for a market-wide scan, or pass underlying tickers in `symbols` to filter.
3. Narrow results with `assetClass` (`stocks`, `etfs`, `indices`, or `all`), `optionType` (`calls`, `puts`, or `both`), `minVolume`, `minPremium`, `minVolumeOpenInterestRatio`, `minDaysToExpiration`, `maxDaysToExpiration`, and `excludeIndicesAndSectorEtfs`.
4. Set `sortBy` (`volumeOpenInterestRatio`, `volume`, `impliedVolatility`, `daysToExpiration`, or `expirationDate`), `sortDirection` (`desc` or `asc`), and `maxItems`.
5. Execute the Run Protocol above and read rows where `recordType == "unusualOptionsActivity"`.

Example input:

```json
{
  "target": "unusual-options-activity",
  "assetClass": "stocks",
  "optionType": "calls",
  "minVolume": 500,
  "minVolumeOpenInterestRatio": 2,
  "minDaysToExpiration": 7,
  "maxDaysToExpiration": 45,
  "excludeIndicesAndSectorEtfs": true,
  "sortBy": "volumeOpenInterestRatio",
  "sortDirection": "desc",
  "maxItems": 25
}
```

### 3. Inspect an Options Chain

Pull call and put contracts with strike prices, bid/ask, volume, open interest, implied volatility, and Greeks for one or more underlying symbols.

1. Set `target` to `"options-chain"` and pass underlying symbols in `symbols`.
2. Choose expirations with `expirationSelection` (`all`, `nearest`, or `specific`). For a single date, set `expiration` (`YYYY-MM-DD`).
3. Optionally filter with `optionType`, `minVolume`, `minPremium`, `minVolumeOpenInterestRatio`, and `maxItems`.
4. Execute the Run Protocol above and read rows where `recordType == "optionsChain"`.

Example input:

```json
{
  "target": "options-chain",
  "symbols": ["AAPL"],
  "expirationSelection": "nearest",
  "optionType": "both",
  "minVolume": 100,
  "maxItems": 50
}
```

### 4. Analyze Per-Ticker Option Flow

Retrieve intraday option flow trades together with per-ticker aggregate summaries (call/put premium totals, put/call premium ratio, and net delta share exposure).

1. Set `target` to `"ticker-option-flow"` and pass underlying symbols in `symbols`.
2. Optionally filter with `optionType`, `minVolume`, `minPremium`, `minVolumeOpenInterestRatio`, `minDaysToExpiration`, `maxDaysToExpiration`, and `excludeIndicesAndSectorEtfs`.
3. Optionally sort with `sortBy` (`volume`, `impliedVolatility`, `daysToExpiration`, or `expirationDate`) and `sortDirection`, and cap rows with `maxItems`.
4. Execute the Run Protocol above. Separate `recordType == "tickerOptionFlowSummary"` (per-ticker totals) from `recordType == "tickerOptionFlow"` (individual trades).

Example input:

```json
{
  "target": "ticker-option-flow",
  "symbols": ["AAPL", "NVDA"],
  "optionType": "both",
  "minPremium": 10000,
  "sortBy": "volume",
  "sortDirection": "desc",
  "maxItems": 40
}
```

### 5. Rank Most Active Options

Identify the most heavily traded option contracts across stocks, ETFs, or indices.

1. Set `target` to `"most-active-options"`.
2. Omit `symbols` for a market-wide ranking, or pass underlying tickers in `symbols` to filter.
3. Set `assetClass`, `optionType`, `sortBy`, `sortDirection`, and `maxItems`.
4. Execute the Run Protocol above and read rows where `recordType == "mostActiveOptions"`.

Example input:

```json
{
  "target": "most-active-options",
  "assetClass": "all",
  "optionType": "both",
  "sortBy": "volume",
  "sortDirection": "desc",
  "maxItems": 20
}
```

### 6. Collect Financial News by Symbol

Gather recent Barchart financial news headlines, summaries, providers, and links for a watchlist of symbols.

1. Set `target` to `"financial-news"` and pass one or more symbols in `symbols`.
2. Set `maxItems` to limit the total stories returned.
3. Execute the Run Protocol above and read rows where `recordType == "financialNews"`.

Example input:

```json
{
  "target": "financial-news",
  "symbols": ["AAPL", "MSFT"],
  "maxItems": 20
}
```

## Gotchas

- **One `target` per run**: Each run executes a single `target` and ignores input fields that belong to other targets. Start a separate run when you need multiple data types.
- **Pass Barchart ticker symbols or quote URLs, not free-text names**: Free-text names or exchange annotations (such as `"Gasoil Low Sulphur"` or `"G (ICE/EU)"`) fail symbol resolution. Use exact Barchart symbols (e.g., `AAPL`, `CLF27`, `LFG27`) or Barchart quote page URLs.
- **Market-wide scans vs. symbol filtering**: `symbols` is required for `financial-news`, `stock-etf-quote`, `options-chain`, and `ticker-option-flow`. For `unusual-options-activity` and `most-active-options`, omit `symbols` for a market-wide scan; supplying `symbols` restricts results to those underlyings.
- **`expiration` overrides `expirationSelection`**: When `expiration` (`YYYY-MM-DD`) is set on `options-chain`, only that date is returned regardless of `expirationSelection`. Leave `expiration` unset to use `all` or `nearest`.
- **`sortBy` support on `ticker-option-flow`**: `volumeOpenInterestRatio` is only supported on `unusual-options-activity` and `most-active-options`. Use `volume`, `impliedVolatility`, `daysToExpiration`, or `expirationDate` for `ticker-option-flow`.
- **Mixed row types in `ticker-option-flow`**: Dataset output contains both `tickerOptionFlow` trade rows and `tickerOptionFlowSummary` aggregate rows. Always filter by `recordType` before summing metrics.
- **First-match deduplication**: When multiple submitted symbols match the same story or item, only the first eligible match is saved, with `symbol` set to the first matching input.
- **Omitted optional fields and delayed feeds**: Unavailable source fields are omitted rather than null-filled, and quotes reflect Barchart's public feed, which may be delayed.
