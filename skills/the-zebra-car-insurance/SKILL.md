---
name: the-zebra-car-insurance
description: "Gets published car, home, and renters insurance rates, company comparison tables, statistics, and page content from The Zebra (thezebra.com) by running an Apify Actor. Use when the user wants to compare insurance companies' average premiums, research insurance costs by US state, build an insurance market dataset, or extract the text, headings, and links of The Zebra insurance guides and reviews. It reads published pages and gives no personal quotes."
---

# The Zebra insurance data

Run the Apify Actor [`maximedupre/the-zebra-car-insurance`](https://apify.com/maximedupre/the-zebra-car-insurance?fpr=qn4m5w) to read public pages on thezebra.com.

Pick the use case, build its input, then follow [Run the Actor](#run-the-actor):

- [Compare car insurance companies](#compare-car-insurance-companies)
- [Research insurance costs in a US state](#research-insurance-costs-in-a-us-state)
- [Extract insurance guide and review content](#extract-insurance-guide-and-review-content)

## Input

| Field | Meaning |
| --- | --- |
| `resultType` | Required. `"rates"`: one result per table row, chart entry, quote card, company comparison cost, or sentence with a dollar or percent figure. `"pages"`: one result per page with its content. |
| `startUrls` | Required. Array of `{"url": "..."}` thezebra.com pages, read first. Other hosts are skipped with a warning. |
| `maxItems` | Most results in the run. Omitted or `0` means no limit, so always set it. |
| `maxRowsPerPage` | `rates` only. Most rows kept from each page. Omitted or `0` keeps all. |

Every field is described on the [input schema tab](https://apify.com/maximedupre/the-zebra-car-insurance/input-schema?fpr=qn4m5w).

## Run the Actor

Needs `APIFY_TOKEN` in the environment, plus `curl` and `jq`. Each run costs money: a start charge plus a charge per saved result (see the [pricing tab](https://apify.com/maximedupre/the-zebra-car-insurance/pricing?fpr=qn4m5w)). `maxTotalChargeUsd` caps the spend, and a run that reaches it stops with fewer results. The `1` in step 2 fits the example inputs: before raising `maxItems` above theirs, check on the pricing tab that the cap covers it, within the user's budget.

1. Write the use case input to `input.json`.
2. Start the run. It saves both ids to `run.env`, which steps 3 and 4 load, so they also work in a fresh shell. If it prints `Start failed`, stop and report the error body (for example a bad token or not enough credit), because no run exists to poll.

   ```bash
   rm -f run.env
   if RUN=$(curl -sS --fail-with-body -X POST \
     "https://api.apify.com/v2/acts/maximedupre~the-zebra-car-insurance/runs?maxTotalChargeUsd=1" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json); then
     jq -r '.data | "RUN_ID=\(.id)\nDATASET_ID=\(.defaultDatasetId)"' <<<"$RUN" | tee run.env
   else
     echo "Start failed: $RUN"
   fi
   ```

3. Poll until the status is terminal. If your shell limits command time or a poll fails on a network error, run this block again instead of starting a new run, which would charge twice. Report a poll error that repeats.

   ```bash
   . ./run.env && while :; do
     if ! DATA=$(curl -sS --fail-with-body "https://api.apify.com/v2/actor-runs/$RUN_ID" \
       -H "Authorization: Bearer $APIFY_TOKEN"); then
       echo "Poll failed: $DATA"; break
     fi
     STATUS=$(jq -r .data.status <<<"$DATA")
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT)
       echo "$STATUS: $(jq -r '.data.statusMessage // ""' <<<"$DATA")"; break;;
     esac
     sleep 10
   done
   ```

4. Fetch the results:

   ```bash
   . ./run.env && curl -sS --fail-with-body "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

5. Check the results before you answer. For `SUCCEEDED` with an empty `items.json`, read the status message: it says when the input needs a fix. For any other status, report the status message; `items.json` may hold partial results.

To call the Actor from code instead, see the [API tab](https://apify.com/maximedupre/the-zebra-car-insurance/api?fpr=qn4m5w).

## Rate results

Each `rates` result has `recordType: "rate"`, `pageUrl`, `pageTitle`, and `values`: an array of `{label, text, number, unit, period}`. A table row also has `tableCaption`, `tablePosition`, and `rowPosition`. A sentence has `statement`. Where the page gives them, a result also has `company`, `companyLogoUrl`, `state`, `coverageType`, `insuranceType` (`car` or `home`), and `sectionHeading`.

Only `text` is always present in a value. `unit` is `USD` or `percent`, and `period` is only `month`.

## Compare car insurance companies

1. Use this input. Add company review pages such as `https://www.thezebra.com/auto-insurance/reviews/progressive/` when the user names companies.

   ```json
   {
     "resultType": "rates",
     "startUrls": [
       { "url": "https://www.thezebra.com/auto-insurance/" },
       { "url": "https://www.thezebra.com/auto-insurance/reviews/" }
     ],
     "maxRowsPerPage": 50,
     "maxItems": 100
   }
   ```

2. [Run the Actor](#run-the-actor).
3. Keep the company rows from car pages:

   ```bash
   jq '[.[] | select(.company and (.pageUrl | test("thezebra\\.com/auto-insurance/"))) | {company, coverageType, tableCaption, sectionHeading, values, pageUrl}]' items.json
   ```

4. Group rows by `pageUrl` plus `tableCaption`; without a caption, by `pageUrl` plus `sectionHeading`; comparison cost rows have neither, so group them by `pageUrl` plus `values[].label`. Compare companies only inside one group, because groups differ in premium period, coverage, and driver profile. Read those from the value labels, caption, and heading.
5. Report each figure with its period, coverage, and `pageUrl`. If the basis is not stated, say so.

## Research insurance costs in a US state

1. Use the state's own pages, in the form `auto-insurance/<state>-car-insurance/` and `homeowners-insurance/<state>-home-insurance/`:

   ```json
   {
     "resultType": "rates",
     "startUrls": [
       { "url": "https://www.thezebra.com/auto-insurance/texas-car-insurance/" },
       { "url": "https://www.thezebra.com/homeowners-insurance/texas-home-insurance/" }
     ],
     "maxRowsPerPage": 40,
     "maxItems": 80
   }
   ```

   To compare states, list the page of every wanted state for each insurance type the user needs (car, home, or both) as start URLs, and set `maxItems` to `maxRowsPerPage` times the number of start URLs. List every home page even when the list is long, because a run may reach `maxItems` before it finds any home state page on its own.

   For a broad car-only overview, you can instead start with `https://www.thezebra.com/auto-insurance/`, omit `maxRowsPerPage`, set `maxItems` to 500 with `maxTotalChargeUsd=2` in the start request, and keep the rows that have `state`. Coverage of all states is not guaranteed, so list the states you found.

2. [Run the Actor](#run-the-actor).
3. For state pages, select by page, not by `state`: most rows on a state page have no `state`, since it is set only when a table cell, state chart, or quote card names it.

   ```bash
   jq '[.[] | select(.pageUrl | test("/(auto-insurance/texas-car|homeowners-insurance/texas-home)-insurance/$")) | {insuranceType, company, sectionHeading, tableCaption, values, statement, pageUrl}]' items.json
   ```

   For several states, list their names in the pattern, for example `(texas|new-york)-car` and `(texas|new-york)-home`, and report car and home figures separately. For the broad car-only overview, use this instead:

   ```bash
   jq '[.[] | select(.state and (.pageUrl | test("thezebra\\.com/auto-insurance/"))) | {state, company, tableCaption, sectionHeading, values, pageUrl}]' items.json
   ```

4. Answer with the figures, each with its `pageUrl` and the period and coverage that its caption, labels, or statement give.

## Extract insurance guide and review content

Use this for content research, summaries, or tracking text changes between runs.

1. Set `maxItems` to the number of start URLs, so the run stops at the pages the user asked for:

   ```json
   {
     "resultType": "pages",
     "startUrls": [
       { "url": "https://www.thezebra.com/auto-insurance/" },
       { "url": "https://www.thezebra.com/homeowners-insurance/alaska-home-insurance/" }
     ],
     "maxItems": 2
   }
   ```

2. [Run the Actor](#run-the-actor).
3. Read the fields you need. When the user asked for specific pages, keep only those `pageUrl` values. A page result has `pageUrl`, `pageTitle`, and, when the page has them, `headings` (`level`, `text`), `paragraphs` (strings), `lists` (`items`), `carriers` (`name`, `logoUrl`), `links` (`url`, `text`), and `images` (`url`, `altText`). Results are large, so select fields:

   ```bash
   jq '[.[] | {pageUrl, pageTitle, headings: [.headings[]?.text], paragraphs}]' items.json
   ```

4. Confirm that each requested page is in the results. Report any that is missing.

To gather a broad set of guides instead, give one start URL and raise `maxItems`.

## Gotchas

- **Results can come from pages you did not list.** When the start pages give fewer results than `maxItems`, or one cannot be read, the Actor moves on to other car, home, renters, and company pages on The Zebra. Filter by `pageUrl`.
- **One long page can use up `maxItems`.** Results arrive in no fixed page order. Set `maxRowsPerPage` to leave room for every start page; a low value keeps table rows ahead of sentences.
- **Missing fields are unknown, not zero.** Renters results have no `insuranceType`, and chart values have no `unit`. Use the caption, heading, and page title, and leave unclear figures unlabeled.
- **Some charts and maps are not read.** A missing figure does not show that The Zebra lacks it; give the user the page link.
