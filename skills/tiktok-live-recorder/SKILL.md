---
name: tiktok-live-recorder
description: "Records active public TikTok LIVE broadcasts as downloadable MP4 parts with room, creator, audience, stream, and live interaction data, or discovers active LIVE broadcasts without recording, through the Apify API with curl. Use when an agent must record or download TikTok LIVE streams by username, profile or live URL, share link, room ID, keyword, category, or trending, wait for a creator to go live, capture LIVE chat and gifts, or list active TikTok LIVE broadcasts."
---

# TikTok Live Recorder

Runs the Apify Actor `maximedupre~tiktok-live-recorder` with plain curl. One run either records active public TikTok LIVE broadcasts as MP4 parts (`resultType: "recording"`) or discovers active broadcasts without recording (`resultType: "broadcasts"`). Each completed MP4 part becomes one `recordingPart` dataset row with `file.downloadUrl`, `number`, `durationSeconds`, room, creator, audience, stream, and `interactions[]` data.

Store page: [TikTok Live Recorder](https://apify.com/maximedupre/tiktok-live-recorder?fpr=qn4m5w). Every input field: [input schema](https://apify.com/maximedupre/tiktok-live-recorder/input-schema?fpr=qn4m5w). Costs: [pricing](https://apify.com/maximedupre/tiktok-live-recorder/pricing?fpr=qn4m5w). API details: [API tab](https://apify.com/maximedupre/tiktok-live-recorder/api?fpr=qn4m5w).

The run needs the `APIFY_TOKEN` environment variable. Get a token from [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

## Run protocol

Every use case below uses these three steps. Only the input JSON changes.

1. Start the run. Pass `memory=256` (the Actor's maximum) because 128 MB can be too small for long recordings and the run is then killed (exit code 137):

   ```sh
   curl -s -X POST "https://api.apify.com/v2/acts/maximedupre~tiktok-live-recorder/runs?memory=256" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d '<input JSON>'
   ```

   Save `data.id` (the run id) and `data.defaultDatasetId`.

2. Poll the run every 15 to 30 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```sh
   curl -s "https://api.apify.com/v2/actor-runs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   A recording can take as long as `maxDurationSeconds` (plus waiting time), so keep polling until a terminal status.

3. Fetch the rows, also after `FAILED`, because parts saved before a failure stay in the dataset:

   ```sh
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   For `recordingPart` rows, `file.downloadUrl` is the MP4 for that part in `number` order. Download each one with curl to get the video.

Both `resultType` (`"recording"` or `"broadcasts"`) and `discoveryMethod` (`"username"`, `"profileOrLiveUrl"`, `"liveRoomId"`, `"keyword"`, `"category"`, or `"trending"`) are required. Fill only the list field that matches `discoveryMethod`; the Actor ignores other target lists.

## 1. Record a clip of one or more live creators

Use this to save a fixed length of one or more LIVEs running now.

1. Set `resultType` to `"recording"`, `discoveryMethod` to `"username"`, and `username` to an array of handles (with or without `@`).
2. Set `maxDurationSeconds` to the capture length per broadcast (omitting it defaults to 15 seconds) and `partDurationSeconds` to the length of each MP4 part.
3. Follow the run protocol. Zero rows with `SUCCEEDED` means none of the creators were live or publicly reachable.

```json
{"resultType":"recording","discoveryMethod":"username","username":["jimmieislive"],"maxDurationSeconds":120,"partDurationSeconds":30,"recordingQuality":"auto"}
```

## 2. Record a broadcast from a URL or share link

Use this when the user gives a TikTok profile URL, `/@name/live` URL, or `vt.tiktok.com` share link.

1. Set `resultType` to `"recording"`, `discoveryMethod` to `"profileOrLiveUrl"`, and pass URL objects in `profileOrLiveUrl`.
2. Set `maxDurationSeconds` to the maximum capture time you want (set `partDurationSeconds` to the same value or higher to get one MP4 file per broadcast).
3. Follow the run protocol, then join the MP4 parts in `number` order if the user wants one file.

```json
{"resultType":"recording","discoveryMethod":"profileOrLiveUrl","profileOrLiveUrl":[{"url":"https://www.tiktok.com/@jimmieislive/live"}],"maxDurationSeconds":600,"partDurationSeconds":60,"recordingQuality":"auto"}
```

## 3. Wait for an offline creator to go live, then record

Use this to catch a LIVE that has not started yet.

1. Set `resultType` to `"recording"`, choose any target method, and set `waitForLive` to `true`.
2. Set `maxWaitSeconds` to how long to wait per offline target (defaults to 60 seconds) and `maxDurationSeconds` to the capture limit once live.
3. Follow the run protocol. Pass `maxTotalChargeUsd` as a query parameter on the start call if the user has a cost limit.

```json
{"resultType":"recording","discoveryMethod":"username","username":["jimmieislive"],"waitForLive":true,"maxWaitSeconds":600,"maxDurationSeconds":1800}
```

## 4. Discover active LIVE broadcasts without recording

Use this to find live rooms by keyword, category, or trending without downloading video.

1. Set `resultType` to `"broadcasts"` and `discoveryMethod` to `"keyword"`, `"category"`, or `"trending"`.
2. For `"keyword"`, set `keywords`; for `"category"`, set `categories`; `"trending"` needs no list. Optionally filter with `minimumViewers` and cap rows with `maxItems`.
3. Follow the run protocol. Each `broadcast` row contains `id`, `title`, `url`, `category`, `creator`, `audience`, and `stream`.

```json
{"resultType":"broadcasts","discoveryMethod":"keyword","keywords":["music"],"minimumViewers":100,"maxItems":10}
```

## 5. Capture LIVE chat, gifts, and audience interactions

Use this when the user wants live chat comments, gifts, likes, joins, or viewer counts alongside the video.

1. Set `resultType` to `"recording"` with any `discoveryMethod` (for example `"liveRoomId"` with digit-only room IDs in `liveRoomId`). Recording parts automatically save all available live interactions sent during each part.
2. Follow the run protocol.
3. Read `interactions[]` on each `recordingPart` row (`eventType`, `occurredAt`, `participant`, `message`, `gift`, `likeCount`, `totalViewerCount`) and `audience` for room totals.

```json
{"resultType":"recording","discoveryMethod":"liveRoomId","liveRoomId":["7716917014355020564"],"maxDurationSeconds":300,"partDurationSeconds":60}
```

## Choose a quality

`recordingQuality` takes `auto` (best available), `1080p`, `720p60`, `720p`, `540p`, or `360p`. Use `auto` unless the user asks for a specific quality: a quality that the stream does not offer stops the run with no recording. `stream.variants` in a row shows the offered qualities.

## Gotchas

- Omitting `maxDurationSeconds` defaults to 15 seconds per broadcast. Set it explicitly when recording longer clips.
- A `SUCCEEDED` run with 0 rows means no matching active public LIVE was found. For direct targets, the log says the LIVE "is not publicly reachable". A share link can lead to a LIVE page with no active room; retry with `discoveryMethod` `"username"` to confirm.
- A `FAILED` run whose last log line says the source "was temporarily unavailable" stopped early. Fetch its saved parts as in run protocol step 3, then start a new run if the LIVE is still on.
- Ended LIVEs and replays cannot be recorded: the target must be live during the run.
- To read the run log, use `GET https://api.apify.com/v2/actor-runs/<runId>/log` with the same header.
