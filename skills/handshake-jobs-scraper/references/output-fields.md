# Output fields

Read this when a use case needs the meaning of a row field.

| Field | Meaning |
| --- | --- |
| `id`, `url`, `title` | Job ID, public job link, job title. `id` identifies the job across runs. |
| `employer.id`, `name`, `url`, `logoUrl`, `industry`, `description`, `websiteUrl`, `glassdoorUrl` | Employer profile data. Only `name` is always present. |
| `employer.contactWebsiteUrl` | Site that gave the contact details, when it differs from `employer.websiteUrl`. |
| `employer.emails`, `phones`, `socialUrls`, `paymentTechnologies`, `paymentProcessors`, `commercePlatforms` | Present only when the matching `include...` input is `true` and values were found. |
| `employer.careersUrl` | A single URL string. Absent when `includeEmployerCareersLink` is off or no careers link was found. |
| `roleTypes` | Handshake role categories. Can be empty. |
| `employmentTypes` | Published classes such as `full-time`, `part-time`, `intern`. |
| `locations` | Objects with optional `label`, `city`, `region`, `country`, `latitude` and `longitude`. Without a city, the coordinates are the middle of the state or country, not a work address. For a remote job with no office, entries can be countries where applicants may live. |
| `workplace` | Array of `remote`, `hybrid`, `on-site`. A job can list several. |
| `compensation.minAmount`, `maxAmount` | Lower and upper pay. Both hold the same number when one amount is published. |
| `compensation.currency`, `cadence`, `schedule` | ISO currency code, pay period (`hour`, `month`, `year`), and the published schedule label. |
| `benefitTypes` | Benefit and extra-pay labels, with no amounts or eligibility. |
| `postedAt`, `firstActiveAt`, `postingExpiresAt` | Posting, first active and expiry dates, with times when available. |
| `startDate`, `endDate` | Days the work begins and ends, such as `2027-06-06`. |
| `matchedSearchTerm`, `matchedSearchPageUrl` | Search term or submitted listing URL that led to the job. |
| `rank`, `listingComputedAt` | Position in the listing preview before filtering, starting at 1, and when Handshake compiled the list. Jobs outside the preview can lack a rank. |
| `relatedCities` | Other cities Handshake suggests on the search page, each with `rank`, `name` and `url`. |
| `postingCategory`, `jobDuration`, `applicationUrl` | Job or internship category, duration and application link. |
| `descriptionHtml`, `descriptionText` | Description as HTML and as plain text. Read and analyze `descriptionText`, which has HTML codes turned into normal characters. `descriptionHtml` stays as Handshake publishes it, so it can show leftover codes such as `&#xa;`. |

Example row (shortened):

```json
{"id":"12242487","url":"https://app.joinhandshake.com/public/jobs/12242487","title":"Museum Collections & Visitor Experience Internship with Kelleys Island Historical Association","employer":{"id":"1181523","name":"Kelleys Island Historical Association"},"postingCategory":"Internship","employmentTypes":["part-time","intern"],"locations":[{"label":"Kelleys Island, Ohio","city":"Kelleys Island","region":"Ohio","country":"United States"}],"workplace":["on-site"],"compensation":{"minAmount":15,"maxAmount":15,"currency":"USD","cadence":"hour","schedule":"Hourly Wage"},"postedAt":"2026-12-17T17:34:41+00:00","startDate":"2027-06-06","endDate":"2027-08-08","descriptionText":"..."}
```
