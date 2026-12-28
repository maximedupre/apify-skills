---
name: hubspot-marketplace-scraper
description: "Collects public HubSpot App Marketplace listings and Solutions Directory partner profiles. Use when an agent needs to compare HubSpot integrations, shortlist implementation partners, or refresh known app listings and partner profiles through the Apify API."
---

# HubSpot Marketplace Scraper

Run [HubSpot Marketplace Scraper](https://apify.com/maximedupre/hubspot-marketplace-scraper?fpr=qn4m5w) to collect public listing data. It requires an Apify token, with no HubSpot login. Choose one `resultType` per run: `apps` or `partners`.

## Run protocol

Search filters apply only to `findBy: "search"` and the selected `resultType`; filters for the other result type are ignored.

1. Choose a use case below and save its JSON example as `input.json`, adjusting it to the request. Check the [input schema](https://apify.com/maximedupre/hubspot-marketplace-scraper/input-schema?fpr=qn4m5w) for every input field and accepted filter value. A positive `maxItems` caps saved records across the whole run, including URL lookups; omit it or use `0` for all available results.
2. Check the [pricing tab](https://apify.com/maximedupre/hubspot-marketplace-scraper/pricing?fpr=qn4m5w) for cost questions before estimating a run. Pricing includes a run start event and separate events for saved app listings and partner profiles. Choose a bounded sample when the requested scope is uncertain.
3. Use a private working directory for the files below. With `curl`, `jq`, and `APIFY_TOKEN` available, start the run asynchronously. Keep the token out of saved files and shell tracing.

   ```sh
   : "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
   curl --fail-with-body --silent --show-error \
     --request POST \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     --header 'Content-Type: application/json' \
     --data-binary @input.json \
     'https://api.apify.com/v2/acts/maximedupre~hubspot-marketplace-scraper/runs' \
     --output run.json
   run_id=$(jq -er '.data.id' run.json)
   ```

4. Poll the run until a terminal status. Asynchronous polling allows long runs without keeping a synchronous request open. On an HTTP error, inspect the response and keep the existing run ID; another POST creates another paid run.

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
     sleep 5
   done
   jq '.data | {id, status, statusMessage, defaultDatasetId}' status.json
   ```

5. After confirming a terminal status, fetch the dataset, including partial results from an unsuccessful run. A failed poll leaves the run status unresolved: resume polling that run before proceeding.

   ```sh
   dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
   curl --fail-with-body --silent --show-error \
     --header "Authorization: Bearer $APIFY_TOKEN" \
     "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     --output results.json
   jq 'length' results.json
   ```

   For exports requiring pagination, use `offset` and `limit` on this dataset endpoint until an empty page is returned. See the [API tab](https://apify.com/maximedupre/hubspot-marketplace-scraper/api?fpr=qn4m5w) for API usage. Report the terminal status, run ID, dataset ID, and saved row count; describe partial results as partial even when rows were saved.

## Compare HubSpot apps

1. Read [app research](references/app-research.md) when selecting app filters or interpreting install and pricing fields.
2. Start from this input to find certified integration candidates, then select relevant categories or search terms from the input schema:

   ```json
   {
     "resultType": "apps",
     "findBy": "search",
     "searchQueries": ["accounting"],
     "certifiedAppsOnly": true,
     "maxItems": 25
   }
   ```

3. Follow the run protocol. Compare returned `app` rows using `name`, `provider`, `categories`, `hubCompatibility`, `pricing`, `rating`, and `reviewCount` when present. Include `marketplaceUrl` for each candidate and distinguish missing evidence from an unsupported feature.

## Shortlist solutions partners

1. Read [partner discovery](references/partner-discovery.md) when selecting partner filters or preparing a partner shortlist.
2. Start from this input for implementation partners serving the United States; adjust the service and tier to the request:

   ```json
   {
     "resultType": "partners",
     "findBy": "search",
     "partnerCountries": ["United States"],
     "partnerServices": ["CRM Implementation"],
     "partnerTiers": ["Diamond", "Elite"],
     "maxItems": 25
   }
   ```

3. Follow the run protocol. Compare returned `solutionsPartner` rows by services, industries, countries, budget ranges, tier, and review evidence. Deliver a shortlist with source profile URLs and any missing qualification data.

## Refresh known listings or profiles

1. Choose `apps` for listing URLs or `partners` for profile URLs. Submit them as objects in `urls`; run the two result types separately. Use HTTPS URLs on `ecosystem.hubspot.com`, with `/marketplace/listing/<slug>` or `/marketplace/apps/<slug>` for apps and `/marketplace/solutions/<slug>` for partners.
2. Use this example for a known app; replace the URL with the requested listing.

   ```json
   {
     "resultType": "apps",
     "findBy": "urls",
     "urls": [
       {"url": "https://ecosystem.hubspot.com/marketplace/listing/salescookie"}
     ],
     "maxItems": 1
   }
   ```

3. Follow the run protocol. Match rows to a previous export by `rowType` and `id` when present, otherwise `marketplaceUrl`. Compare requested fields and retain both dated exports if tracking changes; the Actor returns current records, so the comparison happens after collection. Check warnings for submitted URLs with no matching row.

## Gotchas

- Use `findBy`, `searchQueries`, and `urls`. Older inputs using `findAppsBy`, `findPartnersBy`, `appSearchQueries`, `partnerSearchQueries`, `appUrls`, or `partnerUrls` must be translated to these shared fields so the intended discovery method is used.
- Empty `searchQueries` in search mode requests the full app catalog or partner directory. Set `maxItems` deliberately to avoid an unexpectedly broad paid collection.
- Unavailable optional fields are omitted. Treat absence as unknown rather than zero or false. Individual review text and sentiment are outside the Actor's output.
- `rank` describes a position within a search query and is omitted for URL lookups. Concurrent saving can put rows in a different order; sort explicitly for presentation.
- A timeout or resurrection is a recovery event, not evidence that a dataset is complete or unique. Inspect the final dataset and status before reporting counts. Preserve raw rows when checking duplicates by `rowType` plus `id` or `marketplaceUrl`; deleting duplicates from an export does not reverse charges. Automatic migration progress does not establish a general guarantee for manual resurrection.
