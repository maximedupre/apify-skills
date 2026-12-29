---
name: snapchat-followers-scraper
description: "Collects public Snapchat subscriber counts and profile details from usernames or profile URLs. Use when an agent needs to compare Snapchat audience counts or build a public-profile catalog with bios, public contact links, images, and Snapcodes."
---

# Snapchat Followers Scraper

Run [Snapchat Followers Scraper](https://apify.com/maximedupre/snapchat-followers-scraper?fpr=qn4m5w) to collect one dataset row per successfully read public profile. It returns profile-level subscriber counts when exposed; follower and following lists are outside its output.

## Run and retrieve results

Use this protocol for either workflow below. It requires `curl`, `jq`, and an `APIFY_TOKEN` environment variable. Keep the token out of saved files and logs; run with shell tracing disabled. Execute each numbered step only after the preceding step succeeds.

1. Write the workflow's JSON example to `input.json`, replacing the identifiers with the requested public usernames or profile URLs. The only required input is `profileIdentifiers`, a non-empty array of strings; consult the [input schema](https://apify.com/maximedupre/snapchat-followers-scraper/input-schema?fpr=qn4m5w) for its contract.
2. Check the [pricing tab](https://apify.com/maximedupre/snapchat-followers-scraper/pricing?fpr=qn4m5w) for cost questions before starting. Pricing includes a run start event and a profile event for each saved row, so an empty result need not mean zero cost.
3. Start an asynchronous run. A separate polling loop avoids a synchronous request deadline and waits as long as the run needs. Refer to the [API tab](https://apify.com/maximedupre/snapchat-followers-scraper/api?fpr=qn4m5w) for run settings.

```bash
set +x
: "${APIFY_TOKEN:?Set APIFY_TOKEN in the environment}"
curl --fail-with-body --silent --show-error \
  --request POST \
  --header "Authorization: Bearer $APIFY_TOKEN" \
  --header 'Content-Type: application/json' \
  --data-binary @input.json \
  'https://api.apify.com/v2/acts/maximedupre~snapchat-followers-scraper/runs' \
  > run.json
run_id=$(jq -er '.data.id' run.json)
```

4. Poll until the run reaches a terminal status. If a request fails, retain the run ID and resume polling that run; a new POST would start another billable run.

```bash
while :; do
  curl --fail-with-body --silent --show-error \
    --header "Authorization: Bearer $APIFY_TOKEN" \
    "https://api.apify.com/v2/actor-runs/$run_id" > status.json || break
  status=$(jq -er '.data.status' status.json) || break
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 5 ;;
  esac
done
jq '{runId: .data.id, status: .data.status, statusMessage: .data.statusMessage}' status.json
```

5. Confirm `status.json` contains a terminal status before fetching. On a polling error, resume step 4. Fetch the dataset even for an unsuccessful run to preserve any saved rows, and report its status alongside the data.

```bash
dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
curl --fail-with-body --silent --show-error \
  --header "Authorization: Bearer $APIFY_TOKEN" \
  "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
  > results.json
jq 'length' results.json
```

For datasets larger than a single API response, retrieve further pages using `offset` and `limit` on the same dataset endpoint until all rows have been collected.

## Compare public audience counts

1. Prepare the public profiles to compare. Example `input.json`:

   ```json
   {"profileIdentifiers":["nba","@hannahwarling"]}
   ```

2. Follow **Run and retrieve results**, then match saved rows to the requested profiles by `username`. Record which requested profiles have no saved row, because run success alone does not prove complete coverage.
3. Compare `subscriberCount` only for rows where it is present. Preserve an exposed `0`; label an absent count as unavailable rather than replacing it with zero.
4. Return the usernames and available counts with the run ID, terminal status, and your observation time. For a later comparison, run the Actor again and retain both observations; `profileUpdatedAt` is a Snapchat profile timestamp, not a count observation timestamp.

## Build a public-profile catalog

1. Prepare known profile identifiers. This Actor looks up supplied profiles rather than discovering accounts by keyword. Example `input.json`:

   ```json
   {"profileIdentifiers":["https://www.snapchat.com/add/hannahwarling","https://www.snapchat.com/@nba"]}
   ```

2. Follow **Run and retrieve results**, retaining `username` and `snapcodeUrl` for each saved row.
3. When selecting catalog columns, read [Catalog fields](references/catalog-fields.md) and include the available fields relevant to the request.
4. Report missing requested profiles separately so the catalog's coverage is explicit.

## Gotchas

- Supported profile URL hosts are `snapchat.com` and `www.snapchat.com`, with HTTP or HTTPS and `/add/username`, `/@username`, or `/username` paths. Extra path segments are unsupported. Outer spaces are trimmed; embedded whitespace is invalid.
- Equivalent usernames, @usernames, and URLs are deduplicated case-insensitively within one run. A display name is not a substitute for the username: submitting `Nazuna` asks for that username.
- Missing profiles and invalid identifiers are skipped. A read error logs that processing continues with the remaining profiles; if no rows were saved and a read error occurred, the run fails. Empty successful results can mean missing profiles or invalid inputs. An empty dataset does not establish a zero subscriber count or prove that a profile does not exist.
- A successful run can still omit unreadable profiles. Inspect coverage and logs before describing the result as complete. For a failed run, retain the run ID and error context, and report collection failure instead of repeatedly starting paid runs.
- Each saved row requires a usable Snapcode URL as well as a username. Reading a profile page alone does not guarantee a saved row if Snapcode retrieval fails.
