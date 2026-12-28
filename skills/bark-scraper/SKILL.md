---
name: bark-scraper
description: "Collects public Bark service-provider data by category and city, or enriches Bark profile and listing URLs. Use when an agent needs local provider shortlists, ratings and response times, known-provider enrichment, or public customer reviews from Bark.com."
---

# Bark Scraper

Run [Bark Scraper: Company Reviews by Category & City](https://apify.com/maximedupre/bark-scraper?fpr=qn4m5w) to collect one dataset row per provider, with available public profile details and embedded reviews. Choose a workflow below, save its input as `input.json`, then follow **Run and retrieve results**.

Consult the [input schema](https://apify.com/maximedupre/bark-scraper/input-schema?fpr=qn4m5w) for all input fields, the [pricing tab](https://apify.com/maximedupre/bark-scraper/pricing?fpr=qn4m5w) for cost questions, and the [API tab](https://apify.com/maximedupre/bark-scraper/api?fpr=qn4m5w) for integration details. Set an explicit `maxItems` to bound saved providers; omission or `0` collects all available providers. Run-start charges can apply even with no saved providers.

## 1. Build a local provider shortlist

1. Select the service categories, country directory, and cities to research. Each category is searched in each location.
2. Save this example as `input.json`, replacing the search values and result limit as needed:

   ```json
   {
     "targetType": "discovery",
     "categories": ["electricians"],
     "locations": [{"city": "london"}],
     "country": "gb",
     "locationLookupPageLimit": 50,
     "maxItems": 25
   }
   ```

3. Run and retrieve results using the shared protocol below.
4. Build the shortlist from `providerName`, `profileUrl`, `location`, `services`, `providerRating`, `reviewCount`, `hiresCount`, and `responseTime`. Preserve null values as unknown evidence. Keep `category`, `city`, `state`, and `listingUrl` as discovery context; use `profileUrl` as the provider identity across exports.

## 2. Refresh known Bark provider profiles

1. Collect complete public Bark company profile URLs from the user's records. This method reads those profiles directly.
2. Save input in this form, substituting the known URLs:

   ```json
   {
     "targetType": "profileUrls",
     "profileUrls": ["https://www.bark.com/en/gb/b/efficientmaintenanceltd/O1XzK/"],
     "maxItems": 1
   }
   ```

3. Run and retrieve results using the shared protocol below.
4. Join the export to existing records by canonical `profileUrl`. Enrich with `about`, `services`, `websiteUrl`, `publicEmails`, `publicPhoneNumbers`, ratings, and reviews when available. Discovery context and `description` can be null for direct profile runs because no listing summary was read.

## 3. Analyze customer feedback from a known listing

1. Select complete Bark category-and-city listing URLs for the market to study.
2. Save input in this form, replacing the listing and limit as needed:

   ```json
   {
     "targetType": "listingUrls",
     "listingUrls": ["https://www.bark.com/en/gb/electricians/london/"],
     "maxItems": 10
   }
   ```

3. Run and retrieve results using the shared protocol below. The Actor reads providers linked from the listing and enriches their profiles.
4. For review-level analysis or export, read [review analysis](references/review-analysis.md). Finish with themes supported by review text and provider links, and report how many providers and available reviews were analyzed.

## Run and retrieve results

Use a shell with `curl` and `jq` and an `APIFY_TOKEN` environment variable. Keep the token out of saved files and logs. Run the following in a working directory containing `input.json`; it saves the run state and results there. The asynchronous protocol keeps polling without imposing a total run deadline.

```bash
set -euo pipefail
: "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"

curl --fail-with-body --silent --show-error \
  --request POST \
  --header "Authorization: Bearer $APIFY_TOKEN" \
  --header 'Content-Type: application/json' \
  --data-binary @input.json \
  'https://api.apify.com/v2/acts/maximedupre~bark-scraper/runs' \
  --output run.json
run_id=$(jq -er '.data.id' run.json)

while true; do
  curl --fail-with-body --silent --show-error \
    --header "Authorization: Bearer $APIFY_TOKEN" \
    "https://api.apify.com/v2/actor-runs/$run_id" \
    --output run.json
  status=$(jq -er '.data.status' run.json)
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 5 ;;
  esac
done

dataset_id=$(jq -er '.data.defaultDatasetId' run.json)
curl --fail-with-body --silent --show-error \
  --header "Authorization: Bearer $APIFY_TOKEN" \
  "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
  --output results.json
jq --arg status "$status" \
  '{status: $status, savedProviders: length}' results.json
if [ "$status" != SUCCEEDED ]; then
  printf 'Run ended with %s; results may be partial. Inspect run.json and the run log.\n' "$status" >&2
  exit 1
fi
```

On an HTTP error, inspect the saved error response before retrying. If a run ID was already returned, resume polling that run rather than creating another charged run. Inspect the run log for skipped inputs, source failures, or unfinished searches before claiming complete coverage, including when status is `SUCCEEDED`.

## Gotchas

- `locations` takes objects such as `{"city":"london"}`. For US discovery, include `state`, for example `{"city":"Los Angeles","state":"CA"}`; omit it or use an empty string for other countries.
- Choose one `targetType`; fields belonging to the other methods are ignored. Reviews are always included when publicly available; `includeReviews` is no longer an input field.
- Some category-and-location pages show only a quote form and supply no provider rows. If the directory search hits `locationLookupPageLimit`, inspect the unfinished-search warning and raise that limit when broader coverage is needed.
- Providers are deduplicated within each run. A provider found under several searches has one row, so discovery context does not enumerate every matching category or location.
- `responseTime` is visible text, including minute, hour, day, or week signals. Retain its unit when comparing providers; null means no extracted signal, not zero response time.
- `description` is a listing summary and `about` is profile About text. Their length and literal entity text such as `&amp;` can differ; retain both source fields rather than treating them as duplicate normalized text.
- Public contact fields can be empty, and missing facts can be null. The Actor reads public Bark pages without Bark login credentials; it does not supply hidden contact details.
