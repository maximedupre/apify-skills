---
name: fazwaz-scraper
description: "Collect public Thailand property listings for sale or rent from FazWaz via Apify, including prices in THB and USD, floor area, bedrooms, photos, and agency details. Use when scraping FazWaz listings by Thai province or place, reusing a filtered FazWaz search URL, or extracting full property details from FazWaz property URLs."
---

# FazWaz Scraper

Run the [FazWaz Scraper](https://apify.com/maximedupre/fazwaz-scraper?fpr=qn4m5w) Apify Actor (`maximedupre~fazwaz-scraper`) over HTTP with `curl` and `APIFY_TOKEN`.

For the full list of input fields and defaults, see the [input schema](https://apify.com/maximedupre/fazwaz-scraper/input-schema?fpr=qn4m5w). For pay-per-event pricing, see the [pricing tab](https://apify.com/maximedupre/fazwaz-scraper/pricing?fpr=qn4m5w). For API parameters, see the [API tab](https://apify.com/maximedupre/fazwaz-scraper/api?fpr=qn4m5w). Read [references/output-fields.md](references/output-fields.md) when you need exact dataset field names, types, or which fields require `detail` depth.

## Run protocol

Use this 3-step `curl` flow for every use case below. Requires `APIFY_TOKEN` in the environment.

1. Start the run with your JSON input payload:
   ```bash
   RUN_RESPONSE=$(curl -sS -X POST \
     "https://api.apify.com/v2/acts/maximedupre~fazwaz-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d '<INPUT_JSON>')
   RUN_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.id')
   DATASET_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.defaultDatasetId')
   ```
2. Poll the run until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):
   ```bash
   while true; do
     STATUS=$(curl -sS \
       "https://api.apify.com/v2/actor-runs/$RUN_ID" \
       -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
     case "$STATUS" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
       *) sleep 5 ;;
     esac
   done
   ```
3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:
   ```bash
   curl -sS \
     "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

## Use cases

### 1. Market scan by Thai province or place

Use when you need a fast, low-cost overview of sale or rental listings in one or more Thai provinces or places (such as Bangkok, Phuket, or Pattaya) with structured filters.

1. Choose `target: "province"` and `depth: "overview"`.
2. Set `provinces`, `transaction` (`"sale"` or `"rent"`), and any optional filters (`propertyTypes`, `bedrooms`, `bathrooms`, `minPrice`, `maxPrice`, `completion`, `order`).
3. Set `maxResults` to cap listings per province, or omit it (or set `0`) to collect all available matches.
4. Execute the Run protocol with this input:
   ```json
   {
     "target": "province",
     "provinces": ["Bangkok", "Phuket"],
     "transaction": "sale",
     "propertyTypes": ["condo"],
     "bedrooms": ["1", "2"],
     "maxPrice": 8000000,
     "order": "newest",
     "depth": "overview",
     "maxResults": 50
   }
   ```
5. Read the returned JSON array. Key overview fields include `listingId`, `listingUrl`, `title`, `priceThb`, `priceUsd`, `pricePerSqmThb`, `bedrooms`, `bathrooms`, `indoorAreaSqm`, `province`, `district`, `projectName`, and `discoveredFrom`.

### 2. Full property details by province

Use when you need property-page fields that listing cards omit: full `description`, complete `photos`, `amenities`, `developerName`, `latitude`, `longitude`, `agencyName`, and `agencyPhone`.

1. Choose `target: "province"` and `depth: "detail"`.
2. Keep `maxResults` tight if you only need a sample, because `detail` mode fetches each property page and bills the detail listing event.
3. Execute the Run protocol with this input:
   ```json
   {
     "target": "province",
     "provinces": ["Pattaya"],
     "transaction": "rent",
     "propertyTypes": ["villa", "house"],
     "bedrooms": ["3", "4"],
     "completion": "completed",
     "order": "priceAsc",
     "depth": "detail",
     "maxResults": 20
   }
   ```
4. Read [references/output-fields.md](references/output-fields.md) if you need the full list of detail-only fields.

### 3. Scrape a filtered FazWaz search URL

Use when the user already has a public FazWaz search or results URL with custom filters (such as a specific subdistrict, project, or URL query parameters) that should be preserved as-is.

1. Choose `target: "resultsUrls"`.
2. Put each URL inside an object with a `url` key under `resultsUrls`.
3. Set `depth` (`"overview"` or `"detail"`) and `maxResults` (applied per results URL).
4. Execute the Run protocol with this input:
   ```json
   {
     "target": "resultsUrls",
     "resultsUrls": [
       {
         "url": "https://www.fazwaz.com/property-for-sale/thailand/chon-buri/pattaya"
       }
     ],
     "depth": "overview",
     "maxResults": 30
   }
   ```
5. Collect the dataset items using the Run protocol.

### 4. Extract full details for specific property URLs

Use when you already have one or more public FazWaz property-detail URLs and want to enrich or monitor those exact listings.

1. Choose `target: "propertyUrls"`.
2. Put each property-detail URL inside an object with a `url` key under `propertyUrls`.
3. Omit `depth` and `maxResults` because `propertyUrls` always returns full property details for every submitted URL.
4. Execute the Run protocol with this input:
   ```json
   {
     "target": "propertyUrls",
     "propertyUrls": [
       {
         "url": "https://www.fazwaz.com/property-sales/1-bedroom-condo-for-sale-at-the-line-phahol-pradipat-in-phaya-thai-bangkok-u6003334"
       }
     ]
   }
   ```
5. Collect the dataset items using the Run protocol.

## Gotchas

- **One target per run:** `target` is required (`province`, `resultsUrls`, or `propertyUrls`). Fields belonging to other targets are silently ignored, so passing `provinces` with `target: "resultsUrls"` has no effect.
- **URL fields require objects:** `resultsUrls` and `propertyUrls` expect `[{"url": "https://..."}]`, not plain strings. `resultsUrls` rejects property-detail URLs, and `propertyUrls` rejects search/results URLs.
- **`maxResults` is per source:** In `province` and `resultsUrls` runs, `maxResults` caps results per province or per results URL, not across the entire run. Set `0` or omit it to collect all available listings.
- **Prices are in THB:** `minPrice` and `maxPrice` are always Thai baht, and `minPrice` must not exceed `maxPrice`.
- **Deduplication across overlapping inputs:** If the same listing appears in multiple provinces or URLs within one run, it is saved once with `discoveredFrom` set to the first source that found it.
- **Null fields in overview mode:** Overview and detail runs share the same 50-field row shape. Fields not shown on listing cards (such as `developerName`, `latitude`, `longitude`, `amenities`, `agencyName`, and `agencyPhone`) are `null` or `[]` in `overview` mode.
