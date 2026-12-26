---
name: linkedin-events
description: "Finds public LinkedIn events by keyword or URL and collects event details, organizers, speakers, and optional attendees. Use when an agent needs event research, enrichment of known LinkedIn event links, or results from saved LinkedIn event searches."
---

# LinkedIn Events Scraper

Use the [Actor Store page](https://apify.com/maximedupre/linkedin-events?fpr=qn4m5w) for public event data. Each dataset row represents one event. Private events are skipped; optional fields depend on published data.

## Run and retrieve results

For every workflow below, save its example JSON as `input.json`, adjusting it to the task. Use `APIFY_TOKEN` from the environment. Keep the token out of files and logs, and disable shell tracing before running commands.

Start one run with plain curl (the commands also use `jq`):

```bash
curl --fail-with-body --silent --show-error \
  -X POST 'https://api.apify.com/v2/acts/maximedupre~linkedin-events/runs' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data-binary @input.json > run.json
run_id=$(jq -er '.data.id' run.json)
```

Poll the same run until a terminal status; this loop imposes no agent-side run deadline:

```bash
while true; do
  curl --fail-with-body --silent --show-error \
    "https://api.apify.com/v2/actor-runs/$run_id" \
    -H "Authorization: Bearer $APIFY_TOKEN" > status.json || break
  status=$(jq -er '.data.status' status.json) || break
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 10
done
```

Continue only after a successful HTTP response with a terminal `data.status`. If polling fails, resume GET requests for the existing run ID rather than starting another paid run. Fetch its dataset, including any partial results after a failed run:

```bash
dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
curl --fail-with-body --silent --show-error \
  "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" > results.json
```

Report the run status and returned row count together. Inspect `data.statusMessage` and run logs when the run fails or returns no rows; a successful status alone does not establish that events were found. For large datasets, retrieve successive pages with `offset` and `limit` until a page is empty. The [API tab](https://apify.com/maximedupre/linkedin-events/api?fpr=qn4m5w) provides API usage details.

## 1. Discover events for market or conference research

1. Choose search phrases and a run-wide event limit. Start broad when coverage matters; each array entry is one phrase.
2. To narrow by timing, topic, organizer, industry, place, year, or format, read [discovery filters](references/discovery-filters.md) before building the input. Check the [input schema](https://apify.com/maximedupre/linkedin-events/input-schema?fpr=qn4m5w) for field definitions.
3. Run this input through the protocol above:

   ```json
   {
     "target": "discover",
     "searchQueries": ["technology events"],
     "maxItemsPerQuery": 5,
     "maxItems": 5,
     "eventTiming": "any"
   }
   ```

4. Return event titles, `eventUrl`, available dates, and organizer details. Preserve missing dates as unknown; use `sourceInput` to identify which phrase first found each event.

## 2. Enrich known event URLs for event planning

1. Collect full public LinkedIn event URLs from the task. This example uses a known event; replace it with the requested links because individual events may disappear.
2. Set `includeExtraDetails` when registration links, categories, summary, price, or format are needed. For attendee research, also set `includeAttendees: true` and a finite `maxAttendeesPerEvent` (default 10 when enabled). Review the [pricing tab](https://apify.com/maximedupre/linkedin-events/pricing?fpr=qn4m5w): charges cover run start, saved events, extra details actually added, and each attendee added.
3. Run this input through the protocol above:

   ```json
   {
     "target": "resolve_urls",
     "eventUrls": [{"url": "https://www.linkedin.com/events/7540777836253716481/"}],
     "includeExtraDetails": true,
     "includeAttendees": true,
     "maxAttendeesPerEvent": 5,
     "maxItems": 1
   }
   ```

4. Match returned events to the submitted URLs and report missing events. Attendees are nested in `attendees`, not separate dataset rows; their `headline` holds the job title when available. Use `registrationUrls` and `externalEventUrl` for registration research without assuming every event provides them.

## 3. Rerun a saved LinkedIn event search

1. Take a LinkedIn URL whose path begins `/search/results/events` and has a nonempty `keywords` query parameter. Encode spaces and other query characters as URL data.
2. Set `target` to `search_urls`. The Actor uses only the URL's search words and page number; other URL parameters and discovery filters do not narrow this workflow.
3. Run this input through the protocol above:

   ```json
   {
     "target": "search_urls",
     "searchUrls": [{"url": "https://www.linkedin.com/search/results/events/?keywords=technology%20events&page=1"}],
     "maxItems": 5
   }
   ```

4. Return the event list with `sourceInput` for attribution. Repeated runs give fresh observations; compare saved datasets by `eventId` or `eventUrl` if the task needs changes over time.

## Gotchas

- Supply the chosen method's phrases or URLs explicitly. Form prefills are not a substitute for an API input body. A run uses exactly one `target`; run discovery and URL resolution separately when both are needed.
- `maxItems` caps saved events across the run. Omission or `0` means all available events, which may increase cost. `maxAttendeesPerEvent: 0` likewise requests all available attendees.
- Events are deduplicated across inputs within a run. `sourceInput` records the first input that found each event, so per-input totals may overlap.
- Missing enrichment stays absent or null. `attendanceCount` is the event's stated count, not the number of attendee profiles retrieved. Image links may expire; preserve their corresponding `imageUrlExpiresAt` or `coverImageUrlExpiresAt` values.
- Output dates use UTC ISO timestamps and `timezone` uses IANA names when available. Output format uses `inPerson`, while the discovery input uses `in_person`.
