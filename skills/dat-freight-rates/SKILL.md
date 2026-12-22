---
name: dat-freight-rates
description: "Gets public DAT Trendlines freight data with the Apify Actor maximedupre/dat-freight-rates: national spot and contract rates per mile for dry van, flatbed, reefer, and intermodal, load-to-truck ratios by state or province and over time, load posting trends, and the national diesel price. Use when a user asks for current or historical trucking rates, wants to benchmark a load quote or rate per mile, compare spot with contract rates, find tight or loose truck markets, chart freight demand, or summarize the freight market or diesel cost."
---

# DAT freight rates

Run the Apify Actor [maximedupre/dat-freight-rates](https://apify.com/maximedupre/dat-freight-rates?fpr=qn4m5w) to get public DAT freight market data. It needs no DAT login, only the `APIFY_TOKEN` environment variable.

The data is national, plus state or province load-to-truck ratios. It has no lane, origin-destination, or shipment quotes, so present a rate as a national benchmark for the equipment type.

## Run the Actor

Each run returns one `resultType` and, for rate history, one `rateType`, so a question that needs two of either needs two runs. Every saved row is charged, plus a run start charge ([pricing](https://apify.com/maximedupre/dat-freight-rates/pricing?fpr=qn4m5w)). All fields: [input schema](https://apify.com/maximedupre/dat-freight-rates/input-schema?fpr=qn4m5w). Other endpoints and response shapes: [API](https://apify.com/maximedupre/dat-freight-rates/api?fpr=qn4m5w).

Set `INPUT` to the JSON of your use case, then run this with `curl` and `jq`:

```bash
INPUT='{"resultType":"national-diesel-benchmark"}'
AUTH="Authorization: Bearer $APIFY_TOKEN"

RUN=$(curl -sS --fail-with-body -X POST \
  "https://api.apify.com/v2/acts/maximedupre~dat-freight-rates/runs" \
  -H "$AUTH" -H "Content-Type: application/json" -d "$INPUT") || { echo "$RUN"; exit 1; }
RUN_ID=$(printf '%s' "$RUN" | jq -r .data.id)
echo "RUN_ID=$RUN_ID"

while :; do
  RUN=$(curl -sS --fail-with-body \
    "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" -H "$AUTH") || { echo "$RUN"; exit 1; }
  STATUS=$(printf '%s' "$RUN" | jq -r .data.status)
  case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
  sleep 5
done
printf '%s' "$RUN" | jq '.data | {id, status, statusMessage, defaultDatasetId}'

DATASET_ID=$(printf '%s' "$RUN" | jq -r .data.defaultDatasetId)
curl -sS --fail-with-body \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" -H "$AUTH" > "items-$RUN_ID.json"
echo "items-$RUN_ID.json: $(jq length "items-$RUN_ID.json") rows"
```

Each run writes its own `items-<runId>.json`, so later steps can read the results of several runs. Then check the result before you answer:

1. `status` is `SUCCEEDED`. For any other status, report it with `statusMessage`. If the script stops after printing `RUN_ID`, the run still exists. Set `RUN_ID` to that value and `AUTH` as above, then run the script from the `while` loop on, instead of starting a second charged run.
2. The items file has rows for every equipment type and region you asked for. A run can succeed with rows missing or with none. Read the reason in `statusMessage` and in the log: `curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"`.

To cap spend, add `?maxTotalChargeUsd=<amount>` to the start URL, and tell the user when the cap cut the result short.

## Benchmark a rate per mile

For pricing a load, checking a quote, or "what is the van rate now?".

1. Pick `equipmentCategories` (`van`, `flatbed`, `reefer`, `intermodal`), `country` (`united-states` or `canada`), and `rateType`: `spot` (broker to carrier) or `contract`. Intermodal has only contract rates.
2. Run with this input:

   ```json
   {"resultType":"national-rate-history","rateType":"spot","country":"united-states","period":"weekly","equipmentCategories":["van","reefer"]}
   ```

3. Take the newest row of each rate type and equipment type, naming the items file of every run from step 2:

   ```bash
   jq -s 'add | group_by([.rateType, .equipmentCategory]) | map(max_by(.periodStart))' items-<runId>.json
   ```

4. Report `rate` in US dollars per mile with its `periodStart`. `rate` excludes fuel: add `fuelSurcharge` for an all-in figure, and say which one you quote. When a row has no `fuelSurcharge`, give the rate alone.

## Find tight and loose truck markets

For deciding where to send or reposition trucks, or where capacity will be hard to book.

1. Turn the user's places into codes such as `US-TX` or `CA-ON`. At least one is required. For a nationwide ranking, list every code from the [input schema](https://apify.com/maximedupre/dat-freight-rates/input-schema?fpr=qn4m5w), and tell the user the expected row count (regions times equipment types) first.
2. Run:

   ```json
   {"resultType":"regional-load-to-truck-ratios","regions":["US-CA","US-TX","US-GA","US-IL","CA-ON"],"equipmentCategories":["van"]}
   ```

3. Rank the regions separately for each equipment type:

   ```bash
   jq 'map(select(has("loadToTruckRatio"))) | group_by(.equipmentCategory) | map({equipmentCategory: .[0].equipmentCategory, ranking: sort_by(-.loadToTruckRatio)})' items-<runId>.json
   ```

4. Report the ratio with `loadCount` and `truckCount`. A high ratio means more loads for each truck, which favors carriers. A low ratio favors shippers and brokers. Flag ratios built on small counts.

## Chart rate and demand history

For trend charts, budget planning, spot versus contract gaps, or whether demand is rising.

1. Choose the series. Rates: `national-rate-history`. Demand against capacity: `national-load-to-truck-ratio-history`. Choose `period`: `weekly` reaches back about one year for rates and two for ratios, `monthly` about three years for rates and five for ratios.
2. Run once for each series:

   ```json
   {"resultType":"national-load-to-truck-ratio-history","period":"monthly","equipmentCategories":["van"]}
   ```

3. Join series on equipment type and date. Rate rows use `periodStart`, the first day of the period. Ratio rows use `periodDate`: the first day for a month, but the closing Saturday for a week. So match a weekly rate to the Saturday 0 to 6 days after its `periodStart`.

## Brief on the freight market

For a short "how is the market this week?" summary with fuel cost.

1. Run with `{"resultType":"national-trend-percentages"}`. It returns one row.
2. Run with `{"resultType":"national-diesel-benchmark"}`. It returns one row.
3. Report load posting changes (`weekOverWeekPercent`, `monthOverMonthPercent`, `yearOverYearPercent`), the US spot rate changes in `spotRateChanges`, and `dieselPrice` in US dollars per gallon with its `periodStart` and `fuelPrice...Percent` changes. These values are already percentages: `4.3` means 4.3%.
4. Say which optional values are absent rather than reading them as zero.

For actual dollar rates in the brief, add a run from [Benchmark a rate per mile](#benchmark-a-rate-per-mile).

## Gotchas

- History rows come oldest first within each equipment type, so `maxItems` or a spending cap keeps the oldest rows. Use them only to limit cost, not to get recent data.
- Over the API, an omitted `equipmentCategories` means every equipment type that fits. Name the types you need.
- DAT publishes no ratio for some places. `CA-NT`, `CA-NU`, and `CA-YT` alone can return nothing. A missing `loadToTruckRatio` means no ratio, not zero.
- Regional ratio rows carry no date. Describe them as the latest published figures and record when you fetched them.
- `rateType` and `country` apply only to rate history, `period` only to the two history types, and `regions` only to regional ratios.
