---
name: linkedin-company-scraper
description: "Scrapes public LinkedIn company pages in bulk with the Apify Actor maximedupre~linkedin-company-scraper: website, industry, size, employee and follower counts, locations, phone numbers, employee statistics, jobs, and recent posts, with no LinkedIn login. Use when enriching a list of companies (LinkedIn URLs, slugs, names, or website domains) with LinkedIn data, or when finding LinkedIn companies by keyword with location, industry, and size filters for prospecting or market research."
---

# LinkedIn Company Scraper

Runs the [LinkedIn Company Scraper](https://apify.com/maximedupre/linkedin-company-scraper?fpr=qn4m5w) on Apify through its REST API. It returns company facts and public employee previews. It does not return personal emails or full employee lists.

## Run protocol

All use cases use these steps. They need only `curl`, `jq`, and the `APIFY_TOKEN` environment variable, so no MCP server is necessary and long runs are not cut off.

1. Write the input JSON to `input.json`.
2. Start the run and keep the run ID:
   ```bash
   RUN=$(curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~linkedin-company-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json)
   RUN_ID=$(echo "$RUN" | jq -r '.data.id')
   ```
3. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```bash
   while :; do
     R=$(curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN")
     S=$(echo "$R" | jq -r '.data.status')
     case "$S" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done
   DATASET_ID=$(echo "$R" | jq -r '.data.defaultDatasetId')
   ```
4. Fetch the results:
   ```bash
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > companies.json
   ```
5. If the status is not `SUCCEEDED`, still fetch the dataset, then read the run log at `https://api.apify.com/v2/actor-runs/$RUN_ID/log` to see which targets failed and why.

Every input field is described on the [input schema tab](https://apify.com/maximedupre/linkedin-company-scraper/input-schema?fpr=qn4m5w). The field meanings are in [references/output-fields.md](references/output-fields.md); read it when you map results to a CRM or a spreadsheet.

## Use case 1: Enrich a company list with LinkedIn data

Use this when you have companies and need their LinkedIn facts, such as website, size, industry, headquarters, and phone numbers.

1. Make one `companyTargets` entry for each company. Set `type` to `url` for a LinkedIn company URL, `slug` for the part after `/company/`, `name` for a plain company name, or `domain` for its website domain. Company URLs can use numeric IDs, regional or mobile hosts, page sections, or no URL scheme. Names and domains are skipped when the company match is unclear.
2. Run the [Run protocol](#run-protocol) with this input:
   ```json
   {
     "discoveryMethod": "companies",
     "companyTargets": [
       { "type": "url", "value": "https://www.linkedin.com/company/microsoft" },
       { "type": "slug", "value": "apify" },
       { "type": "name", "value": "Stripe" }
     ],
     "maxItems": 0
   }
   ```
3. Join each row back to your list with `matchedInput`. If a target has no row, read its warning in the run log.

## Use case 2: Find companies by keyword for prospecting

Use this to build a lead list of companies, for example construction firms in London.

1. Get the exact filter values first. `location`, `industry`, and `companySize` match only the exact text from a LinkedIn About section, for example `London, England`, `Construction`, or `51-200 employees`. A near value, such as `London`, returns no companies. Leave a filter out when you are not sure.
2. Set `maxItems` to cap the cost, because a broad query can match many companies.
3. Choose `details`: `basic` returns each validated company name and LinkedIn company URL; `full` reads each profile.
4. Run the [Run protocol](#run-protocol) with this input:
   ```json
   {
     "discoveryMethod": "search",
     "queries": ["construction"],
     "location": "London, England",
     "industry": "Construction",
     "companySize": "51-200 employees",
     "details": "full",
     "maxItems": 50
   }
   ```
5. To enrich `basic` results later, pass the returned URLs to Use case 1.

## Cost

Each saved company row is one charged event, plus a small start charge for each run. Rows in `basic` and `full` mode cost the same. Read the [pricing tab](https://apify.com/maximedupre/linkedin-company-scraper/pricing?fpr=qn4m5w) for current prices, and estimate `maxItems` × row price before large runs.

## Gotchas

- `companyTargets` entries are objects with `type` and `value`, not plain strings. A plain string list fails input validation.
- `discoveryMethod` decides which fields are read. In `companies` mode the search fields are ignored, and in `search` mode `companyTargets` is ignored.
- `languageHint` (default `en`) sets the language of `industry` and `companySize` in the output. Use the same language when you compare these values or use them as search filters.
- Empty fields are normal. LinkedIn does not show every field on every public page.
- A run can end `FAILED` when no company could be saved, for example when LinkedIn could not be reached. Read the run log, then retry the failed targets in a new run.
