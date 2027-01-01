---
name: facebook-people-search
description: "Searches public Facebook profiles by name, username, phrase, location, or interest, with no Facebook login, by running an Apify Actor with curl. Returns profile links, profile IDs, and public location, bio, followers, websites, and image when shown. Use when the user wants to find a person on Facebook, search Facebook people by name and city, look up a list of names, or build a list of profiles that match a job, interest, or keyword."
---

# Facebook People Search

Run the [Facebook People Search Scraper](https://apify.com/maximedupre/facebook-people-search?fpr=qn4m5w) Actor to turn search terms into rows of public Facebook profiles. The run needs `APIFY_TOKEN` in the environment, plus `curl` and `jq`. It needs no Facebook account or cookies.

A row is a **match** for a search term, not proof of identity: many people share a name. Present matches as candidates and say which fields support each one.

## Run the Actor

Every use case runs this way; only the input changes.

1. Write the input to `input.json`.
2. Start the run. Set `maxTotalChargeUsd` to the most the user accepts to pay (see [Cost and API](#cost-and-api)):

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~facebook-people-search/runs?maxTotalChargeUsd=1" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     --data @input.json | tee run.json | jq '.data // . | {id, status, defaultDatasetId, error}'
   ```

   Done when you have `data.id` and `data.defaultDatasetId`. An `error` object means no run started: fix what it names.

3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   RUN_ID=$(jq -r .data.id run.json)
   errors=0
   while [ "$errors" -lt 10 ]; do
     status=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" \
       -H "Authorization: Bearer $APIFY_TOKEN" | tee status.json | jq -r '.data.status // empty')
     echo "${status:-unreadable}"
     case $status in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
       "") errors=$((errors + 1)) ;;
       *) errors=0 ;;
     esac
     sleep 5
   done
   ```

   Done when the status is terminal; only then go on to step 4 or start another run. If the loop gives up on an unreadable status, the run may still be going: read the error in `status.json`, fix what it names, and run this step again for the same run.

4. Fetch the rows, whatever the terminal status, because rows saved before a run stops stay in the dataset:

   ```bash
   DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```

5. Read the run's status message and log before you report. They tell an empty result apart from a failed search; `FAILED` means the search could not finish, not that nobody matches:

   ```bash
   RUN_ID=$(jq -r .data.id run.json)
   jq -r .data.statusMessage status.json
   curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   A run that reaches `maxItems` or `maxTotalChargeUsd`, or stops early, can skip or cut short a term without logging it. So a term with no row was searched without a result only when the log has one of these lines for it:

   - `Facebook search has no public people match for "<term>".`
   - `Your search options left out every match for "<term>".`
   - `Every match for "<term>" was already saved.` (its profiles are in rows of other terms)

   Any other term with no row is **unresolved**, as is a term the log names after `Could not finish searching for`, even if it has rows.

   Then apply the rerun rule:

   - If the status message names an input or city problem, correct the input before you run again, because the same input fails the same way.
   - Otherwise, rerun the unresolved terms once. If `maxItems` or `maxTotalChargeUsd` ended the run, raise that limit within what the user accepts to pay.
   - Report the terms that are still unresolved.

## Input

| Field | Type | Use |
| --- | --- | --- |
| `searchQuery` | array of strings, required | One name, username, phrase, location, or interest per entry. Commas stay inside the entry. |
| `city` | string | City name, Facebook place ID, or place link. Keeps only profiles whose current city matches, for all entries. A profile that hides its current city is dropped. |
| `includeKeywords` | array of strings | Keeps profiles whose name or bio contains at least one keyword. |
| `excludeKeywords` | array of strings | Drops profiles whose name or bio contains any keyword. |
| `maxItems` | integer | Most profiles saved across all entries. `0` or omitted collects every available match, so set it. |

Full definitions: [input schema](https://apify.com/maximedupre/facebook-people-search/input-schema?fpr=qn4m5w).

## Output

Each row has `displayName` and `profileUrl`. These fields appear only when available: `profileId`, `searchQuery`, `rank` (position in Facebook's results, from 1), `location`, `biography`, `followerCount` (text such as `5.1K followers`), `websites`, `isVerified`, and `profileImage` (`url`, `urlExpiresAt`, `width`, `height`, `scale`). Report a missing field as unknown. Download `profileImage.url` soon if the user needs the picture, because the link expires.

## Find one person

For "find this person on Facebook", with any clue about where they live or what they do.

1. Put the full name or username in `searchQuery`. Add `city` if the user knows the current city.

   ```json
   { "searchQuery": ["Jane Doe"], "city": "Toronto", "maxItems": 25 }
   ```

2. [Run the Actor](#run-the-actor).
3. Rank the rows against the user's clues using `displayName`, `location`, `biography`, and `websites`.
4. If the right person is absent, run once more with fewer limits: drop `city`, or use another spelling.
5. Report the likely candidates with their `profileUrl` and the clue that supports each. Say when nothing separates them.

## Look up a list of names

For a contact list, attendee list, or customer list that needs candidate profile links.

1. Put each name in its own `searchQuery` entry.

   ```json
   { "searchQuery": ["Jane Doe", "John Smith"], "maxItems": 40 }
   ```

2. Decide how to limit results. One common name can use most of `maxItems`. When each name needs its own quota, start one run per name.
3. [Run the Actor](#run-the-actor).
4. Group the rows by name:

   ```bash
   jq 'group_by(.searchQuery) | map({name: .[0].searchQuery, candidates: map({displayName, profileUrl, location, biography})})' items.json
   ```

5. Report every input name. For a name with no row, use the log lines in step 5 of [Run the Actor](#run-the-actor) to say whether it is unmatched, filtered out, saved under another name, or unresolved.

## Build a list by role, interest, or phrase

For prospect, recruiting, or community research: people whose public profile matches a topic.

1. Write a few specific search terms. Add `includeKeywords` to require a topic word, and `excludeKeywords` to remove noise.

   ```json
   {
     "searchQuery": ["wedding photographer", "wedding videographer"],
     "city": "Austin",
     "excludeKeywords": ["student"],
     "maxItems": 100
   }
   ```

2. [Run the Actor](#run-the-actor). For a new topic, start with a small `maxItems`, check that the rows fit, then widen.
3. Keep the rows that fit the goal. To list the public websites:

   ```bash
   jq -r '.[] | select(.websites) | [.displayName, .profileUrl, (.websites | join(" "))] | @tsv' items.json
   ```

4. Report the list with the terms and filters used, and name the unresolved terms. If a limit or early stop ended the run, say that terms with rows may be only partly searched. The list is a sample of public matches, not every matching person.

## Gotchas

- Search with names and words. The Actor is a search, not a lookup of a profile link or email address the user already has.
- Keywords ignore case and match inside words: `art` also matches `Martha`. They do not check `location`; use `city` for place.
- A city name with no exact match resolves to the first city Facebook suggests, and the log names it. Check that it is the intended city. With no match at all, the run still ends `SUCCEEDED`, with no rows.
- Private and login-only profiles are outside the results.

## Cost and API

Each saved profile is charged, and each run has a start charge counted per GB of run memory (4 GB by default), even with no rows. Filtered-out profiles are not charged. So one run with several terms costs fewer start charges than one run per term. For current rates read the [pricing tab](https://apify.com/maximedupre/facebook-people-search/pricing?fpr=qn4m5w). For other API clients and endpoints read the [API tab](https://apify.com/maximedupre/facebook-people-search/api?fpr=qn4m5w).
