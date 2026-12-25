---
name: courtlistener
description: "Search public CourtListener court opinions, federal RECAP dockets, and oral argument recordings via Apify. Use when researching US case law, retrieving opinion full text or citations, tracking federal litigation by party, attorney, or docket number, monitoring bankruptcy filings, or finding appellate oral argument audio."
---

# CourtListener Scraper

Run the `maximedupre~courtlistener` Actor on Apify to search public CourtListener records and return structured JSON items with source links. One run searches one `target`: `opinions`, `dockets`, or `oralArguments`.

For the full list of input fields, see the [input schema](https://apify.com/maximedupre/courtlistener/input-schema?fpr=qn4m5w). For per-event pricing and tier rates, see the [pricing page](https://apify.com/maximedupre/courtlistener/pricing?fpr=qn4m5w). For API details, see the [API tab](https://apify.com/maximedupre/courtlistener/api?fpr=qn4m5w) or the [Actor Store page](https://apify.com/maximedupre/courtlistener?fpr=qn4m5w).

## Run protocol

Every workflow below uses plain `curl` with the `APIFY_TOKEN` environment variable.

1. Start the run with a JSON input body:

```bash
RUN_RESPONSE=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~courtlistener/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d @input.json)

RUN_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.defaultDatasetId')
```

2. Poll the run until `data.status` reaches a terminal state (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/$RUN_ID" \
    -H "Authorization: Bearer $APIFY_TOKEN" \
    | jq -r '.data.status')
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

## Use Case 1: Research court opinions and case law

Use this workflow to retrieve published or unpublished US court opinions with full text (`opinion.fullText`), citations, judge/author, and CourtListener links.

1. Set `"target": "opinions"` and provide at least one search phrase in `queries` (exact phrases in quotes, boolean `AND`, `OR`, `NOT`).
2. Narrow results with optional opinion filters: `courts` (court IDs like `scotus`, `ca9`, `nysd` or jurisdiction codes like `F`, `FD`, `S`, `ST`), `judge`, `citation`, `docketNumber`, `publicationStatus` (`all`, `published`, `unpublished`), `startDate`/`endDate` (filing date, `YYYY-MM-DD`), and `sortBy` (`relevance`, `dateFiled`, `dateFiledAsc`, `citationCount`).
3. Set `maxItems` to cap record count and cost.
4. Execute the run protocol and read `caseName`, `court`, `recordDate`, `sourceUrl`, and `opinion` fields (`citations`, `citationCount`, `author`, `panel`, `excerpt`, `fullText`, `documentUrl`) from each item.

Example `input.json`:

```json
{
  "target": "opinions",
  "queries": ["\"fair use\" AND \"generative AI\""],
  "courts": ["F", "FD"],
  "publicationStatus": "published",
  "startDate": "2023-01-01",
  "sortBy": "citationCount",
  "maxItems": 20
}
```

## Use Case 2: Track federal RECAP dockets by party, attorney, or case

Use this workflow to monitor federal district or appellate dockets by party, counsel, case name, docket number, nature of suit, or docket entry text.

1. Set `"target": "dockets"`.
2. Provide `queries`, docket filters (`caseName`, `partyName`, `attorneyName`, `docketNumber`, `natureOfSuit`, `entryDescription`, `documentNumber`, `freeDocumentsOnly`), or both. `queries` may be omitted when filtering dockets.
3. Optionally narrow by `courts`, `startDate`/`endDate` (filing date, `YYYY-MM-DD`), and `sortBy` (`relevance`, `dateFiled`, `dateFiledAsc`, `entryDateDesc`, `entryDateAsc`).
4. If you also need docket filings, party/attorney/law-firm names or IDs, or full case names, read [`references/docket-enrichments.md`](references/docket-enrichments.md) before enabling those flags because each returned enrichment item is billed separately.
5. Set `maxItems`, execute the run protocol, and read `caseName`, `court`, `recordDate`, `sourceUrl`, and `docket` fields (`docketNumber`, `natureOfSuit`, `cause`, `assignedJudges`, `dateLastFiling`, `dateTerminated`, `entries`).

Example `input.json`:

```json
{
  "target": "dockets",
  "partyName": "OpenAI",
  "courts": ["nysd", "cand"],
  "freeDocumentsOnly": true,
  "sortBy": "entryDateDesc",
  "maxItems": 25
}
```

## Use Case 3: Monitor federal bankruptcy filings

Use this workflow to pull bankruptcy dockets for a specific Bankruptcy Code chapter.

1. Set `"target": "dockets"` and `"bankruptcyChapter"` to one of `"7"`, `"9"`, `"11"`, `"12"`, `"13"`, or `"15"`.
2. Filter by `courts` (for example bankruptcy court IDs such as `deb` or `nysb`), `startDate`/`endDate`, and optional `partyName` or `queries`.
3. Set `sortBy` to `"dateFiled"` for newest filings or `"entryDateDesc"` for most recent docket activity, and set `maxItems`.
4. Execute the run protocol and inspect `docket.bankruptcyChapter`, `docket.trustee`, `docket.dateConverted`, `docket.dateDebtorDismissed`, and `docket.dateLastFiling`.

Example `input.json`:

```json
{
  "target": "dockets",
  "bankruptcyChapter": "11",
  "courts": ["deb", "nysb"],
  "startDate": "2025-01-01",
  "sortBy": "dateFiled",
  "maxItems": 30
}
```

## Use Case 4: Find appellate oral argument recordings

Use this workflow to locate oral argument audio and metadata for a legal topic or case.

1. Set `"target": "oralArguments"` and provide at least one search term in `queries`.
2. Optionally filter by `courts` and `startDate`/`endDate` (argument date, `YYYY-MM-DD`).
3. Set `maxItems`, execute the run protocol, and read `oralArgument.audioUrl`, `oralArgument.durationSeconds`, `oralArgument.panel`, `oralArgument.docketId`, and `oralArgument.textSnippet`.

Example `input.json`:

```json
{
  "target": "oralArguments",
  "queries": ["\"Fourth Amendment\" AND geofence"],
  "courts": ["F"],
  "startDate": "2023-01-01",
  "maxItems": 15
}
```

## Gotchas

- **`queries` requirement depends on `target`**: `opinions` and `oralArguments` fail validation if `queries` is empty. Only `dockets` can run with filters alone.
- **Unbounded runs when `maxItems` is omitted or `0`**: leaving `maxItems` blank or `0` scrapes until CourtListener is exhausted, which can incur high pay-per-event charges. Always pass an explicit `maxItems` unless the user asks for an exhaustive pull.
- **Target-specific fields are silently ignored**: passing `judge`, `citation`, or `publicationStatus` on `dockets`, or passing `docketNumber` or `sortBy` on `oralArguments`, does not error—those fields are ignored. Likewise, `sortBy: "citationCount"` falls back to `relevance` on `dockets`, and `entryDateDesc`/`entryDateAsc` fall back to `relevance` on `opinions`.
- **State trial jurisdiction code `ST`**: `ST` in `courts` returns results only for `opinions`.
- **Date range semantics**: `startDate` and `endDate` filter by filing date for `opinions` and `dockets`, and by argument date for `oralArguments`. `startDate` after `endDate` fails validation.
- **Docket enrichment billing**: enabling `includeFilings`, `includePartyNames`, `includeAttorneyNames`, `includeLawFirmNames`, `includePartyIds`, `includeAttorneyIds`, `includeLawFirmIds`, or `includeFullCaseName` adds per-item charges on top of each docket. Keep them `false` unless needed, and cap counts with the corresponding `max*PerDocket` fields.
