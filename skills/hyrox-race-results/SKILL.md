---
name: hyrox-race-results
description: "Collects published HYROX race results, rankings, station splits, running-leg splits, and non-finisher statuses from the official HYROX timing portal via the Apify Actor maximedupre~hyrox-race-results. Use when fetching HYROX leaderboards, analyzing station or run split times, comparing multi-day or multi-format events, auditing disqualifications and penalties, or building historical HYROX datasets across seasons."
---

# HYROX Race Results Scraper

Run the Apify Actor `maximedupre~hyrox-race-results` to collect published HYROX race results from the official timing portal.

- Store page: [HYROX Race Results Scraper](https://apify.com/maximedupre/hyrox-race-results?fpr=qn4m5w)
- Full input reference: [Input schema](https://apify.com/maximedupre/hyrox-race-results/input-schema?fpr=qn4m5w)
- Pricing and billable events: [Pricing](https://apify.com/maximedupre/hyrox-race-results/pricing?fpr=qn4m5w)
- API details: [API](https://apify.com/maximedupre/hyrox-race-results/api?fpr=qn4m5w)

## Run protocol

Requires `APIFY_TOKEN` in the environment. Every workflow below uses this three-step curl sequence:

1. Start the run with a JSON input body (replace `<INPUT_JSON>` with the use case's payload):

```bash
RUN_RESPONSE=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~hyrox-race-results/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>')
RUN_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.defaultDatasetId')
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
curl -sS \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" > results.json
```

Read [references/output-schema.md](references/output-schema.md) when mapping dataset fields, parsing `stationSplits` and `runningLegSplits`, or deduplicating rows across runs.

## Use cases

### 1. Benchmark a single event and division

Use when an athlete or coach needs rankings and split times for one specific event, race format, and race day.

1. Set `seasons` to the exact HYROX source-season number (for example `"7"` for `24/25`, `"8"` for `25/26`, `"9"` for `26/27`), `events` to the exact portal event name, and `raceFormats` to the format without gender or day.
2. Narrow with `raceDays` and optionally `genders` (`"Men"`, `"Women"`, `"Mixed"`). Set `maxItems` to `0` for the full division, or a positive integer for a quick sample.
3. Run the protocol above with this input:

```json
{
  "seasons": ["7"],
  "events": ["2025 Valencia"],
  "raceFormats": ["HYROX PRO DOUBLES"],
  "raceDays": ["Saturday"],
  "maxItems": 20
}
```

4. Read `finishTime`, `runningTotalTime`, `transitionTime`, `stationSplits`, and `runningLegSplits` from `results.json`.

### 2. Collect multi-day or multi-format event results

Use when analyzing a full weekend across multiple race days, genders, or formats, or when combining `Overall` standings with race-day lists.

1. Pass all target formats in `raceFormats`.
2. Omit `raceDays` and `genders` to collect every published day and gender for those formats. Add `"standings": ["Overall"]` only if you want combined standings (omitting `raceDays` with `standings` set collects standings only; passing both collects both).
3. Set `maxItems` to `0` so the shared row limit does not cut off later days or formats.
4. Run the protocol above with this input:

```json
{
  "seasons": ["9"],
  "events": ["2026 Seoul"],
  "raceFormats": ["HYROX", "HYROX DOUBLES"],
  "maxItems": 0
}
```

5. If you merge multiple runs, deduplicate using `(season, raceCode, resultId)` as described in [references/output-schema.md](references/output-schema.md).

### 3. Audit non-finishers, disqualifications, and penalties

Use when studying DNF/DQ rates, disqualification reasons, or station penalties for a race.

1. Set `includeNonFinishers` to `true` alongside your target `seasons`, `events`, and `raceFormats`.
2. Run the protocol above with this input:

```json
{
  "seasons": ["8"],
  "events": ["2025 Valencia"],
  "raceFormats": ["HYROX PRO"],
  "genders": ["Men", "Women"],
  "includeNonFinishers": true,
  "maxItems": 0
}
```

3. Filter `results.json` by `resultStatus` (`finished`, `didNotFinish`, `disqualified`, `noResult`) and inspect `disqualificationReason` and `penalties`.

### 4. Collect Youngstars or cross-season datasets

Use when gathering `HYROX YOUNGSTARS` results by age group, or pulling a format across all published seasons and events.

1. For Youngstars, use the exact Youngstars event name (often distinct from the main event), set `raceFormats` to `["HYROX YOUNGSTARS"]`, and optionally filter `ageGroups` (for example `["8-9 YRS"]`).
2. For cross-season collection, omit `seasons` and `events` and pass only `raceFormats` (plus `maxItems: 0` if you want every row).
3. Run the protocol above with this input:

```json
{
  "seasons": ["8"],
  "events": ["2026 Amsterdam - Youngstars"],
  "raceFormats": ["HYROX YOUNGSTARS"],
  "ageGroups": ["8-9 YRS"],
  "maxItems": 0
}
```

## Gotchas

- **Source seasons are not calendar years.** Pass `"7"` (`24/25`), `"8"` (`25/26`), or `"9"` (`26/27`) in `seasons`. Passing `"2025"` is invalid because HYROX indexes seasons sequentially.
- **Event names repeat across seasons.** Both season `"7"` and season `"8"` have an event named `"2025 Valencia"` with different races. Always pair `events` with `seasons` when targeting a specific race.
- **Keep format, gender, and day in separate fields.** Putting `"HYROX PRO - Friday"` or `"PRO Women"` in `raceFormats` fails validation. Use `raceFormats`, `genders`, `raceDays`, `ageGroups`, and `standings` separately; unavailable choices are reported in the run log and never silently replaced.
- **Relay events may omit gender.** Some team relay events list every team under every gender filter on the portal; the Actor omits `gender` for those rows, and setting `genders` returns no entrants. Leave `genders` empty for relay events.
- **Single shared `maxItems` limit.** A positive `maxItems` caps total rows across all selected seasons, events, formats, genders, and days combined. Set `maxItems` to `0` (or omit it) for complete collection.
- **Pay-per-event billing.** Each run charges a one-time start fee plus a per-entry fee for every saved dataset row. Check the [Pricing](https://apify.com/maximedupre/hyrox-race-results/pricing?fpr=qn4m5w) tab before running unfiltered cross-season jobs.
