---
name: rozee-pk-jobs-scraper
description: "Scrape public Rozee.pk job listings by keyword, city, job type, industry, experience, or Rozee.pk URLs using the Apify API. Use when finding Pakistan job openings on Rozee.pk, benchmarking salaries and required skills, extracting jobs from Rozee.pk search or city pages, or fetching full details for specific Rozee.pk job links."
---

# Rozee.pk Jobs Scraper

Extract public job listings from Rozee.pk into structured JSON via the `maximedupre~rozee-pk-jobs-scraper` Apify Actor. No Rozee.pk account, cookies, or login is required.

For full input field details, see the [input schema](https://apify.com/maximedupre/rozee-pk-jobs-scraper/input-schema?fpr=qn4m5w). For run costs and pay-per-event tiers, see [pricing](https://apify.com/maximedupre/rozee-pk-jobs-scraper/pricing?fpr=qn4m5w). For Actor overview and API options, see the [Actor Store page](https://apify.com/maximedupre/rozee-pk-jobs-scraper?fpr=qn4m5w) and [API tab](https://apify.com/maximedupre/rozee-pk-jobs-scraper/api?fpr=qn4m5w).

## Run protocol

Every use case below runs the Actor with `curl` and the `APIFY_TOKEN` environment variable.

1. Start the run with `POST` and the use case's JSON input body:

```bash
RUN_ID=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~rozee-pk-jobs-scraper/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>' | jq -r '.data.id')
```

2. Poll the run status until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  RUN_JSON=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN")
  STATUS=$(echo "$RUN_JSON" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
```

3. When `STATUS` is `SUCCEEDED`, read `defaultDatasetId` and fetch the JSON items:

```bash
DATASET_ID=$(echo "$RUN_JSON" | jq -r '.data.defaultDatasetId')
curl -sS \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

If `STATUS` is not `SUCCEEDED`, inspect the run log at `GET https://api.apify.com/v2/actor-runs/$RUN_ID/log` to diagnose invalid filter values or removed URLs.

## Use cases

### 1. Track new role openings by keyword and city

Use when searching for current jobs by role keyword and optionally narrowing to a Rozee.pk city (such as `Lahore`, `Karachi`, `Islamabad`, or `International`).

1. Build the input JSON with `findJobsBy: "search"`, one or more role keywords in `targets`, an optional exact Rozee.pk city name in `location`, and a positive `maxItems` limit:

```json
{
  "findJobsBy": "search",
  "targets": ["software engineer", "backend developer"],
  "location": "Lahore",
  "maxItems": 25
}
```

2. Run the Actor using the Run protocol above.
3. Read `jobId`, `title`, `company`, `location.city`, `postedDate`, `applyByDate`, and `sourceUrl` from the returned JSON array. If a job matches multiple keywords, it appears once with `target` set to the first matching keyword.

### 2. Benchmark salaries and skills for a market segment

Use when analyzing pay ranges, experience requirements, or in-demand skills for a specific industry, job type, or minimum experience level.

1. Read [references/filters.md](references/filters.md) before setting `jobType`, `industry`, or `experience` so the values match Rozee.pk's exact enum strings.
2. Build the input JSON with `findJobsBy: "search"` and your chosen filters. Omit `targets` to include all roles matching the filters:

```json
{
  "findJobsBy": "search",
  "industry": "Information Technology",
  "jobType": "Full Time/Permanent",
  "experience": "3 Years",
  "maxItems": 50
}
```

3. Run the Actor using the Run protocol above.
4. Aggregate `salary` (`min`, `max`, `hiddenMin`, `hiddenMax`, `currency`, `period`, `isHidden`), `skills`, `experienceMinYears`, `experienceMaxYears`, and `careerLevel` from the dataset items.

### 3. Extract jobs from Rozee.pk search, city, or category pages

Use when the user already has one or more Rozee.pk listing page URLs (such as a city page, category page, or filtered search URL).

1. Build the input JSON with `findJobsBy: "links"`, the listing page URLs in `startUrls`, and a positive `maxItems` limit:

```json
{
  "findJobsBy": "links",
  "startUrls": [
    { "url": "https://www.rozee.pk/jobs-in-lahore" }
  ],
  "maxItems": 30
}
```

2. Run the Actor using the Run protocol above.
3. Consume the returned job items. Each item's `target` holds the input URL that discovered it.

### 4. Fetch full details for specific Rozee.pk job URLs

Use when enriching a known list of direct Rozee.pk job links with full descriptions, deadlines, skills, and application links.

1. Build the input JSON with `findJobsBy: "links"` and the direct job URLs in `startUrls`:

```json
{
  "findJobsBy": "links",
  "startUrls": [
    { "url": "https://www.rozee.pk/associate-software-engineer-islamabad-jobs-2040619" }
  ]
}
```

2. Run the Actor using the Run protocol above.
3. Extract `descriptionText`, `descriptionHtml`, `skills`, `applyMethod`, `applyUrl`, `applyByDate`, `company`, `companyUrl`, and `isConfidentialEmployer` from each returned item.

## Gotchas

- **Mode isolation**: `findJobsBy: "search"` ignores `startUrls`, and `findJobsBy: "links"` ignores `targets`, `location`, `jobType`, `industry`, and `experience`. Always set `findJobsBy` to match the fields you supply so your filters are not silently dropped.
- **Strict filter spelling**: `jobType`, `industry`, `experience`, and `location` must match Rozee.pk's exact spelling (for example `AutoMobile` and `E-Commerce / E- Business`). An unrecognized value stops the run immediately; check the run log for the accepted list.
- **Unlimited runs when `maxItems` is omitted or `0`**: leaving `maxItems` unset or `0` scrapes every matching job, which can produce large datasets and higher pay-per-event charges. Set a positive integer `maxItems` unless you intentionally want all results.
- **Hidden salaries**: when `salary.isHidden` is `true`, `salary.min` and `salary.max` are empty, and any salary range Rozee.pk holds appears in `salary.hiddenMin` and `salary.hiddenMax`. Check `salary.isHidden` before computing averages.
- **Confidential employers**: when `isConfidentialEmployer` is `true`, `company` and `companyUrl` are null or omitted because the employer hides its identity on Rozee.pk.
- **Independent location lists**: `location.cities`, `location.cityIds`, `location.provinceIds`, and `location.coordinates` are separate lists in source order; array indices do not pair entries across lists.
