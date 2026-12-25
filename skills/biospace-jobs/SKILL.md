---
name: biospace-jobs
description: "Search public BioSpace life-sciences and biotech job listings or extract structured job data from BioSpace job URLs via the Apify API. Use when finding biotech, pharma, or clinical jobs by keyword, therapeutic area, modality, job function, location, or recency, enriching known BioSpace job URLs, or tracking biotech hiring and published salaries."
---

# BioSpace Jobs

Run the [BioSpace Jobs](https://apify.com/maximedupre/biospace-jobs?fpr=qn4m5w) Apify Actor (`maximedupre~biospace-jobs`) to collect structured public job listings from BioSpace.

## Run protocol

Every workflow uses plain `curl` with the `APIFY_TOKEN` environment variable. See the [API tab](https://apify.com/maximedupre/biospace-jobs/api?fpr=qn4m5w) for additional API options and the [pricing tab](https://apify.com/maximedupre/biospace-jobs/pricing?fpr=qn4m5w) for pay-per-event costs.

1. Start a run with your JSON input:

```bash
RUN_RESPONSE=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~biospace-jobs/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>')
RUN_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.defaultDatasetId')
```

2. Poll the run until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

Read [references/output-schema.md](references/output-schema.md) when you need the complete list of dataset fields and types to filter or transform results. For every input field and constraint, see the [input schema](https://apify.com/maximedupre/biospace-jobs/input-schema?fpr=qn4m5w).

## Use case 1: Search BioSpace jobs with domain filters

Use this workflow to find open life-sciences roles matching a keyword and optional therapeutic-area, modality, job-function, location, or recency filters.

1. Build a search input with `"target": "search"`, a `searchQuery`, any narrowing filter arrays (`therapeuticAreas`, `modalities`, `jobFunctions`, `locations`), an optional `recencyDays` integer, and a positive `maxItems` cap:

```json
{
  "target": "search",
  "searchQuery": "clinical scientist",
  "recencyDays": 30,
  "therapeuticAreas": ["oncology"],
  "modalities": ["antibodies"],
  "jobFunctions": ["research"],
  "locations": ["Boston"],
  "maxItems": 25
}
```

2. Run the Actor using the Run protocol above.
3. Verify `STATUS` is `SUCCEEDED` and fetch the dataset JSON.
4. Present the matching roles using `title`, `employer`, `location.text`, `postedDate`, `jobUrl`, and `salary` when present.

## Use case 2: Enrich specific BioSpace job URLs

Use this workflow when you already have one or more public BioSpace job or detail page URLs and need their structured descriptions, classifications, application links, and salary details.

1. Build a URL input with `"target": "urls"` and `jobUrls` as an array of `{"url": "..."}` objects:

```json
{
  "target": "urls",
  "jobUrls": [
    {
      "url": "https://jobs.biospace.com/job/3098349/sr-manager-medical-communications-congress-strategy"
    }
  ],
  "maxItems": 10
}
```

2. Run the Actor using the Run protocol above.
3. Verify `STATUS` is `SUCCEEDED` and fetch the dataset JSON.
4. Extract the needed fields (`description`, `applicationUrl`, `employerUrl`, `therapeuticAreas`, `modalities`, `jobFunctions`, `salary`) from each returned record.

## Use case 3: Track recent biotech hiring and published salaries

Use this workflow to monitor fresh postings over a rolling window and compare employers, locations, and published compensation ranges.

1. Build a search input with `"target": "search"`, a broad `searchQuery`, a short `recencyDays` window (such as `7`), and a `maxItems` limit sized for your sample:

```json
{
  "target": "search",
  "searchQuery": "biotech",
  "recencyDays": 7,
  "maxItems": 50
}
```

2. Run the Actor using the Run protocol above.
3. Verify `STATUS` is `SUCCEEDED` and fetch the dataset JSON.
4. Group records by `employer` or `location.text` to summarize hiring volume, and filter for records where `salary` is present to compare `salary.minAmount`, `salary.maxAmount`, `salary.currency`, and `salary.period`.

## Gotchas

- **One target per run**: `target` is required (`"search"` or `"urls"`). Fields belonging to the other target are silently ignored, so run separate jobs when you need both a keyword search and specific URLs.
- **Unbounded runs when `maxItems` is omitted or `0`**: Leaving `maxItems` empty or setting it to `0` collects all available results until BioSpace is exhausted. Set a positive integer (such as `25`) to keep run time and pay-per-event cost predictable.
- **Optional output fields**: Only `jobId`, `title`, `employer`, and `location.text` are guaranteed on every record. Treat `salary`, `description`, `applicationUrl`, `postedDate`, and `location` subfields (`city`, `region`, `country`, `remoteStatus`) as optional when parsing.
- **Deduplication**: The Actor saves the first eligible occurrence of each job and ignores later duplicates within the same run.
- **Public pages only**: Login-gated, private, or removed BioSpace job URLs are skipped rather than returned.
