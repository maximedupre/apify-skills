---
name: website-emails-scraper
description: "Finds public contact emails on websites with the Apify Actor maximedupre~website-emails-scraper, one unique email per row with source page, phones, social links, and addresses. Use when you need contact emails from website URLs or domains, emails for companies known only by name and phone, or a lead list with checked email domains."
---

# Website Email & Contact Scraper

This skill runs the Apify Actor [Website Email & Contact Scraper](https://apify.com/maximedupre/website-emails-scraper?fpr=qn4m5w) through the Apify API with plain `curl`. The Actor reads public pages of each website, follows links inside it, and saves one row for each unique email address it finds.

## Run protocol

Every use case below uses these steps. The environment variable `APIFY_TOKEN` must hold an Apify API token. Get one in [Apify Console integrations](https://console.apify.com/settings/integrations?fpr=qn4m5w).

1. Write the input JSON from the use case to `input.json`.
2. Start the run and keep `data.id` and `data.defaultDatasetId`:

   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~website-emails-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     --data @input.json > run.json
   RUN_ID=$(jq -r '.data.id' run.json)
   DATASET_ID=$(jq -r '.data.defaultDatasetId' run.json)
   ```

3. Poll the run every 15 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```sh
   while :; do
     STATUS=$(curl -s "https://api.apify.com/v2/actor-runs/$RUN_ID" \
       -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 15
   done
   echo "$STATUS"
   ```

4. Fetch the rows. Do this also for `TIMED-OUT`, because rows saved before the timeout stay in the dataset:

   ```sh
   curl -s "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

5. When the status is `FAILED` or a website has no rows, read the run log at `https://api.apify.com/v2/actor-runs/$RUN_ID/log` (same header). The log tells an empty website from a website that could not be read.

Every input field is described on the [input schema tab](https://apify.com/maximedupre/website-emails-scraper/input-schema?fpr=qn4m5w). Other API options are on the [API tab](https://apify.com/maximedupre/website-emails-scraper/api?fpr=qn4m5w).

## Cost

Each saved unique email is one charged event, and each run has a small start charge. `checkMailServer` adds a small charge for each checked email. Current prices are on the [pricing tab](https://apify.com/maximedupre/website-emails-scraper/pricing?fpr=qn4m5w). Set `maxNbEmailsToScrape` to a positive number to cap the cost of a run; `0` or no value means no cap.

## Use case 1: Find contact emails on known websites

Use this when the user gives website URLs or domains.

1. Make each item a complete URL that starts with `http://` or `https://`. Add `https://` to a bare domain.
2. Write the input. Set `maxPagesPerWebsite` lower for a fast check of many sites, or higher for a deep check of one site:

   ```json
   {
     "findBy": "websiteUrls",
     "urls": [
       { "url": "https://www.w3.org/contact/" },
       { "url": "https://example.com/" }
     ],
     "maxNbEmailsToScrape": 50,
     "maxPagesPerWebsite": 20
   }
   ```

3. Run the [run protocol](#run-protocol).
4. Group the rows by `seedUrl` to give the emails of each website. `url` is the page where the email was found, and `contactContext` holds text near the email, such as a department name. Use it to pick the right contact, for example sales or support.

To focus on contact pages, add `"includePaths": ["/contact"]`. To skip noise, add `"excludePaths": ["/blog"]`. Submitted URLs are always checked, even when a filter does not match them. For a website that opens only from one country, add `"accessCountry"` with a two-letter code to that `urls` item.

## Use case 2: Find emails for companies known by name and phone

Use this when the user has a company list without websites, for example from a directory or a CRM export.

1. For each company, collect `name` and `phone`. Add `city` or `address`, because they help find the right website. Add `country` (two-letter code) when the phone has no `+` country code.
2. Write the input:

   ```json
   {
     "findBy": "companies",
     "companies": [
       {
         "name": "Nova Coast Media",
         "city": "San Diego",
         "phone": "+1 818 934 1277",
         "country": "US"
       }
     ],
     "maxNbEmailsToScrape": 20
   }
   ```

3. Run the [run protocol](#run-protocol).
4. Match rows to companies by `seedUrl`, which is the website found for the company. A company with no rows had no matching website, or more than one; the run log has a warning for it. The Actor accepts a website only when it publishes the same phone number, so a wrong phone gives no rows.

## Use case 3: Build a lead list with checked email domains

Use this when the emails go into outreach, and bad addresses must be removed first.

1. Write the input from use case 1 or 2 and add `"checkMailServer": true`.
2. Run the [run protocol](#run-protocol).
3. Keep rows where `domainReachable` is `true` and `isDisposableEmail` is not `true`:

   ```sh
   jq '[.[] | select(.domainReachable == true and .isDisposableEmail != true)
        | {email, website: .seedUrl, page: .url, phoneNumbers, socialLinks, addresses}]' items.json
   ```

   `domainReachable` is missing when the check gave no result. Treat a missing value as unknown, not as bad.

## Output fields

One row is one unique email. `email`, `url`, and `seedUrl` are always present. These fields appear only when the page publishes the data: `pageTitle`, `phoneNumbers` and `phoneValidation` (E.164 numbers), `socialLinks`, `addresses`, `faxNumbers`, `companies` (name, legal name, VAT numbers, addresses from structured data), and `contactContext`.

## Gotchas

- `phoneNumbers` holds every number-like text found on the page, not only numbers marked as phones. A run of numbers, such as the day buttons of a calendar (`6 7 8 9 10 11 12`), can become a false number such as `+16789101112`. `phoneValidation[].isValid: true` only means the format is valid. Before you use a phone, prefer one that also appears in `contactContext` or the page text near a phone label.
- Local phone numbers without `+` are read as US numbers unless `phoneCountryCode` is set. For websites outside the US, set `phoneCountryCode` (for example `"FR"`), or local numbers get a wrong country code.
- All rows from the same page share the same phone list, so one phone can appear on many rows. Deduplicate before you count.
- Each email appears once per run. When two websites publish the same email, only the first website gets the row.
- A missing row does not prove that a website has no email: pages blocked by `robots.txt` or that do not load are skipped. Check the run log.
- A run that reaches its timeout ends as `TIMED-OUT` with the rows already saved. For many websites, start the run with a longer timeout, for example `?timeout=3600` on the start URL.
