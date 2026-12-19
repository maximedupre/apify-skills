---
name: handshake-jobs-scraper
description: "Collects public Handshake job listings (title, employer, pay, locations, workplace, dates, full descriptions) by keyword, location, search URL, job URL, or job ID by running the Handshake Jobs Scraper Apify Actor. Use when the user wants Handshake internships or entry-level jobs, alerts for new Handshake jobs, remote Handshake jobs, Handshake salary data, hiring research on named employers, or a lookup of specific Handshake job IDs."
metadata:
  actor: "maximedupre/handshake-jobs-scraper"
---

# Handshake Jobs Scraper

Runs the Apify Actor `maximedupre~handshake-jobs-scraper` with curl. Input is keywords, locations, Handshake links, or job IDs plus filters. Output is one dataset row per unique public job. No Handshake login is needed. See the [Store page](https://apify.com/maximedupre/handshake-jobs-scraper?fpr=qn4m5w).

Requires the `APIFY_TOKEN` environment variable. All use cases share the run steps below. For field types and meanings, read [output fields](references/output-fields.md).

## Run the Actor

1. Start the run with the use case's input. Save `data.id` and `data.defaultDatasetId` from the response.
   ```bash
   curl -fsS -X POST "https://api.apify.com/v2/acts/maximedupre~handshake-jobs-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d '{"search":{"keywords":["data analyst"]},"maxDiscoveryItems":50}'
   ```
2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Wait 10 seconds between polls.
   ```bash
   curl -fsS "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
3. Fetch the rows after any terminal status.
   ```bash
   curl -fsS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" -H "Authorization: Bearer $APIFY_TOKEN"
   ```
4. Done when the status is terminal and the dataset is fetched. On any other terminal status, follow the failed-run entry in Gotchas.

Choose one `discoveryMethod` per run. Use `search` for terms, `urls` for links or `jobIds` for IDs. The Actor infers the method only when one input group is populated. Set a positive `maxDiscoveryItems` to cap saved jobs. An omitted or zero limit allows all matches and can be costly. Check the [input schema](https://apify.com/maximedupre/handshake-jobs-scraper/input-schema?fpr=qn4m5w) for all options and the [API tab](https://apify.com/maximedupre/handshake-jobs-scraper/api?fpr=qn4m5w) for other endpoints.

## Search jobs by keyword, location, or role

1. Put terms under `search`. Use `keywords` for alternative terms, `locations` for cities or regions and `roleCategories` for Handshake role names or slugs. Terms in one list are alternatives, and a job must match every list you fill. Empty search lists trigger a software engineer search.
2. Add job filters at the top level. Use `internshipsOnly` for internships and `workplace` to restrict results to one arrangement. Use `includeRemote` to add remote listings to a location or role search. It has no effect on a search with keywords alone.
   ```json
   {"search":{"keywords":["marketing"]},"internshipsOnly":true,"workplace":"remote","postedWithinDays":30,"maxDiscoveryItems":100}
   ```
3. Run the Actor. Present each match with `title`, `employer.name`, `locations[].label`, `workplace`, `postedAt` and `url` where available.
4. If few jobs match, report the filters used. If the log says Handshake has no job page for a city and role, `includeCityListings` searches all roles in that city instead. Keep any broader search results separate.

## Compare published pay

1. Choose a search. Before setting a pay threshold or measuring disclosure, read [pay filters](references/pay.md).
   ```json
   {"search":{"keywords":["data analyst"]},"compensationFilter":{"amount":25,"currency":"USD","cadence":"hour"},"maxDiscoveryItems":50}
   ```
2. Run the Actor. Count rows with and without pay.
3. Group by `compensation.cadence` and `compensation.currency` before comparing minimum and maximum amounts.

## Research employer hiring

1. Select the search scope and put full or partial names in `employers`. This filters the search results, so counts apply only to that scope.
   ```json
   {"search":{"locations":["Honolulu"]},"employers":["Department of Education"],"includeEmployerCareersLink":true,"maxDiscoveryItems":10}
   ```
2. Enable only requested employer details. For careers links, contact or technology options and their charges, read [references/employer-options.md](references/employer-options.md) before running.
3. Run the Actor and group by `employer.name`. Count jobs, list `roleTypes` and locations, and include requested employer fields.

## Collect jobs from links or IDs

1. Before preparing links or IDs, read [Handshake links and IDs](references/links.md). Put links in `startUrls`.
   ```json
   {"discoveryMethod":"urls","startUrls":[{"url":"https://joinhandshake.com/find-jobs/san-antonio-tx/"}],"maxDiscoveryItems":20}
   ```
2. For numeric IDs, use a separate input.
   ```json
   {"discoveryMethod":"jobIds","jobIds":["12242487"],"maxDiscoveryItems":1}
   ```
3. Run the Actor for each applicable input. Merge rows by `id` and report missing requested IDs separately.

## Monitor a search for new jobs

1. Before starting or changing a monitor, read [search history](references/monitoring.md). Choose the search and monitoring mode.
   ```json
   {"search":{"roleCategories":["Accounting"]},"monitoring":"new","maxDiscoveryItems":50}
   ```
2. Run the Actor and report returned jobs with their IDs, links and available posting dates.
3. Repeat the same search on each requested check.

## Gotchas

- Check warnings even on success. A read or save warning can mean partial results. Inspect the log with `curl -fsS "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"`.
- A run with unusable input, such as two filled input groups and no `discoveryMethod`, ends as `SUCCEEDED` with zero rows. Read `data.statusMessage` before reporting that no jobs match.
- For a failed, aborted or timed-out run, mark saved rows as partial. Report the run ID, status, row count and relevant log lines if `statusMessage` is empty. A generic read error with zero rows leaves the number of matches unknown. Check the budget before retrying because another run can incur charges.
- Filters such as `postedWithinDays` exclude jobs missing the required value. A public listing can expose fewer jobs than its displayed total.
- Check optional fields before use. `compactDetails` drops HTML and the employer summary, `maxDescriptionLength` limits plain text and `omitEmptyValues` removes empty fields.
- Check [pricing](https://apify.com/maximedupre/handshake-jobs-scraper/pricing?fpr=qn4m5w) for saved jobs and optional employer details before estimating costs.
