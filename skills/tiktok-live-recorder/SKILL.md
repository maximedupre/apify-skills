---
name: tiktok-live-recorder
description: "Records one active public TikTok LIVE broadcast as downloadable MP4 segments with room, creator, audience, stream, and optional chat, gift, and like interaction data, through the Apify API with curl. Use when an agent must record or download a TikTok LIVE stream by username, profile or live URL, share link, or live-room ID, wait for a creator to go live, or capture LIVE chat and gifts."
---

# TikTok Live Recorder

Runs the Apify Actor `maximedupre~tiktok-live-recorder` with plain curl. One run records one active public TikTok LIVE broadcast. Each completed MP4 part becomes one dataset row with a `segment.file.downloadUrl` plus room, creator, audience, stream, and optional interaction data.

Store page: [TikTok Live Recorder & Downloader](https://apify.com/maximedupre/tiktok-live-recorder?fpr=qn4m5w). Every input field: [input schema](https://apify.com/maximedupre/tiktok-live-recorder/input-schema?fpr=qn4m5w). Costs: [pricing](https://apify.com/maximedupre/tiktok-live-recorder/pricing?fpr=qn4m5w). API details: [API tab](https://apify.com/maximedupre/tiktok-live-recorder/api?fpr=qn4m5w).

The run needs the `APIFY_TOKEN` environment variable. Get a token from [Apify Console](https://console.apify.com/settings/integrations?fpr=qn4m5w).

## Run protocol

Every use case below uses these three steps. Only the input body changes.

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

   A recording can take as long as the broadcast, so do not stop polling early.

3. Fetch the rows, also after `FAILED`, because parts saved before a failure stay in the dataset:

   ```sh
   curl -s "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   Each row's `segment.file.downloadUrl` is the MP4 for that part, in `segment.number` order. Download each one with curl to get the video.

The input field `discoveryMethod` is required and selects which target field the Actor reads: `username`, `profileOrLiveUrl`, or `liveRoomId`. The Actor ignores the other target fields.

## 1. Record a short clip of a creator who is live now

Use this to save a fixed length of a LIVE that is running now.

1. Set `discoveryMethod` to `username` and `username` to the handle without `@`.
2. Set `maxDurationSeconds` to the length you need and `partDurationSeconds` to the part length.
3. Follow the run protocol. Zero rows with `SUCCEEDED` means the creator was not live or the LIVE is not public.

```json
{"discoveryMethod":"username","username":"jimmieislive","maxDurationSeconds":120,"partDurationSeconds":30,"recordingQuality":"auto"}
```

## 2. Record a full broadcast from a URL or share link

Use this when the user gives a link and wants the whole LIVE.

1. Set `discoveryMethod` to `profileOrLiveUrl` and paste the link into `profileOrLiveUrl` (profile URL, `/@name/live` URL, or `vt.tiktok.com` share link).
2. Leave out `maxDurationSeconds` so the run records until the LIVE ends.
3. Follow the run protocol, then join the MP4 parts in `segment.number` order if the user wants one file.

```json
{"discoveryMethod":"profileOrLiveUrl","profileOrLiveUrl":"https://www.tiktok.com/@jimmieislive/live","recordingQuality":"auto"}
```

## 3. Wait for a creator to go live, then record

Use this to catch a LIVE that has not started yet.

1. Use any target method and set `waitForLive` to `true`.
2. Set `maxDurationSeconds` if the user wants a limit; without it the run records until the LIVE ends.
3. Follow the run protocol. Set `maxTotalChargeUsd` as a query parameter on the start call if the user has a cost limit.

```json
{"discoveryMethod":"username","username":"jimmieislive","waitForLive":true,"maxDurationSeconds":1800}
```

## 4. Capture LIVE chat, gifts, and audience activity

Use this when the user wants the interactions, with the video as context.

1. Set `includeInteractions` to `true`. Set `maxInteractionsPerPart` to `0` to keep all interactions, or to a cap to limit cost (each saved interaction is a charged event).
2. Follow the run protocol.
3. Read `interactions[]` of each row: `eventType`, `occurredAt`, `participant`, `message`, and `gift`. Audience counts are in `audience`.

```json
{"discoveryMethod":"liveRoomId","liveRoomId":"7716917014355020564","maxDurationSeconds":300,"includeInteractions":true,"maxInteractionsPerPart":0}
```

## Choose a quality

`recordingQuality` takes `auto` (best available), `1080p`, `720p60`, `720p`, `540p`, or `360p`. Use `auto` unless the user asks for a quality: a quality that the stream does not offer stops the run with no recording. `stream.variants` in a row shows the offered qualities.

## Gotchas

- A `SUCCEEDED` run with 0 rows means no public LIVE was found. The log then says the LIVE "is not publicly reachable". A share link can lead to a LIVE page with no active room; retry with `discoveryMethod` `username` to confirm.
- A `FAILED` run whose last log line says the source "was temporarily unavailable" stopped early. Fetch its saved parts as in run protocol step 3, then start a new run if the LIVE is still on.
- A run can move to a new host during a long recording. The Actor then starts again, so `segment.number` can restart at 1 inside one dataset. Sort by `segment.startedAt` to keep the true order.
- Ended LIVEs and replays cannot be recorded: the target must be live during the run.
- To read the run log, use `GET https://api.apify.com/v2/actor-runs/<runId>/log` with the same header.
