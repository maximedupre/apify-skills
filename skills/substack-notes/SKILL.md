---
name: substack-notes
description: "Searches and collects public Substack Notes with the Apify Actor maximedupre/substack-notes: text, links, authors, publications, likes, restacks and replies. Use when asked to search Substack Notes by topic or keyword, find popular Notes for content research, follow what Substack writers post or restack, monitor brand or term mentions in Notes, or read the replies under a Substack Note. Not for full article text or subscriber-only content."
---

# Substack Notes

Run the [Substack Notes Actor](https://apify.com/maximedupre/substack-notes?fpr=qn4m5w) to get public Substack Notes as JSON. It needs `curl`, `jq`, and an Apify token in `APIFY_TOKEN`; no Substack account.

Pick the use case, write its input to `input.json`, then [run the Actor](#run-the-actor).

- [Research a topic](#research-a-topic)
- [Follow authors](#follow-authors)
- [Monitor mentions](#monitor-mentions)
- [Read the replies under a Note](#read-the-replies-under-a-note)

Every run is paid: one start charge, plus a charge per saved Note, restacked post, and reply (a reply costs more than a Note). So put all phrases or links of one job into one run, and always set `maxItems`: when it is omitted or `0`, the run collects everything available. Current prices are on the [pricing tab](https://apify.com/maximedupre/substack-notes/pricing?fpr=qn4m5w). Every input field is on the [input schema tab](https://apify.com/maximedupre/substack-notes/input-schema?fpr=qn4m5w).

## Run the Actor

Run this in the folder that holds `input.json`. Set `MAX_CHARGE_USD` to cap the cost of the run, or leave it unset.

```bash
set -euo pipefail
API=https://api.apify.com/v2
AUTH="Authorization: Bearer $APIFY_TOKEN"

curl -sS --fail-with-body -X POST \
  "$API/acts/maximedupre~substack-notes/runs${MAX_CHARGE_USD:+?maxTotalChargeUsd=$MAX_CHARGE_USD}" \
  -H "$AUTH" -H "Content-Type: application/json" --data-binary @input.json > run.json || { cat run.json >&2; exit 1; }
RUN_ID=$(jq -r .data.id run.json)
echo "runId: $RUN_ID"

while true; do
  curl -sS --fail-with-body --retry 5 "$API/actor-runs/$RUN_ID?waitForFinish=60" -H "$AUTH" > run.json
  STATUS=$(jq -r .data.status run.json)
  case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
  sleep 5
done
jq -r '.data | "status: \(.status)\nmessage: \(.statusMessage // "")"' run.json

DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
curl -sS --fail-with-body --retry 5 "$API/datasets/$DATASET_ID/items?format=json" -H "$AUTH" > items.json
echo "results: $(jq length items.json)"
curl -sS --fail-with-body --retry 5 "$API/logs/$RUN_ID" -H "$AUTH" > run.log
grep -E "Moving on|No results matched|may be missing" run.log || true
```

The run is done when the status is `SUCCEEDED` and you have read the message and the printed warnings:

- A rejected input (for example a bad date) still ends `SUCCEEDED` with 0 results; the message says what to fix.
- A skipped link, a phrase with no match, or missing results appear only in the log lines. Report them with your answer.
- With another status, `items.json` can hold partial results. Read `run.log` before you start another paid run.

If your shell stops while the run is still going, poll the printed `runId` again instead of starting a new run.

For other ways to call the Actor, see the [API tab](https://apify.com/maximedupre/substack-notes/api?fpr=qn4m5w).

## Results

`items.json` is an array with two row types. Branch on `rowType`:

- `note`: `noteId`, `noteUrl`, `text`, `publishedAt`, `author` (`name`, `handle`, `bio`), `publication` (`name`, `url`), `engagement` (`likes`, `restacks`, `replies`), `discoveredFrom` (the phrase or link you entered), `rank`, `outboundLinks`, `sharedPosts`.
- `restackedPost` (author profile links only): `title`, `postUrl`, `publishedAt`, `restackedAt`, `restackedBy`, `discoveredFrom`.

Most missing values are left out, so default them in code, for example `.engagement.likes // 0`. The [Actor page](https://apify.com/maximedupre/substack-notes?fpr=qn4m5w) lists every output field.

## Research a topic

Find what writers say about a subject and which Notes get a response.

1. Write the input. Use `"searchOrder": "relevance"` for the best matches or `"recent"` for the newest.

   ```json
   {
     "target": "topicSearch",
     "topicPhrases": ["creator economy", "paid newsletters"],
     "searchOrder": "relevance",
     "maxItems": 100
   }
   ```

2. Add only the filters the request needs: `minLikes`, `minReplies`, `minRestacks`, `startDate` and `endDate` (`YYYY-MM-DD`, UTC, both days included), `searchLanguage` (such as `en`), `onlyMatchingNotes`.
3. [Run the Actor](#run-the-actor).
4. Rank the Notes and answer with each Note's `noteUrl`:

   ```bash
   jq -r 'sort_by(-(.engagement.likes // 0)) | .[:20][] | [.engagement.likes // 0, .author.name // "", .noteUrl, (.text | gsub("\\s+"; " ") | .[:200])] | @tsv' items.json
   ```

The results are a sample of what Substack search shows, so describe findings as "among the collected Notes".

## Follow authors

Collect the Notes of chosen authors and the posts they restack, once or repeatedly.

1. Write the input with one profile link per author, in the form `https://substack.com/@handle`.

   ```json
   {
     "target": "sourceUrls",
     "sourceUrls": [{"url": "https://substack.com/@ruben"}, {"url": "https://substack.com/@rasbt"}],
     "maxItems": 100
   }
   ```

2. Optionally add `startDate`, `authorKeywords` (keeps Notes that contain one of these words or phrases), or engagement minimums. These filter Notes only: restacked posts always come back and count toward `maxItems`.
3. For a repeated check ("what is new since last time"), read [repeat runs](references/repeat-runs.md) before running.
4. [Run the Actor](#run-the-actor). If `results` equals `maxItems`, the limit may have cut off Notes, so raise it when you need complete coverage.
5. Report Notes and restacked posts separately, each with its link.

## Monitor mentions

Find Notes that name a brand, product, or person.

1. Write the input. Put every name in both `topicPhrases` (what to search) and `trackedTerms` (what to label).

   ```json
   {
     "target": "topicSearch",
     "topicPhrases": ["Notion", "Obsidian"],
     "trackedTerms": ["Notion", "Obsidian"],
     "searchOrder": "recent",
     "maxItems": 100
   }
   ```

2. For a repeated check, read [repeat runs](references/repeat-runs.md) before running.
3. [Run the Actor](#run-the-actor).
4. Keep the rows that really mention a name. Search also returns loosely related Notes, and only `mentionedTerms` shows a whole-term, case-insensitive match:

   ```bash
   jq '[.[] | select(.mentionedTerms)]' items.json > mentions.json
   ```

5. Report each mention with `mentionedTerms`, `author.name`, `noteUrl`, and what it says.

`onlyMatchingNotes` is no substitute for step 4: it keeps a Note that contains any single word of a phrase, so `"Acme Labs"` would keep every Note that says "labs".

## Read the replies under a Note

Learn how people react to specific Notes.

1. Write the input with the Note links. To choose Notes first, run [Research a topic](#research-a-topic) with `minReplies` and take their `noteUrl` values.

   ```json
   {
     "target": "sourceUrls",
     "sourceUrls": [{"url": "https://substack.com/@rasbt/note/c-427172613"}],
     "includeReplies": true,
     "maxRepliesPerNote": 50,
     "maxItems": 10
   }
   ```

   `maxRepliesPerNote` is 10 when omitted, and `0` means all replies. Each reply is charged, so match it to the need. Keep `maxItems` at least the number of links.

2. [Run the Actor](#run-the-actor).
3. Read the replies, nested in each Note. `parentNoteId` shows what each reply answers:

   ```bash
   jq '.[] | {noteUrl, text, replyCount: (.engagement.replies // 0), replies: [.replies[]? | {noteId, parentNoteId, author: .author.name, text, likes: (.engagement.likes // 0)}]}' items.json
   ```

## Gotchas

- Links must be on `https://substack.com`: an author profile, a Note, the Notes feed (`/notes`), or a Notes search (`/search/your%20phrase`). For a `name.substack.com` or custom domain address, find the author's `https://substack.com/@handle` first.
- `target` decides which fields apply. `topicPhrases`, `searchOrder`, `searchLanguage`, and `onlyMatchingNotes` work only with `topicSearch`; `sourceUrls` and `authorKeywords` only with `sourceUrls`.
- Omit an optional list instead of sending `[]`: the API rejects an empty `excludeNoteIds`.
- A Note is saved once per run, so `discoveredFrom` names only the first phrase or link that found it.
