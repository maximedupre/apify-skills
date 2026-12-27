---
name: freelancer-profile-scraper
description: "Collects public freelancer profiles from Contra, Upwork, and PeoplePerHour. Use when an agent needs a candidate shortlist by skill, role, location, or rate; profiles from supported marketplace links; or Contra portfolio projects and testimonials for candidate review."
---

# Freelancer Profile Scraper

Run [Freelancer Profile Scraper](https://apify.com/maximedupre/freelancer-profile-scraper?fpr=qn4m5w) to collect public professional details and source links. Choose one workflow below, save its JSON as `input.json`, then follow the shared run protocol. Use separate runs for separate marketplaces or filter sets.

Consult the [input schema](https://apify.com/maximedupre/freelancer-profile-scraper/input-schema?fpr=qn4m5w) for field definitions and exact enum choices, [pricing](https://apify.com/maximedupre/freelancer-profile-scraper/pricing?fpr=qn4m5w) for cost estimates, and the [API tab](https://apify.com/maximedupre/freelancer-profile-scraper/api?fpr=qn4m5w) for API details. A run start is charged even if no profiles are saved; profiles and optional Contra projects and testimonials have separate charges.

## 1. Build a candidate shortlist

1. Select `contra`, `upwork`, or `peopleperhour` in `marketplace`. Enter each skill or role as a phrase in `keywords`; all phrases use the same filters. Contra also accepts `specialization` without keywords.
2. Set a positive `maxItems` to bound the number of saved profiles across the run. Add only filters supported by that marketplace:

   | Marketplace | Filters |
   | --- | --- |
   | Contra | `specialization`, `location`, `minHourlyRate`, `maxHourlyRate` |
   | Upwork | `country`, `region`, `earnings`, `minBilledHours`, `minJobSuccess`, `talentBadge`, `minHourlyRate`, `maxHourlyRate` |
   | PeoplePerHour | `location`, `minRating` |

   Rate filters use USD, with a nonnegative minimum no greater than the maximum. Upwork country and region values must match schema labels. `minBilledHours` is a nonnegative integer; `minJobSuccess` is an integer from 0 to 100. `minRating` is a number from 0 to 5. For Contra location searches, use a unique, complete place label so the source can resolve it.
3. Use this example for a small Contra shortlist, or change the marketplace and its supported filters:

   ```json
   {"marketplace":"contra","keywords":["graphic designer"],"maxItems":8}
   ```

4. Run the protocol below. Return a shortlist with `profileUrl` and available `name`, `headline`, `skills`, `location`, and `hourlyRate`; explain any missing details rather than inventing them.

## 2. Collect profiles from an existing marketplace search

1. Select `contraLinks` for Contra directory, hire, category, or profile URLs, or `upworkLinks` for Upwork talent search URLs. Put links in `sourceUrls` as objects containing `url`.
2. Use a valid source URL and a positive profile limit. For example:

   ```json
   {"marketplace":"upworkLinks","sourceUrls":[{"url":"https://www.upwork.com/nx/search/talent/?q=graphic%20designer"}],"maxItems":8}
   ```

3. Keep supported criteria in the source URL and add only compatible filters from workflow 1. Upwork links require HTTPS, the path `/nx/search/talent/`, and a nonempty `q` query. Individual Upwork profile links are unsupported. Conflicting URL and input criteria can fail the search; rate bounds are intersected and minimum hours and Job Success Score use the stricter minimum.
4. Run the shared protocol. Return saved profile links and requested professional fields. For repeated collections, compare records using `marketplace` and `profileId` when available, falling back to `profileUrl`.

## 3. Review Contra work samples and testimonials

1. Read [Contra review options](references/contra-review.md) when collecting portfolio projects or testimonials; it explains switches, per-profile limits, and output interpretation.
2. Choose Contra search or Contra links and explicitly enable the needed collections. Example:

   ```json
   {"marketplace":"contra","keywords":["brand designer"],"maxItems":5,"includePortfolioProjects":true,"maxPortfolioProjects":2,"includeTestimonials":true,"maxTestimonials":2}
   ```

3. Run the shared protocol. Review collected project descriptions and testimonial text alongside each profile's skills and source link. Cite project URLs when available and attribute testimonials to their source; treat them as public statements rather than independently verified performance.

## Shared run protocol

Use plain `curl` with `APIFY_TOKEN` supplied through the environment. The commands require a shell and `jq`; run them in a dedicated working directory so the response files belong to this run. Keep the token out of logs and shell tracing.

1. Start the asynchronous run with the chosen `input.json`:

   ```sh
   curl --fail-with-body --silent --show-error \
     --request POST \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     --header 'Content-Type: application/json' \
     --data-binary @input.json \
     'https://api.apify.com/v2/acts/maximedupre~freelancer-profile-scraper/runs' \
     --output run.json
   run_id=$(jq -er '.data.id' run.json)
   ```

   Continue only if the request and ID extraction succeed. If the POST response is lost, check existing runs before starting another paid run.

2. Poll that run until terminal. This loop imposes no client-side run deadline:

   ```sh
   while :; do
     curl --fail-with-body --silent --show-error \
       --header "Authorization: Bearer $APIFY_TOKEN" \
       "https://api.apify.com/v2/actor-runs/$run_id" \
       --output status.json || break
     status=$(jq -er '.data.status' status.json) || break
     case "$status" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 10
   done
   ```

   A polling HTTP or JSON error is not completion: resolve it and resume polling the same run ID. Continue to retrieval only after a terminal status is confirmed.

3. Fetch the default dataset using the ID from the terminal response:

   ```sh
   dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
   curl --fail-with-body --silent --show-error \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     --output profiles.json
   ```

   Continue only if ID extraction and retrieval succeed. For large datasets, retrieve additional pages with `offset` and `limit` until exhausted. On `FAILED`, `ABORTED`, or `TIMED-OUT`, label any dataset rows as partial and report `data.statusMessage` from `status.json`. On `SUCCEEDED`, report the saved profile count and requested findings; zero rows means no saved matches, not proof that no freelancers exist.

## Gotchas

- `marketplace` is required. UI prefills for marketplace, keywords, and profile limit are not API defaults: set them explicitly. Omitting `maxItems` or setting it to 0 collects until the source is exhausted.
- Search choices use `keywords`; link choices use `sourceUrls`. Fields belonging to other choices are ignored. PeoplePerHour accepts keyword searches only.
- Output contains one row per saved profile, with `marketplace` and `profileUrl`; other fields depend on public source data. Keep unknown values missing. Upwork hidden earnings are unknown, and `earnings: "none"` selects confirmed zero earnings.
- Upwork `earnings` choices are `none`, `1-99`, `100-999`, `1000-9999`, and `10000+`. `talentBadge` choices are `topRated`, `topRatedPlus`, and `risingTalent`; a Rising Talent URL criterion conflicts with a Top Rated criterion.
- `hourlyRate` may contain `amount` and `currency`, or range `text`. Preserve that distinction when comparing candidates. The Actor provides neither `websiteUrl` nor `socialLinks`.
