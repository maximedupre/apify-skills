---
name: legal500
description: "Collect public Legal 500 ranked law-firm listings, tiers, editorial commentary, notable clients, ranked lawyers, websites, and offices via the Legal 500 Scraper Apify Actor. Use when shortlisting ranked law firms by jurisdiction and practice area, scraping specific Legal 500 practice-area URLs, auditing a law firm's rankings across markets, or resuming a large Legal 500 crawl."
---

# Legal 500 Scraper

Run the [Legal 500 Scraper](https://apify.com/maximedupre/legal500?fpr=qn4m5w) Actor (`maximedupre~legal500`) to collect structured Legal 500 law-firm ranking records.

- **All input fields and 194 jurisdiction slugs**: [Input schema](https://apify.com/maximedupre/legal500/input-schema?fpr=qn4m5w)
- **Pay-per-event pricing**: [Pricing](https://apify.com/maximedupre/legal500/pricing?fpr=qn4m5w)
- **API endpoints and parameters**: [API reference](https://apify.com/maximedupre/legal500/api?fpr=qn4m5w)
- **Dataset fields and nested structures**: Read [references/output-fields.md](references/output-fields.md) when mapping or filtering output fields such as `rankedLawyers`, `offices`, or `editorialCommentary`.

## Run protocol

Every workflow below executes the Actor with `curl` and the `APIFY_TOKEN` environment variable.

1. Start the run with a JSON input body:

```bash
RUN_JSON=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~legal500/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '<INPUT_JSON>')

RUN_ID=$(printf '%s' "$RUN_JSON" | jq -r '.data.id')
DATASET_ID=$(printf '%s' "$RUN_JSON" | jq -r '.data.defaultDatasetId')
```

2. Poll the run until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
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
  "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use case 1: Shortlist ranked law firms by jurisdiction and practice area

Use this workflow to build a targeted shortlist of ranked firms in one or more markets.

1. Set `target` to `"jurisdictions"` and pass one or more valid market slugs in `jurisdictions` (see the [Input schema](https://apify.com/maximedupre/legal500/input-schema?fpr=qn4m5w) for all 194 slugs).
2. Add `practiceNames` and/or `practiceGroups` to narrow the crawl.
3. Set `maxItems` to cap the total saved records, or omit it (`0`) to collect all matches.
4. Run the Actor using the Run protocol above.

Example input:

```json
{
  "target": "jurisdictions",
  "jurisdictions": ["london"],
  "practiceNames": ["M&A", "Commercial litigation"],
  "maxItems": 25
}
```

## Use case 2: Extract rankings from specific practice-area URLs

Use this workflow when you already have exact Legal 500 practice-area listing URLs, including markets outside the `jurisdictions` enum.

1. Set `target` to `"practiceAreaPages"`.
2. Pass each URL as an object `{"url": "..."}` in `practiceAreaPages`.
3. Optionally add `firmName`, `practiceNames`, `practiceGroups`, or `maxItems`.
4. Run the Actor using the Run protocol above.

Example input:

```json
{
  "target": "practiceAreaPages",
  "practiceAreaPages": [
    {
      "url": "https://www.legal500.com/c/london/corporate-and-commercial/commercial-contracts"
    }
  ],
  "maxItems": 20
}
```

## Use case 3: Audit a law firm's rankings across jurisdictions

Use this workflow for competitive intelligence, panel reviews, or benchmarking one firm across multiple countries.

1. Set `target` to `"jurisdictions"` and list the target market slugs in `jurisdictions`.
2. Set `firmName` to all or part of the firm's name (case-insensitive substring match).
3. Omit `maxItems` (or set it to `0`) to collect every matching ranking for that firm.
4. Run the Actor using the Run protocol above, then read [references/output-fields.md](references/output-fields.md) if you need to aggregate by `rankingTier`, `practiceArea`, or `rankedLawyers`.

Example input:

```json
{
  "target": "jurisdictions",
  "jurisdictions": ["london", "france", "germany"],
  "firmName": "Addleshaw Goddard"
}
```

## Use case 4: Resume a large jurisdiction crawl in batches

Use this workflow when crawling a broad market (such as `united-kingdom` or `united-states`) in bounded batches to control cost or continue after a stop.

1. Start the first batch with `maxItems` set to your batch size and `resume` set to `false`.
2. For each subsequent batch, keep the exact same target and filters, set `resume` to `true`, and run the Actor again to skip rankings already delivered.
3. Repeat until a run returns fewer items than `maxItems` (or `0` items).

Example input for a resumed batch:

```json
{
  "target": "jurisdictions",
  "jurisdictions": ["united-kingdom"],
  "practiceGroups": ["Corporate and commercial"],
  "resume": true,
  "maxItems": 100
}
```

## Gotchas

- **Mode isolation**: `target` is required (`"jurisdictions"` or `"practiceAreaPages"`). The Actor ignores the unselected mode's list, so sending `practiceAreaPages` while `target` is `"jurisdictions"` will not scrape those URLs.
- **URL shape for `practiceAreaPages`**: Each entry must be an object `{"url": "..."}` pointing to a `legal500.com/c/<jurisdiction>/<practice-or-group>/...` page. Trailing `/lawyers`, `/juniors`, `/silks`, or `/firms` segments on deeper paths are stripped automatically.
- **Filter combination**: `practiceNames`, `practiceGroups`, and `firmName` are case-insensitive substring matches. Filters are ANDed across fields and ORed within each array, so filling multiple filter fields narrows results to rows matching all of them.
- **Built-in practice aliases**: In `practiceNames`, `"M&A"` also matches `"Private equity buyouts"`, and `"Commercial litigation"` also matches `"General commercial disputes"`.
- **Empty markets and `united-kingdom`**: Some slugs in the `jurisdictions` list have no firm rankings published yet and return `0` items. `united-kingdom` covers all UK regional markets plus UK disputes services practices.
- **Table `position` vs. filtered results**: `position` is the 1-based rank in the full practice table before filters are applied, and multiple firms can share the same `rankingTier`.
