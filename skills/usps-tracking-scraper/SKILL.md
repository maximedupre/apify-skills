---
name: usps-tracking-scraper
description: "Tracks USPS packages in bulk with the USPS Package Tracking Scraper Apify Actor and returns each package's current status, status category, delivery date, destination, and full scan history. Use when the user has one or many USPS tracking numbers (Priority Mail, Ground Advantage, First-Class, Certified Mail) and wants delivery status, proof of delivery, stuck or alert packages, or tracking data read from saved USPS tracking pages."
---

# USPS Package Tracking Scraper

Runs the Apify Actor `maximedupre~usps-tracking-scraper` with curl. One dataset row is one USPS package. It tracks USPS only; it cannot track UPS or FedEx.

- Store page: https://apify.com/maximedupre/usps-tracking-scraper?fpr=qn4m5w
- Every input field: https://apify.com/maximedupre/usps-tracking-scraper/input-schema?fpr=qn4m5w
- Cost questions: https://apify.com/maximedupre/usps-tracking-scraper/pricing?fpr=qn4m5w
- API details: https://apify.com/maximedupre/usps-tracking-scraper/api?fpr=qn4m5w

## Run protocol

All use cases use these three steps. The `APIFY_TOKEN` environment variable must hold an Apify API token. If it is empty, ask the user to create one in [Apify Console integrations](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Start the run with the use case's input saved as `input.json`:

   ```bash
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~usps-tracking-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run id) and `data.defaultDatasetId` from the response.

2. Poll the run every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   Large lists take longer; keep polling, there is no time limit. If the status is not `SUCCEEDED`, report the status and `data.statusMessage` to the user.

3. Fetch the packages:

   ```bash
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

## Output row

Fields with no value are left out of the row.

| Field | Meaning |
| --- | --- |
| `trackingNumber` | The USPS tracking number. |
| `status` | Current status in USPS words, such as `Delivered, In/At Mailbox`. |
| `statusCategory` | `delivered`, `in_transit`, `out_for_delivery`, `pre_shipment`, or `alert`. |
| `statusSummary` | The USPS summary sentence. Only when asked for, or when a saved page shows it. |
| `deliveredAt` | Delivery date and time. Only for delivered packages. |
| `destination` | City, state, and ZIP Code, when USPS shows it. |
| `events[]` | Scan history, newest first: `position`, `status`, `dateTime`, `location`. |

## Use case 1: Check the status of many packages

For "where are my packages", order status reports, or a daily shipment check.

1. Collect the tracking numbers. Duplicates and empty lines are safe; the Actor looks up each number once.
2. Run with this input. Set `maxItems` to `0` so that no package is cut off:

   ```json
   {
     "findBy": "trackingNumbers",
     "trackingNumbers": ["9589071052704657566534", "9589071052701883778175"],
     "maxItems": 0
   }
   ```

3. Group the rows by `statusCategory` and report the counts, then list each package with `status` and the newest event (`events[0]`).
4. Compare the input numbers with the returned `trackingNumber` values. Report every missing number as "no USPS data" (see Gotchas).

## Use case 2: Find packages that need action

For support teams that want to contact buyers before they complain.

1. Run as in use case 1.
2. Keep rows where `statusCategory` is `alert`, plus rows where `statusCategory` is `pre_shipment` or `in_transit` and the `dateTime` of `events[0]` is several days old. Ask the user for their threshold if they gave none; 5 days is a reasonable default for domestic mail.
3. For each kept row, report `trackingNumber`, `status`, `destination`, and the newest event's `dateTime` and `location`.
4. Also list tracking numbers with no row: they may be wrong numbers or labels that were never scanned.

## Use case 3: Proof of delivery for a dispute or claim

For "the buyer says the package never came", chargebacks, and claims.

1. Run with the status summary on, because the USPS summary sentence states where and how the package was left:

   ```json
   {
     "findBy": "trackingNumbers",
     "trackingNumbers": ["9589071052704657566534"],
     "includeStatusSummary": true,
     "maxItems": 0
   }
   ```

2. If `statusCategory` is `delivered`, report `deliveredAt`, `status` (for example `Delivered, Left with Individual`), `destination`, and `statusSummary`.
3. Give the full `events` list as the scan record to attach to the claim.
4. If the package is not delivered, say so and report the newest event instead.

## Use case 4: Read saved USPS tracking pages

For when the user already has the HTML of USPS tracking pages and wants structured data without a live lookup.

1. Put the full page source of each saved page into one `savedPages` item. Read the file and pass its text as a JSON string; `jq` escapes it correctly:

   ```bash
   jq -n --rawfile p page1.html '{findBy: "savedPages", savedPages: [{pageContent: $p}], maxItems: 0}' > input.json
   ```

   The resulting input looks like this:

   ```json
   {
     "findBy": "savedPages",
     "savedPages": [{ "pageContent": "<!DOCTYPE html><html>...full saved USPS tracking page...</html>" }],
     "maxItems": 0
   }
   ```

2. Run it. One page can give more than one row when it shows several packages.
3. Report the rows as in use case 1. Dates are kept as the page shows them (see Gotchas).

## Gotchas

- `maxItems` limits the number of packages returned. `0` or no value means all. The Store form prefills `10`, so copied inputs may cut results at 10.
- A tracking number with no USPS data gives no row and costs no package charge. USPS keeps history for a limited time, so old numbers often have no data. Always compare inputs with outputs.
- `includeStatusSummary` adds an extra charge per package and uses more memory. Turn it on only when the user needs the summary sentence.
- Dates differ by method: tracking numbers give ISO dates with a time zone, such as `2026-10-26T13:39:00-04:00`; saved pages keep the page text, such as `November 3, 2025, 1:05 pm`. Parse both if you sort by date.
- The Actor uses only the fields for the chosen `findBy` method and ignores the others. `findBy` defaults to `trackingNumbers`.
- A spending limit on the run stops saving packages when it is reached, so a run can succeed with fewer rows than inputs.
