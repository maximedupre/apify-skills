---
name: "spotify-downloader"
description: "Resolves public Spotify tracks, playlists, albums, and artist top tracks into dataset rows with metadata, MP3 download links, and audio previews, from URLs or search terms, via the Apify Actor maximedupre/spotify-downloader. Use when asked to get MP3 links for Spotify tracks or playlists, export Spotify track metadata (artist, album, ISRC, duration), search Spotify for tracks, or save M4A or WebM audio files to Apify storage."
---

# Spotify Music MP3 Downloader

Runs the Apify Actor [maximedupre/spotify-downloader](https://apify.com/maximedupre/spotify-downloader?fpr=qn4m5w) (Actor id `maximedupre~spotify-downloader`). It handles public tracks, playlists (up to 100 tracks), albums, and artist pages (top 10 tracks): no podcasts, shows, episodes, or private content. Spotify cookies, login, and API key are not needed.

Every use case below shares one run protocol, then differs in input and in how the rows are used. Read [the input schema](https://apify.com/maximedupre/spotify-downloader/input-schema?fpr=qn4m5w) for every field, and [pricing](https://apify.com/maximedupre/spotify-downloader/pricing?fpr=qn4m5w) for cost questions.

## Run protocol

`APIFY_TOKEN` must be set in the environment. Plain curl needs no other setup and has no time limit.

1. Start the run. The response holds `data.id` (run id) and `data.defaultDatasetId`.

```bash
curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~spotify-downloader/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
  -d '{"findTracksBy":"urls","trackUrls":["https://open.spotify.com/track/1dGr1c8CrMLDpV6mPbImSI"]}'
```

2. Poll until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, `TIMED-OUT`). Wait a few seconds between polls.

```bash
curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
```

3. Fetch the rows.

```bash
curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

4. Check the outcome before reporting: compare the row count with the expected count, and when rows are missing or the dataset is empty, follow the first two Gotchas.

Row fields: `trackId`, `trackName`, `artistNames`, `artistUris`, `albumName`, `durationMs`, `explicit`, `releaseDate`, `coverImageUrl`, `isrc`, `popularity`, `spotifyUrl`, `media.downloadUrl` (always present), `media.mp3BitrateKbps`, `media.contentType`, `media.sizeBytes`, `media.audioPreviewUrl` (included when Spotify provides one), `media.m4aDownloadUrl` and `media.m4aBitrateKbps` (only with `includeM4aAudio`), `media.webmDownloadUrl` and `media.webmBitrateKbps` (only with `includeWebmAudio`), plus `sourceUrl`, `sourceType` (`playlist`, `artist`, or `album`), `trackPosition`, and `collectionTotalTracks` for expanded collection URLs. Optional fields are omitted when unavailable.

## Use case 1: MP3 links and metadata for tracks, playlists, albums, or artists

Use when the user has Spotify track, playlist, album, or artist URLs, `spotify:track:` URIs, or 22-character track IDs and needs MP3 links and metadata.

1. Set `findTracksBy` to `"urls"` (the default) and collect inputs into `trackUrls` (up to 1,000).
2. Set `maxTracks` to `0` to get every track, since a lower value stops the run early.
3. Run the protocol.
4. Report `trackName`, `artistNames`, and `media.downloadUrl` per row (and `trackPosition` / `sourceType` when expanding collections). Name each missing input with its reason.

```json
{
  "findTracksBy": "urls",
  "trackUrls": [
    "https://open.spotify.com/track/1dGr1c8CrMLDpV6mPbImSI",
    "spotify:track:7qiZfU4dY1lWllzX7mPBI3"
  ],
  "maxTracks": 0
}
```

## Use case 2: Find tracks by search and filter them

Use when the user describes songs by title, artist, album, or genre, or wants a clean/explicit or length-bounded list.

1. Set `findTracksBy` to `"search"` and put each query in `keywords` (up to 1,000). Each term returns up to `maxTracksPerSearch` tracks (1 to 100, default 5).
2. Set `maxTracks` as the overall cap across all searches (`0` means no cap). A cap protects the budget.
3. Add filters when asked: `explicitContent` (`all`, `explicit_only`, `non_explicit_only`), `minDurationSeconds`, `maxDurationSeconds`. Filtered tracks do not count toward the limits, so the run keeps looking until the limits fill.
4. Run the protocol and summarize rows using `trackName`, `artistNames`, and `media.downloadUrl`. An empty result is possible: follow the first two Gotchas.

```json
{
  "findTracksBy": "search",
  "keywords": ["lofi hip hop", "Daft Punk Discovery"],
  "maxTracksPerSearch": 10,
  "maxTracks": 20,
  "explicitContent": "non_explicit_only",
  "maxDurationSeconds": 360
}
```

## Use case 3: Save M4A or WebM audio files in Apify storage

Use when the user wants M4A or WebM audio files saved to Apify key-value storage alongside the standard MP3 download link and 30-second audio preview.

1. Set `includeM4aAudio` to `true` and/or `includeWebmAudio` to `true`. Each adds its own per-file charge, so enable only what was asked.
2. Run the protocol.
3. Read `media.m4aDownloadUrl` / `media.m4aBitrateKbps` and `media.webmDownloadUrl` / `media.webmBitrateKbps` from each row. To download a saved file locally:

```bash
curl -s -o "<trackId>.m4a" -H "Authorization: Bearer $APIFY_TOKEN" "<media.m4aDownloadUrl>"
```

```json
{
  "findTracksBy": "urls",
  "trackUrls": ["https://open.spotify.com/track/1dGr1c8CrMLDpV6mPbImSI"],
  "includeM4aAudio": true,
  "includeWebmAudio": false,
  "maxTracks": 0
}
```

## Gotchas

- Zero rows with status `SUCCEEDED` is possible, with nothing charged for rows. It happens when every input is an invalid link, a track Spotify does not have, or removed by your filters. Only failures that exhaust their retries with no row saved end the run `FAILED`. So check the row count even on `SUCCEEDED`.
- Skipped tracks are not saved as failure rows. Read the reason in the log: `GET https://api.apify.com/v2/actor-runs/<runId>/log` (with the bearer header). Each submitted URL, URI, or ID that is invalid, missing on Spotify, removed by your filters, or failed after retries should have a `Skipped ...` warning. Tracks found by search that fail get one summary warning, and duplicates or search-found tracks removed by filters are skipped silently. When a missing track has no `Skipped` line, report that the reason is unknown instead of guessing; offer a re-run with that single URL, or point the user to the [issues page](https://apify.com/maximedupre/spotify-downloader/issues/open?fpr=qn4m5w).
- `findTracksBy` defaults to `"urls"`, and inactive options are ignored. Keyword runs must set `"findTracksBy": "search"`, and mixed URL + search jobs must be split into two runs.
- Only public tracks, playlists (up to 100 tracks), albums, and artist pages (top 10 tracks) work. Podcasts, shows, episodes, and private content are not supported.
- Charges apply to saved rows, plus optional M4A and WebM audio events and a run-start event; the [pricing tab](https://apify.com/maximedupre/spotify-downloader/pricing?fpr=qn4m5w) has the amounts. To cap spend, set `maxTracks` and the `maxTotalChargeUsd` query parameter on the start-run URL.
- API details for starting runs with other options: [API tab](https://apify.com/maximedupre/spotify-downloader/api?fpr=qn4m5w).
