---
name: xing-companies-scraper
description: "Scrapes public Xing company profiles from URLs, slugs, or company names via the Apify API, returning firmographics, locations, contacts, job and employee previews, legal notices, and optional website emails or employer-review links. Use when enriching DACH company lists, collecting B2B contact emails from company websites, tracking employer branding and hiring signals on Xing, or verifying German corporate imprint and legal notice details."
---

# Xing Companies Scraper

Run the public [Xing Companies Scraper](https://apify.com/maximedupre/xing-companies-scraper?fpr=qn4m5w) Actor (`maximedupre~xing-companies-scraper`) over HTTP with `curl` and `APIFY_TOKEN`.

- Full input schema: [Input schema tab](https://apify.com/maximedupre/xing-companies-scraper/input-schema?fpr=qn4m5w)
- Pay-per-event pricing: [Pricing tab](https://apify.com/maximedupre/xing-companies-scraper/pricing?fpr=qn4m5w)
- API reference: [API tab](https://apify.com/maximedupre/xing-companies-scraper/api?fpr=qn4m5w)
- Output field map: read [references/output-fields.md](references/output-fields.md) when mapping dataset JSON fields to downstream schemas or filtering nested arrays.

## Run protocol

Every workflow below uses the same three-step HTTP sequence. Require `APIFY_TOKEN` in the environment before starting.

1. Start the run with a JSON input body:

```bash
RUN_JSON=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~xing-companies-scraper/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d @input.json)
RUN_ID=$(printf '%s' "$RUN_JSON" | jq -r '.data.id')
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS_JSON=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN")
  STATUS=$(printf '%s' "$STATUS_JSON" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
DATASET_ID=$(printf '%s' "$STATUS_JSON" | jq -r '.data.defaultDatasetId')
curl -sS \
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -o results.json
```

## Use cases

### 1. Enrich a DACH company list from Xing URLs, slugs, or names

Use this workflow when you have a list of target companies and need structured firmographics (`industry`, `companySizeMin`, `companySizeMax`, `foundedYear`, `city`, `countryCode`, `followersCount`, `employeesOnXing`, `summary`, `description`, `websiteUrl`).

1. Write `input.json` with `companyTargets` (full Xing URLs, exact slugs, or company names). Set `maxCompanies` to `0` to keep all matched profiles.

```json
{
  "companyTargets": [
    "https://www.xing.com/pages/sap",
    "bayer",
    "basf",
    "bmwgroup",
    "zalando"
  ],
  "maxCompanies": 0
}
```

2. Execute the Run protocol above.
3. Extract firmographics from `results.json`. Read [references/output-fields.md](references/output-fields.md) if you need the exact nullability or nested `locations` shape.

### 2. Build a B2B outreach list with company website emails

Use this workflow when you need public contact emails from each company's own website in addition to Xing's `contactEmail`, `contactPhone`, and `contactPeople`.

1. Write `input.json` with `includeWebsiteEmails: true`. Tune `maxWebsiteEmails` (default `10`; `0` keeps all found) and `maxWebsitePages` (default `5`, minimum `1`) to control crawl depth.

```json
{
  "companyTargets": [
    "https://www.xing.com/pages/sap",
    "zalando"
  ],
  "includeWebsiteEmails": true,
  "maxWebsiteEmails": 10,
  "maxWebsitePages": 5,
  "maxCompanies": 0
}
```

2. Execute the Run protocol above.
3. Combine `contactEmail`, `websiteEmails`, and `contactPeople` from `results.json`. Each company with at least one found website email incurs one extra `company-website-emails` charge; see the [Pricing tab](https://apify.com/maximedupre/xing-companies-scraper/pricing?fpr=qn4m5w).

### 3. Track employer branding and hiring signals across target accounts

Use this workflow when benchmarking open roles, employee footprint, and employer-review presence across competitors or prospects.

1. Write `input.json` with `includeEmployerReviewLink: true` to also collect `employerReviewUrl` from each company's website. Keep `maxEmployerReviewLinks` at `1` (each profile holds at most one link).

```json
{
  "companyTargets": [
    "https://www.xing.com/pages/sap",
    "bmwgroup",
    "zalando"
  ],
  "includeEmployerReviewLink": true,
  "maxEmployerReviewLinks": 1,
  "maxWebsitePages": 5,
  "maxCompanies": 0
}
```

2. Execute the Run protocol above.
3. Inspect `followersCount`, `employeesOnXing`, `employeePreview`, `jobPreview`, and `employerReviewUrl` in `results.json`. Each company with a found review link incurs one extra `company-employer-review-link` charge.

### 4. Verify DACH corporate identity and legal imprint data

Use this workflow for vendor onboarding, compliance checks, or due diligence requiring German/DACH Impressum details and corporate structure.

1. Write `input.json` with the target companies and website enrichment disabled so you only pay the base company-profile charge.

```json
{
  "companyTargets": [
    "https://www.xing.com/pages/zalando",
    "https://www.xing.com/pages/sap"
  ],
  "includeWebsiteEmails": false,
  "includeEmployerReviewLink": false,
  "maxCompanies": 0
}
```

2. Execute the Run protocol above.
3. Read `legalNotice`, `imprintUrl`, `foundedYear`, `locations`, and `relatedCompanies` from `results.json`.

## Gotchas

- **Direct URLs and slugs beat company names**: `companyTargets` does not perform general Xing keyword search; a company name is treated as a slug guess. Pass full `https://www.xing.com/pages/<slug>` URLs or exact slugs whenever available so targets resolve reliably.
- **Unmatched targets produce no row**: Unavailable or non-existent pages are skipped rather than emitting placeholder rows, and duplicate targets that resolve to the same page are saved only once.
- **Conditional fields and charges**: `websiteEmails` is present only when `includeWebsiteEmails` is `true`, and `employerReviewUrl` is present only when `includeEmployerReviewLink` is `true`. Companies with no website or no match get an empty `websiteEmails` array or `null` `employerReviewUrl` and no extra charge.
- **`employeesOnXing` vs `employeePreview`**: `employeesOnXing` is Xing's unfiltered employee total; `employeePreview` holds only the visible preview cards, so the two counts normally differ.
- **`summary` vs `description`**: `summary` is the short profile blurb; `description` is the full About text when Xing provides one. Neither field is copied into the other.
- **No Xing login required**: The Actor reads public Xing pages only; it never needs Xing cookies or credentials.
