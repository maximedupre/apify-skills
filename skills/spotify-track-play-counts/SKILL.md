---
name: spotify-track-play-counts
description: "Gets exact Spotify track play counts and changes since the last saved check. Use when an agent needs to monitor songs by Spotify ID or link, compare album play totals by name, or check weekly Top Songs Global rank changes."
---

# Spotify Track Play Count Scraper

Choose a workflow and save its adapted JSON as `input.json`. Check the [Actor Store page](https://apify.com/maximedupre/spotify-track-play-counts?fpr=qn4m5w) for coverage, the [input schema](https://apify.com/maximedupre/spotify-track-play-counts/input-schema?fpr=qn4m5w) for all fields and [pricing](https://apify.com/maximedupre/spotify-track-play-counts/pricing?fpr=qn4m5w) for run start and saved row charges.

## Check track plays over time

1. Put the requested track links, URIs or bare track IDs in `spotifyItems`.

   ```json
   {"resultType":"tracks","findTracksBy":"lookup","spotifyItems":["spotify:track:5673WA8EEUSPx1ir26lhGW"]}
   ```

2. Run the Actor below. Match each requested ID to `trackId` and report `trackTitle`, `playCount` and `observedAt`.
3. When reporting a change, follow [Track history](references/track-history.md) to select the starting observation and calculate the difference.

## Compare album totals by name

1. Enter one search phrase per release.

   ```json
   {"resultType":"albums","keywords":["Daft Punk Discovery","Daft Punk Random Access Memories"],"maxMatchesPerTerm":5}
   ```

2. Run the Actor below. Before comparing releases, follow [Album editions](references/album-editions.md) to match the results to the requested albums.
3. Rank the matched releases by `albumPlayCount`.

## Check weekly chart changes

1. Set the number of current Top Songs Global entries to review.

   ```json
   {"resultType":"tracks","findTracksBy":"charts","charts":["Top Songs Global"],"maxItems":10}
   ```

2. Run the Actor below. Order rows by ascending `position` and show `chartDate`, `trackTitle` and `playCount`.
3. When reporting plays and rank changes, follow [Weekly chart](references/weekly-chart.md) to label the totals and calculate movement for each track.

## Run the Actor

Use Bash with curl, jq and an exported `APIFY_TOKEN`. Run in a fresh directory. Keep the run ID for [API](https://apify.com/maximedupre/spotify-track-play-counts/api?fpr=qn4m5w) recovery if a GET fails.

```bash
(
  set -euo pipefail
  api=https://api.apify.com/v2
  auth="Authorization: Bearer ${APIFY_TOKEN:?Missing APIFY_TOKEN}"
  runId=$(curl -fsS -X POST -H "$auth" -H 'Content-Type: application/json' \
    --data-binary @input.json "$api/acts/maximedupre~spotify-track-play-counts/runs" |
    jq -er '.data.id')
  echo "Run $runId" >&2
  while true; do
    run=$(curl -fsS -H "$auth" "$api/actor-runs/$runId")
    status=$(jq -er '.data.status' <<<"$run")
    case "$status" in
      SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
      *) sleep 5 ;;
    esac
  done
  defaultDatasetId=$(jq -er '.data.defaultDatasetId' <<<"$run")
  curl -fsS -H "$auth" \
    "$api/datasets/$defaultDatasetId/items?format=json" -o items.json
  echo "$status" >&2
  test "$status" = SUCCEEDED
)
```

## Gotchas

- Use `items.json` for the workflow only after success. On failure report the run ID and status and label any saved rows as partial.
- Omitted limits and zero mean unlimited for that field. A positive `maxItems` caps the whole run and can exclude later searches.
- Duplicate matches and unavailable counts can leave gaps. List unmatched requests separately because a missing row gives no evidence of zero plays.
