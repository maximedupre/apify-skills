---
name: webpage-diff-checker
description: "Monitors public webpage changes against saved baselines with Webpage Diff Checker. Use when an agent needs recurring text or HTML comparisons, watched keyword changes, or SEO metadata and link drift checks."
---

# Webpage Diff Checker

Run [Webpage Diff Checker](https://apify.com/maximedupre/webpage-diff-checker?fpr=qn4m5w) for public HTTP or HTTPS pages. Each successful check compares with the last good baseline, then updates it. The first successful check returns `new`; later checks return `changed` or `unchanged`.

Keep `monitorName`, URL, and comparison settings stable across repeat runs. Separate monitor names isolate baseline sets. Changing `comparisonType`, `contentScope`, `excludedPageParts`, or `excludedPatterns` selects a different baseline. Use sequential runs for one monitor so concurrent checks do not race to update it.

Consult the [input schema](https://apify.com/maximedupre/webpage-diff-checker/input-schema?fpr=qn4m5w) for every input field and allowed value. For cost questions, consult [pricing](https://apify.com/maximedupre/webpage-diff-checker/pricing?fpr=qn4m5w): successful checks include new and unchanged pages, even when unchanged pages are omitted from results; failed checks have no page-check charge, but a run-start charge can still apply.

## Run and collect results

Requires `curl`, `jq`, and `APIFY_TOKEN` in the environment. Save the selected workflow's JSON example as `input.json` in a working directory. Use the asynchronous [API](https://apify.com/maximedupre/webpage-diff-checker/api?fpr=qn4m5w) protocol below; it keeps polling until the run reaches a terminal status without a client-side run deadline.

```bash
set -euo pipefail
: "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
curl --fail-with-body --silent --show-error \
  -X POST 'https://api.apify.com/v2/acts/maximedupre~webpage-diff-checker/runs' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data-binary @input.json > run.json
run_id=$(jq -er '.data.id' run.json)
while :; do
  curl --fail-with-body --silent --show-error \
    -H "Authorization: Bearer $APIFY_TOKEN" \
    "https://api.apify.com/v2/actor-runs/$run_id" > run-status.json
  status=$(jq -er '.data.status' run-status.json)
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
dataset_id=$(jq -er '.data.defaultDatasetId' run-status.json)
curl --fail-with-body --silent --show-error \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" > results.json
jq '{runId: .data.id, status: .data.status, statusMessage: .data.statusMessage}' run-status.json
jq . results.json
```

Keep the run ID if a request fails; resume polling that run rather than blindly starting a duplicate paid run. Fetch available results for every terminal status, since failed or stopped runs may have partial results. For large datasets, paginate the items endpoint with `offset` and `limit` until an empty page, preserving all rows.

## Workflow 1: Monitor content and watched phrases

1. Choose public pages, a stable monitor name, and visible text or HTML comparison. Use this runnable whole-page example as `input.json`, replacing the URL and watched phrases for the task:

   ```json
   {
     "urls": [{"url": "https://example.com/"}],
     "monitorName": "content-watch",
     "comparisonType": "visibleText",
     "contentScope": "wholePage",
     "watchedKeywords": ["Example", "domain"],
     "resultMode": "all"
   }
   ```

2. For focused page sections, noise exclusion, HTML comparison, or country-specific access, read [content options](references/content-options.md) before adjusting the input.
3. Run the shared protocol once to create baselines, then repeat it later with the same setup to compare changes. Use `all` while verifying coverage; `changedOnly` returns both new and changed pages while omitting unchanged pages.
4. Report `requestedUrl`, `finalUrl`, `status`, `checkedAt`, `change.addedText`, and `change.removedText`. `change.watchedKeywords` lists case-insensitive phrase matches in added or removed content; it is not a filter on which pages are checked or returned.

## Workflow 2: Audit SEO metadata and link drift

1. Choose the pages to audit and give the audit its own monitor name. Save this example as `input.json`:

   ```json
   {
     "urls": [{"url": "https://example.com/"}],
     "monitorName": "seo-link-audit",
     "comparisonType": "visibleText",
     "contentScope": "wholePage",
     "resultMode": "all"
   }
   ```

2. Run the shared protocol to establish baselines, then repeat with the same setup after the interval or deployment being checked.
3. Read [SEO and link interpretation](references/seo-links.md) when preparing the drift report. Review `metadataChanges` and all four arrays in `linkChanges`, alongside content differences: a page can be `changed` from metadata or links alone.
4. Report each affected URL with the field or link and its before/after values. Mark `new` pages as baselines rather than regressions, and distinguish detected differences from an assessment of their SEO impact.

## Gotchas

- An empty dataset does not establish that pages were unchanged. Inspect the terminal status and run log: `changedOnly` can omit successful unchanged checks, while failed checks produce no rows. Compare submitted distinct URLs with returned `requestedUrl` values when using `all`.
- Failed checks keep the last good baseline. If all checks fail and at least one has an access or read error, the run ends `FAILED`; a partially failing run can still return successful rows. A missing page or selected section is not a detected removal. Record unresolved failures as coverage gaps; a later successful check does not prove what caused an earlier failure.
- Use dataset rows and the run log for outcomes. The current Actor does not write an `OUTPUT` run-summary record. Each row also includes `httpStatus`, `responseTimeMs`, and `contentSizeBytes` for the successful check.
- Repeated URLs are checked once per run using the first entry's country. `urls` is required; the form's example URL is a prefill, not an API default.
- The Actor checks public pages without login and compares content, metadata, and links. Screenshot diffs and archived historical versions need a different tool.
