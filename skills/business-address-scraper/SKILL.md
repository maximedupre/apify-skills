---
name: business-address-scraper
description: "Extracts published physical business addresses, contacts, legal details, and address-bearing UCC filings using the Apify Business Address Scraper Actor. Use when enriching company websites with physical addresses, discovering local businesses by term or category, auditing eBay business sellers, looking up Florida business registrations, collecting UCC filings, or monitoring business address changes."
---

# Business Address Scraper

Run the [Business Address Scraper](https://apify.com/maximedupre/business-address-scraper?fpr=qn4m5w) Apify Actor (`maximedupre~business-address-scraper`) to collect structured physical business addresses or address-bearing UCC filings.

- Full field reference: [Input schema](https://apify.com/maximedupre/business-address-scraper/input-schema?fpr=qn4m5w)
- Event costs and pricing: [Pricing](https://apify.com/maximedupre/business-address-scraper/pricing?fpr=qn4m5w)
- API endpoints: [API tab](https://apify.com/maximedupre/business-address-scraper/api?fpr=qn4m5w)

## Prerequisites

Require `APIFY_TOKEN` in the environment. If it is unset, stop and ask the user for an Apify API token.

## Run protocol

Use plain `curl` so runs work in any environment without MCP setup or client timeouts.

1. Start the Actor run with a JSON input body:

```bash
RUN_JSON=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~business-address-scraper/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d @input.json)

RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_JSON" | jq -r '.data.defaultDatasetId')
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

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

3. If `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" > results.json
```

If `STATUS` is not `SUCCEEDED`, report the status and run ID to the user instead of reading partial data.

## Use cases

For additional `findBusinessesBy` modes, eBay marketplaces, Florida filters, and monitoring field groups, read [references/input-modes.md](references/input-modes.md).

### 1. Enrich company websites with physical addresses

Use when you have company domains or URLs and need their published physical addresses and contact details.

1. Write `input.json` with `resultType: "businessAddresses"`, `findBusinessesBy: "websites"`, and each domain or URL as an object inside `websites`:

```json
{
  "resultType": "businessAddresses",
  "findBusinessesBy": "websites",
  "websites": [
    { "url": "https://stripe.com" },
    { "url": "shopify.com", "country": "CA" }
  ],
  "websitePages": 5,
  "maxItems": 20
}
```

2. Run the Actor using the Run protocol.
3. Extract `businessName`, `domain`, `fullAddress`, `streetAddress`, `city`, `region`, `postalCode`, `country`, `emails`, and `phones` from `results.json`.

### 2. Discover local businesses by term, name, or category

Use when building a local business list by keyword, business name, or category within a city, radius, map bounds, or US/Canada service area.

1. Choose `findBusinessesBy` (`"terms"`, `"names"`, or `"categories"`) and fill its matching list (`businessTerms`, `businessNames`, or `categories`).
2. Set `searchAreaType` (`"named"`, `"distance"`, or `"bounds"`) with `location`, `distanceKm`, or `bounds` — or use `serviceArea` for US/Canada service-area lookups.
3. Write `input.json`, adding optional quality filters (`requireEmail`, `requirePhone`, `excludeClosed`, `minimumRating`) or enrichments (`includeWebsiteContacts`, `includeReviews`, `includeEmailDomainChecks`):

```json
{
  "resultType": "businessAddresses",
  "findBusinessesBy": "terms",
  "businessTerms": ["specialty coffee roasters"],
  "searchAreaType": "named",
  "location": "Austin, TX",
  "excludeClosed": true,
  "requireEmail": true,
  "maxItems": 25
}
```

4. Run the Actor using the Run protocol and inspect `results.json`.

### 3. Audit eBay business sellers and legal details

Use when you need registered business addresses, seller metrics, or named legal representatives for eBay business sellers across supported marketplaces.

1. Pick an eBay lookup mode (`ebayKeywords`, `ebayCategories`, `ebaySellers`, or `ebayLinks`) and set `ebayMarketplace` (defaults to `"Germany"`). See [references/input-modes.md](references/input-modes.md) for all 12 supported marketplaces.
2. Write `input.json`. Set `includeLegalRepresentatives: true` only when named legal representatives are needed, because it adds a per-seller event charge.

```json
{
  "resultType": "businessAddresses",
  "findBusinessesBy": "ebayKeywords",
  "ebayKeywords": ["espresso machine"],
  "ebayMarketplace": "Germany",
  "minimumSellerFeedback": 100,
  "includeLegalRepresentatives": true,
  "maxItems": 20
}
```

3. Run the Actor using the Run protocol.
4. Read address fields together with `ebaySeller` (`username`, `storeName`, `feedbackScore`, `positiveFeedbackPercent`) and `legalRepresentatives` from `results.json`.

### 4. Look up Florida business registrations

Use when researching Florida corporate registrations by name prefix, ZIP code, street, officer, registered agent, EIN, or recent processing dates.

1. Choose a Florida mode (`floridaNames`, `floridaPostal`, `floridaStreets`, `floridaOfficers`, `floridaAgents`, `floridaTaxIds`, or `newFlorida`) and fill its matching input array. Read [references/input-modes.md](references/input-modes.md) when combining status, entity-type, or `newFlorida` date-range filters.
2. Write `input.json`:

```json
{
  "resultType": "businessAddresses",
  "findBusinessesBy": "floridaPostal",
  "floridaPostal": ["33131"],
  "floridaStatus": "active",
  "maxItems": 25
}
```

3. Run the Actor using the Run protocol.
4. Read `businessName`, `fullAddress`, `relatedAddresses`, `registrationStatus`, `registrationNumber`, `registeredAgent`, and `officers` from `results.json`.

### 5. Collect address-bearing UCC filings

Use when performing credit, lien, or debtor due diligence across Connecticut, Colorado, Oregon, or New York City.

1. Write `input.json` with `resultType: "uccFilings"`, one or more `jurisdictions`, and optional `debtorName` and `activeLiensOnly` filters:

```json
{
  "resultType": "uccFilings",
  "jurisdictions": ["Connecticut", "Colorado"],
  "debtorName": "ACME",
  "activeLiensOnly": true,
  "maxFilingsPerJurisdiction": 10,
  "maxItems": 20
}
```

2. Run the Actor using the Run protocol.
3. Read `filingId`, `jurisdiction`, `filingType`, `filedAt`, `lapsesAt`, `lienStatus`, `debtors`, `securedParties`, and `collateral` from `results.json`.

### 6. Monitor business address and contact changes

Use when tracking new, changed, departed, or returned businesses across repeated runs of the same lookup scope.

1. Run your chosen `businessAddresses` input once with `monitoringResults: "snapshots"` (default) to establish the baseline.
2. On subsequent runs with the same scope, set `monitoringResults: "changes"` and optionally restrict `monitorFields` to the field groups you care about:

```json
{
  "resultType": "businessAddresses",
  "findBusinessesBy": "websites",
  "websites": [
    { "url": "https://stripe.com" }
  ],
  "monitoringResults": "changes",
  "monitorFields": ["addresses", "contacts", "status"],
  "maxItems": 20
}
```

3. Run the Actor using the Run protocol.
4. Inspect each row's `monitoring` object (`changeType`, `firstObservedAt`, `lastObservedAt`, `comparedAt`, `previousObservation`).

## Gotchas

- **`websites` items are objects, not strings**: Passing `["https://stripe.com"]` fails input validation; wrap each entry as `{"url": "https://stripe.com"}` with an optional two-letter `country`.
- **`websites` mode skips plain-text-only addresses**: It extracts structured address data from submitted and linked same-site pages (up to `websitePages`) plus published directory records for that website, so pages with only unstructured prose addresses return no row and incur no row charge.
- **Always set `resultType`**: `resultType` (`"businessAddresses"` or `"uccFilings"`) is required; omitting it rejects the run.
- **Only the active mode's list is read**: Lists for other `findBusinessesBy` modes are ignored, so match the input array to `findBusinessesBy`.
- **`serviceArea` replaces `location` and `bounds`**: Leave `location` and `bounds` unset when using `serviceArea`, because combining them conflicts on search scope.
- **Set `maxItems` during exploration**: Leaving `maxItems` unset or `0` collects all available results, which can run longer and cost more than intended on broad queries.
- **Missing address parts are omitted**: The Actor leaves out `streetAddress`, `city`, `region`, `postalCode`, or `country` when the source does not show them clearly; handle optional fields defensively in downstream code.
