---
name: florida-license-lookup
description: "Looks up and verifies public Florida DBPR professional and contractor licenses, DFS insurance licenses, and FLOFR mortgage license holders via Apify. Use when verifying a Florida license number or NMLS ID, searching Florida contractors, engineers, CPAs, insurance agents, agencies, mortgage companies, branches, or loan originators, or checking license status, appointments, and regulatory actions."
---

# Florida License Lookup & Verify

Run the `maximedupre~florida-license-lookup` Apify Actor to query public Florida DBPR, DFS insurance, and FLOFR mortgage license registries.

Each run queries one `resultType` (`licenses` or `mortgages`) and one search method. See the [Actor Store page](https://apify.com/maximedupre/florida-license-lookup?fpr=qn4m5w) for an overview, the [input schema](https://apify.com/maximedupre/florida-license-lookup/input-schema?fpr=qn4m5w) for every field, the [pricing tab](https://apify.com/maximedupre/florida-license-lookup/pricing?fpr=qn4m5w) for pay-per-event costs, and the [API tab](https://apify.com/maximedupre/florida-license-lookup/api?fpr=qn4m5w) for endpoint reference.

## Run Protocol

Requires `APIFY_TOKEN` in the environment. Use plain `curl` so runs work without MCP setup or timeout limits.

1. Start the run with a JSON input body:

```bash
RUN_JSON=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~florida-license-lookup/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d @input.json)
RUN_ID=$(echo "$RUN_JSON" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_JSON" | jq -r '.data.defaultDatasetId')
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/${RUN_ID}" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
curl -sS \
  "https://api.apify.com/v2/datasets/${DATASET_ID}/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use Cases

### 1. Verify DBPR Licenses by Exact License Number

Use when you have one or more full Florida DBPR license numbers (including any class prefix such as `CGC`, `PE`, or `AC`) and want to confirm status, dates, addresses, and official `sourceUrl`.

1. Write `input.json` with `resultType: "licenses"`, `target: "dbprLicenseLookup"`, and `dbprLicenseNumbers`.
2. Optionally enable contractor business details (`includeBusinessPhone`, `includeBusinessWebsite`, `includeSupplementalBusinessAddress`) if verifying contractors; each enabled switch adds a small per-item charge only when a value is saved.
3. Run the Actor using the Run Protocol above and inspect `status`, `expirationDate`, `qualifierName`, and `sourceUrl`.

```json
{
  "resultType": "licenses",
  "target": "dbprLicenseLookup",
  "dbprLicenseNumbers": ["CGC000935"],
  "includeBusinessPhone": true,
  "includeBusinessWebsite": true
}
```

### 2. Search DBPR Licenses by Name, Profession, or Location

Use when you need to find Florida DBPR licensees by personal, business, or DBA name, or by profession and location.

1. Write `input.json` with `resultType: "licenses"` and `target: "dbprLicenseSearch"`.
2. Provide `names` (personal, business, DBA, or last names) and optional `profession`, `cities`, `county`, `status`, `maxResultsPerName`, and `maxResults`.
3. If searching without `names`, supply an exact DBPR `profession` label together with `cities` or `county`, because DBPR requires a bounded query.
4. Run the Actor using the Run Protocol above and review each returned license row.

```json
{
  "resultType": "licenses",
  "target": "dbprLicenseSearch",
  "names": ["Smith"],
  "cities": ["Miami"],
  "maxResults": 10
}
```

### 3. Verify DFS Insurance Licenses by License Number or NPN

Use when you have Florida Department of Financial Services (DFS) license numbers or National Producer Numbers (NPNs) and want to verify status, appointments, carriers, and continuing education.

1. Write `input.json` with `resultType: "licenses"`, `target: "insuranceLicenseLookup"`, `insuranceIdentifiers`, and `insuranceIdentifierType` (`"licenseNumber"` or `"npn"`).
2. Keep all IDs in `insuranceIdentifiers` to the same type; start a second run if you have both license numbers and NPNs.
3. Run the Actor using the Run Protocol above and inspect `status`, `nationalProducerNumber`, `appointments`, and `continuingEducation`.

```json
{
  "resultType": "licenses",
  "target": "insuranceLicenseLookup",
  "insuranceIdentifierType": "licenseNumber",
  "insuranceIdentifiers": ["W123456"]
}
```

### 4. Search DFS Insurance Licenses by Name, Email, Category, or County

Use when finding Florida insurance agents, adjusters, or agencies by name, published email, license category, city, business county, or status.

1. Read [references/insurance-filters.md](references/insurance-filters.md) when setting `insuranceCategory` or `insuranceCounty`, because DFS requires exact menu labels.
2. Write `input.json` with `resultType: "licenses"`, `target: "insuranceLicenseSearch"`, and at least one filter (`names`, `insuranceEmail`, `insuranceCategory`, `cities`, `insuranceCounty`, or `insuranceStatus`).
3. Set `maxResults` to cap dataset size and cost.
4. Run the Actor using the Run Protocol above and review each returned DFS license record.

```json
{
  "resultType": "licenses",
  "target": "insuranceLicenseSearch",
  "insuranceCategory": "Property & Casualty",
  "insuranceCounty": "Dade",
  "insuranceStatus": "Valid",
  "maxResults": 20
}
```

### 5. Look Up Florida Mortgage License Holders by NMLS ID

Use when you have NMLS IDs for mortgage companies, branches, or loan originators and want their Florida Office of Financial Regulation (FLOFR) license statuses and optional company or regulatory details.

1. Read [references/mortgage-enrichment.md](references/mortgage-enrichment.md) if you need optional fields such as regulatory actions, company formation, former legal names, extra contacts, or loan originator workplace addresses.
2. Write `input.json` with `resultType: "mortgages"`, `mortgageMethod: "id"`, and `nmlsIds` (digits, `"NMLS #12345"`, or full registration URLs).
3. Run the Actor using the Run Protocol above and inspect `entityType`, `licenses[]`, `parentCompany`, and any requested enrichments.

```json
{
  "resultType": "mortgages",
  "mortgageMethod": "id",
  "nmlsIds": ["3030"],
  "includeRegulatoryActions": true,
  "includeCompanyFormation": true
}
```

### 6. Search Florida Mortgage Holders Statewide, by Name, or by Parent Company

Use when building a list of Florida mortgage companies, loan originators, or branches filtered by approval status, recent issue date, city, or contact availability.

1. Read [references/mortgage-enrichment.md](references/mortgage-enrichment.md) when combining contact requirements (`requirePhone`, `requireEmail`, `requireWebsite`) with extra-contact switches or configuring enrichment limits.
2. Write `input.json` with `resultType: "mortgages"` and choose `mortgageMethod`:
   - `"state"` with `mortgageEntity` (`"company"` or `"individual"`) for statewide screening.
   - `"name"` with `mortgageEntity` and `names` for name search.
   - `"parent"` with `names` (parent company names) and optional `includeInactiveBranches` for branch discovery.
3. Add optional filters (`activeOnly`, `issuedWithinDays`, `cities`, `requirePhone`, `requireEmail`, `requireWebsite`) and `maxResults`.
4. Run the Actor using the Run Protocol above and review each distinct holder row.

```json
{
  "resultType": "mortgages",
  "mortgageMethod": "state",
  "mortgageEntity": "company",
  "activeOnly": true,
  "issuedWithinDays": 90,
  "requireWebsite": true,
  "maxResults": 25
}
```

## Gotchas

- **One registry per run**: `resultType` is always required, and options belonging to other targets or methods are silently ignored. Start separate runs when querying DBPR, DFS, and FLOFR mortgages.
- **`maxResults` caps lookups too**: `maxResults` stops the run after that many total rows even for `dbprLicenseLookup`, `insuranceLicenseLookup`, and `mortgageMethod: "id"`. Omit `maxResults` or set it to `0` when you want every ID in your list returned.
- **Omitted fields mean unpublished, not an error**: Optional fields are left out of dataset rows whenever the registry does not publish them.
- **Snapshot vs. live verification**: Saved rows reflect what the public registry published when read. Always pass `sourceUrl` to the user when a current compliance decision depends on the license.
- **Scope boundary**: This Actor covers Florida DBPR, DFS insurance, and FLOFR mortgage registries only. It does not cover Florida driver licenses or other state agencies.
