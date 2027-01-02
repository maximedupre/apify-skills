# Repeat runs

Return only what is new since the last check. Keep one folder per monitoring job, because it holds the memory of that job: `base.json`, `seen.json`, `seen-posts.json`.

1. Save the use case input as `base.json`, without `startDate` and `excludeNoteIds`.
2. Build `input.json`. Set `SINCE` to the day before the last check (`YYYY-MM-DD`, UTC), or to the first day you care about. The overlap is safe because known Notes are skipped. Without a start date, the run fills `maxItems` with older Notes that you have not seen.

   ```bash
   [ -f seen.json ] || echo '[]' > seen.json
   jq --slurpfile seen seen.json --arg since "${SINCE:-}" '
     (if $since == "" then . else .startDate = $since end)
     | if ($seen[0] | length) > 0 then .excludeNoteIds = $seen[0] else . end
   ' base.json > input.json
   ```

3. Run the Actor as described in `SKILL.md`. Continue only when the status is `SUCCEEDED`.
4. Split out what is new, then remember it. `excludeNoteIds` and `startDate` do not apply to restacked posts, so this step removes the old ones:

   ```bash
   [ -f seen-posts.json ] || echo '[]' > seen-posts.json
   jq '[.[] | select(.rowType == "note")]' items.json > new-notes.json
   jq --slurpfile seen seen-posts.json --arg since "${SINCE:-}" '
     [.[] | select(.rowType == "restackedPost")
       | select(.postUrl as $url | $seen[0] | index([$url]) | not)
       | select($since == "" or .restackedAt == null or .restackedAt >= $since)]
   ' items.json > new-restacks.json
   jq --slurpfile seen seen.json '$seen[0] + [.[].noteId // empty] | unique' items.json > seen.tmp && mv seen.tmp seen.json
   jq --slurpfile seen seen-posts.json '$seen[0] + [.[].postUrl // empty] | unique' items.json > seen.tmp && mv seen.tmp seen-posts.json
   ```

5. Report from `new-notes.json` and `new-restacks.json`. For mention monitoring, filter `new-notes.json` instead of `items.json`.
