---
name: spotify-playlist
description: "Exports public Spotify playlists and ordered track metadata through Apify. Use when an agent needs playlist tracks from links or IDs, playlist research by keyword or artist, or changes between complete playlist reads."
---

# Spotify playlist data

Run [Spotify Playlist Scraper - Tracks](https://apify.com/maximedupre/spotify-playlist?fpr=qn4m5w) to collect public playlist metadata. Each dataset row represents one playlist; `tracks` contains its collected track and podcast episode occurrences in playlist order.

Use the [input schema](https://apify.com/maximedupre/spotify-playlist/input-schema?fpr=qn4m5w) for all input fields and supported values. Set `includeTracks: true` when entries are needed; it defaults to false. With tracks enabled, `maxTracks` defaults to 10 per playlist; 0 requests all available entries. `maxPlaylists` caps rows across all inputs; omitted or 0 means all available playlists. Start with finite limits unless the task needs complete lists.

Track entries incur a separate charge from playlist rows, and starting a run also incurs a charge. Consult [pricing](https://apify.com/maximedupre/spotify-playlist/pricing?fpr=qn4m5w) before estimating cost or requesting large collections. Buyer-supplied Spotify credentials are unnecessary; the API requires `APIFY_TOKEN` from the environment. Keep the token out of saved inputs and reported results.

## Shared run protocol

For each workflow below, save its example JSON as `input.json`, replacing targets and limits as needed. Run these commands in a shell with curl and jq. Use the asynchronous API so the caller can wait for any run duration. See the [API tab](https://apify.com/maximedupre/spotify-playlist/api?fpr=qn4m5w) for endpoint details.

1. Start one run and retain its ID. If the POST response is lost, check for the created run before retrying, because another POST starts another billable run.

   ```sh
   : "${APIFY_TOKEN:?APIFY_TOKEN must be set}"
   curl --fail-with-body --silent --show-error \
     -X POST 'https://api.apify.com/v2/acts/maximedupre~spotify-playlist/runs' \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H 'Content-Type: application/json' \
     --data-binary @input.json > run.json
   run_id=$(jq -er '.data.id' run.json)
   ```

2. Poll until the run reaches a terminal status. On a transient GET failure, retain the run ID and resume polling it rather than starting a replacement run.

   ```sh
   while :; do
     curl --fail-with-body --silent --show-error \
       "https://api.apify.com/v2/actor-runs/$run_id" \
       -H "Authorization: Bearer $APIFY_TOKEN" > status.json || break
     status=$(jq -er '.data.status' status.json) || break
     case "$status" in
       SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
     esac
     sleep 5
   done
   ```

3. Check that `status.json` holds a terminal status. Resume step 2 if it does not. Fetch the dataset for any terminal run; rows from a failed, aborted, or timed-out run are partial results and must be reported with that status.

   ```sh
   dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
   curl --fail-with-body --silent --show-error \
     "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > results.json
   ```

4. Inspect the returned rows before analysis. For a dataset larger than one API response, request pages with `&limit=1000&offset=0`, increasing the offset by the page length until a page contains fewer than 1000 rows. Retain the run ID, terminal status, dataset ID, and collection input with the analysis so limits remain visible.

## Export tracks from known playlists

1. Put public playlist URLs, IDs, or Spotify playlist URIs in `playlists` with `discoveryMethod: "playlists"`. For example:

   ```json
   {
     "discoveryMethod": "playlists",
     "playlists": ["https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M"],
     "includeTracks": true,
     "maxTracks": 20,
     "maxPlaylists": 1
   }
   ```

2. Execute the shared run protocol. Set `market`, such as `US` or `GB`, and `language`, such as `en`, only when the task needs a particular track market or text language.
3. Export playlist `id` and `name` with each nested entry's `id`, `position`, and available artist, album, duration, and recording metadata. Keep repeated occurrences: the same track can appear more than once. Compare `trackCount` with the collected list length to show whether the export is limited.

## Research playlists by keyword

1. Choose focused search terms and a total row limit. Metadata alone is useful for researching playlist owners, names, descriptions, and available follower counts:

   ```json
   {
     "discoveryMethod": "keywords",
     "keywords": ["jazz", "late night jazz"],
     "includeTracks": false,
     "maxPlaylists": 10
   }
   ```

2. Execute the shared run protocol. Enable tracks only if the research needs entry-level evidence.
3. Organize rows by playlist ID and available owner details. Preserve `keyword` and `rank` as the first saved discovery context. Describe the result as Spotify's returned matches within the run's limits; it is not an exhaustive catalog or a count of all matches for every term.

## Find playlists associated with an artist

1. Choose `artistDiscovery` for playlists where listeners discover an artist, or `artistFeatured` for playlists featuring an artist. Both accept Spotify artist URLs, IDs, or URIs in `artists`:

   ```json
   {
     "discoveryMethod": "artistDiscovery",
     "artists": ["spotify:artist:06HL4z0CvFAxyc27GXpf02"],
     "includeTracks": false,
     "maxPlaylists": 5
   }
   ```

2. Execute the shared run protocol. To investigate the other relationship, run separately with `discoveryMethod: "artistFeatured"` and the same artist target.
3. Report the returned playlist rows and which discovery method produced them. For per-artist attribution, use separate runs per artist because the playlist row does not carry an artist-input attribution field.

## Monitor playlist entry changes

1. When comparing playlist membership or order across reads, read [comparison behavior](references/comparisons.md) before running; complete entry lists and a prior saved observation are required.
2. Request a complete read of the target playlist:

   ```json
   {
     "discoveryMethod": "playlists",
     "playlists": ["https://open.spotify.com/playlist/51LYFl36bgMvKNUvLT79oZ"],
     "includeTracks": true,
     "maxTracks": 0,
     "maxPlaylists": 1
   }
   ```

3. Execute the shared run protocol for the baseline, retain the dataset, and execute it again at the task's next observation time. Ensure the collection budget can cover all entries.
4. Inspect `comparison` when present and report its added, removed, moved, and unchanged occurrences. Report an absent comparison as unavailable, rather than as evidence of no change.

## Gotchas

- `addedAt` is optional. Unknown dates, including Spotify's Unix epoch placeholder, are omitted. Preserve that uncertainty in exports and date filters; missing dates cannot establish when an entry was added. This matters for auto-generated radio playlists that may lack real add dates.
- Only the selected discovery method's inputs are used. Use separate runs to combine keyword research with known playlist reads.
- Each playlist is saved once per run. Later matches through other inputs do not enrich or replace the first row.
- `tracks: []` with `includeTracks: false` means tracks were not requested. Limits, unavailable entries, or charge limits can also reduce results; `trackCount` is Spotify's reported total, not the number successfully collected.
- Optional metadata depends on source availability. Retain absent fields instead of inventing dates, counts, credits, or other values.
- The Actor returns metadata and available preview URLs as data. It does not retrieve audio, play songs, or edit playlists.
