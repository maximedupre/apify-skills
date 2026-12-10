---
name: yachtworld
description: "Scrapes YachtWorld boats for sale through the Apify Actor maximedupre~yachtworld: asking prices, price drops, specs, engines, locations, and broker contacts, by search filters, search page URLs, or listing URLs, with optional monitoring of new listings and price or sale-pending changes. Use when an agent needs YachtWorld yacht or boat listings, boat market prices or comparables, broker leads, details for specific YachtWorld listing links, or alerts for new boats and price drops."
---

# YachtWorld boat listings

This skill runs the [YachtWorld Boats Scraper](https://apify.com/maximedupre/yachtworld?fpr=qn4m5w) on Apify with plain curl. Each dataset item is one boat listing. All input fields are on the [input schema tab](https://apify.com/maximedupre/yachtworld/input-schema?fpr=qn4m5w). For the meaning of each output field, read [references/output-fields.md](references/output-fields.md) when you need a field that is not shown in the examples here.

## Run protocol

All use cases use the same three steps. `APIFY_TOKEN` must be set in the environment.

1. Start the run with the input JSON of the use case:

   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~yachtworld/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.

2. Poll the run every 10 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   Large searches can take many minutes. There is no time limit, so keep polling.

3. Get the results:

   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

If the status is not `SUCCEEDED`, report the status and the run's `data.statusMessage` instead of the results. Other API options are on the [API tab](https://apify.com/maximedupre/yachtworld/api?fpr=qn4m5w).

## Use cases

### 1. Search boats for sale with filters

Use this to find boats by type, condition, and maker, for example for buying research or price comparisons.

1. Set `discoveryMethod` to `search`.
2. In `searchCriteria`, set `boatType` (`all`, `power`, `sail`), `condition` (`all`, `new`, `used`), and `manufacturer` (the maker name as YachtWorld shows it). Leave out a filter to not filter on it.
3. Set `maxItems` to cap the number of listings and the cost. `0` or no value returns all matches.
4. Run the protocol.
5. Summarize with `askingPrice` and `currency`, `year`, `length`, `location`, and `listingUrl`. Compare prices only inside the same currency, because the Actor does not convert currencies.

```json
{
  "discoveryMethod": "search",
  "searchCriteria": { "boatType": "sail", "condition": "used", "manufacturer": "Beneteau" },
  "maxItems": 50
}
```

### 2. Scrape a YachtWorld search page URL

Use this when the user has a YachtWorld search with filters the search criteria do not cover, such as model, country, price range, or length.

1. Set `discoveryMethod` to `searchLinks`.
2. Put each full search page URL in `urls` as `{ "url": "..." }`.
3. Set `maxItems`, then run the protocol.

```json
{
  "discoveryMethod": "searchLinks",
  "urls": [{ "url": "https://www.yachtworld.com/boats-for-sale/type-sail/make-hinckley/country-united-states/" }],
  "maxItems": 100
}
```

### 3. Get details and broker contacts for specific listings

Use this when the user gives one or more boat listing links and wants specs, engines, or the broker.

1. Set `discoveryMethod` to `listingLinks`.
2. Put each listing URL in `urls`.
3. Run the protocol. Read `engines`, `broker.name`, `broker.phone`, `broker.location`, `salePending`, and `description`.

```json
{
  "discoveryMethod": "listingLinks",
  "urls": [{ "url": "https://www.yachtworld.com/yacht/2010-chris-craft-corsair-28-9890370/" }]
}
```

### 4. Monitor a search for new boats and price changes

Use this for alerts on a search that runs again later, for example on a schedule.

1. Build the input as in use case 1 or 2.
2. Add `"monitor": true` and a `monitorName`. Use the same `monitorName` on every later run of the same search, because the Actor compares each run with the earlier runs of that name. Use a different name for each different search.
3. Run the protocol. The first run returns all matches as `newListing`. Later runs return only changed listings.
4. Report each item by its `monitoring.events` values: `newListing`, `priceChanged`, `salePendingChanged`.

```json
{
  "discoveryMethod": "search",
  "searchCriteria": { "boatType": "power", "condition": "used", "manufacturer": "Sea Ray" },
  "monitor": true,
  "monitorName": "used-sea-ray",
  "maxItems": 0
}
```

## Gotchas

- `urls` is required for `searchLinks` and `listingLinks` and is ignored for `search`. Use full `https://www.yachtworld.com/` URLs.
- Monitoring does not work with `listingLinks`. To watch one boat, monitor a search that includes it.
- An empty dataset from a monitoring run is a normal result: nothing changed.
- Price changes are detected only when the currency stays the same.
- Cost is per saved listing plus a small start charge, so set `maxItems` for broad searches. For prices, see the [pricing tab](https://apify.com/maximedupre/yachtworld/pricing?fpr=qn4m5w).
