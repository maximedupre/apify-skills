---
name: company-domains
description: "Finds company website domains from a list of company names, and builds B2B company lists by keyword, location, industry, size, or website technology, with optional business emails, phones, social profiles, traffic, revenue, and people, using the Apify Actor maximedupre/company-domains. Use when the user wants to turn company names into domains or URLs, enrich a CRM or account list, build a lead or prospect list, find websites that use a tool such as Shopify or HubSpot, or count companies to size a market."
---

# Company domains and leads

Runs the Apify Actor [maximedupre/company-domains](https://apify.com/maximedupre/company-domains?fpr=qn4m5w) with `curl` and the `APIFY_TOKEN` environment variable. Runs are billed to the token owner per saved row and per added extra.

Pick the use case:

- The user has company names: [Resolve names to domains](#resolve-names-to-domains).
- The user describes the companies they want: [Build a company list](#build-a-company-list).
- The user asks how many companies match: [Count matching companies](#count-matching-companies).

## Run the Actor

Every use case runs its input through these steps. Save the input as `input.json`; it must include `resultType`.

1. Start the run. Set `maxTotalChargeUsd` to the most the user is willing to spend; the run stops saving companies near it.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~company-domains/runs?maxTotalChargeUsd=1" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId`.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Large runs take a while, so keep polling.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the rows, also after a status other than `SUCCEEDED`, because rows saved before the stop are kept and already paid.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Read the run log for warnings. A rejected input, an unmatched name, or incomplete results show there, and the run can still be `SUCCEEDED` with no rows.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

All input fields are on the [input schema tab](https://apify.com/maximedupre/company-domains/input-schema?fpr=qn4m5w), prices on the [pricing tab](https://apify.com/maximedupre/company-domains/pricing?fpr=qn4m5w), and other API clients on the [API tab](https://apify.com/maximedupre/company-domains/api?fpr=qn4m5w).

## Extra data

Company rows hold `websiteUrl`, plus a company name where available. Turn on only the extras the user needs, because each one added to a company is charged.

| Input switch | Row field | Limit field (default; `0` means all) |
| --- | --- | --- |
| `includeEmails` | `emails` | `maxEmailsPerCompany` (5) |
| `includePhones` | `phones` | `maxPhonesPerCompany` (5) |
| `includeSocialProfiles` | `socialProfiles` | `maxSocialProfilesPerCompany` (8) |
| `includeRelatedSubdomains` | `relatedSubdomains` | `maxRelatedSubdomainsPerCompany` (10) |
| `includePeople` | `people` (`name`, `role`) | `maxPeoplePerCompany` (10) |
| `includeTechnologies` | `technologies` (`name`, `category`) | `maxTechnologiesPerCompany` (20) |
| `includePrivacyLabels` | `privacyComplianceLabels` | `maxPrivacyLabelsPerCompany` (10) |
| `includeTraffic` | `traffic` | |
| `includeWebsiteAds` | `websiteHasAds` | |
| `includeWebsiteAgency` | `websiteAgency` | |
| `includePopularityRank` | `popularityRank` | |
| `includeTechnologySpend` | `technologySpend` | |
| `includeSalesRevenue` | `salesRevenue` | |
| `includeProductCount` | `productCount` (Shopify stores) | |
| `includeStockTicker` | `stockTicker` | |

`websitePagesPerCompany` (default 4) caps the website pages visited for emails, phones, and social profiles. Raise it when contacts are missing and the user accepts a slower run.

## Resolve names to domains

For CRM cleanup and account lists: one likely official website per name.

1. Collect the names into `companyNames`.
2. Add `countryOrRegion` or `city` only when all the names share that place. They are strict filters: a name with no company found there gets no row. Run one batch per place.
3. Turn on any [extra data](#extra-data) the user asked for.
4. [Run the Actor](#run-the-actor):

   ```json
   {
     "resultType": "companies",
     "companyNames": ["OpenAI", "Stripe"],
     "includeEmails": true
   }
   ```

5. Join rows back to the user's list on `companyName`, which is the submitted name with outer spaces removed. Rows can arrive in any order.
6. Report each name without a row as not found.
7. Compare `matchedCompanyName` and `websiteUrl` with each name, and flag doubtful pairs. The lookup takes one top match without checking that it is the company meant, so a similar name can return another company's website.

## Build a company list

For prospecting and market research: companies that match filters.

1. Read [references/search-filters.md](references/search-filters.md) before writing the input; several filters cannot be combined.
2. Set `findCompaniesBy` to `companySearch` and add the filters. Without it the Actor looks up names and ignores the filters.
3. Set `maxItems`. Without it the run returns every match, and each one is charged.
4. Turn on the [extra data](#extra-data) the user wants to see. A filter such as `hasEmail` or `minRevenue` selects companies but does not add the value to the row.
5. [Run the Actor](#run-the-actor). Fintech companies of 10 to 200 people in the United States:

   ```json
   {
     "resultType": "companies",
     "findCompaniesBy": "companySearch",
     "industries": ["Fintech"],
     "countryOrRegion": "United States",
     "minEmployees": 10,
     "maxEmployees": 200,
     "maxItems": 25
   }
   ```

   Canadian websites using Shopify that have a business email, with the emails:

   ```json
   {
     "resultType": "companies",
     "findCompaniesBy": "companySearch",
     "technologies": ["Shopify"],
     "countryOrRegion": "Canada",
     "hasEmail": true,
     "includeEmails": true,
     "maxItems": 25
   }
   ```

6. Sort the rows by `searchPosition`, then deliver them. `companyName`, `location`, `industry`, and `employeeCount` can be missing from a search row.

## Count matching companies

For sizing a market or checking a search before paying for its rows. One run returns one row, `{"resultType": "matchCount", "matchCount": <number>}`.

1. Read the match count section of [references/search-filters.md](references/search-filters.md); counting accepts fewer filters than a search.
2. Set `resultType` to `matchCount` and add filters from one group.
3. [Run the Actor](#run-the-actor):

   ```json
   {
     "resultType": "matchCount",
     "industries": ["Fintech"],
     "countryOrRegion": "United States"
   }
   ```

4. Report the number as an estimate of company records. A company search with the same filters can return a different number.

## Gotchas

- A `websiteUrl` can differ in form (`www.`, trailing `/`, sometimes a page path). Match and deduplicate records by domain, not by the exact URL.
- A missing extra means it was not found or could not be read, not that the company has none. It is not charged. Near `maxTotalChargeUsd`, extras can also be left out.
- Emails, phones, and social profiles are not verified. Tell the user to check them before outreach.
- `people` can include former or wrongly linked people.
- `websiteHasAds: true` shows signs of ad selling or an ad network, not that ads are showing now.
- There is no input for looking up a company from its domain. A search `keywords` value can match a word in a domain.
