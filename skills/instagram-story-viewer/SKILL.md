---
name: instagram-story-viewer
description: "Collect active Instagram Stories and Highlight Stories from public accounts, profile or share URLs, or Highlight IDs without an Instagram login using the Apify Instagram Story Scraper Actor. Use when fetching current Instagram Stories, archiving Highlight Stories, extracting Story media URLs, links, mentions, hashtags, music, or paid partnership sponsor tags, or monitoring public creator and brand Stories."
---

# Instagram Story Scraper

Run the [Instagram Story Scraper](https://apify.com/maximedupre/instagram-story-viewer?fpr=qn4m5w) Apify Actor (`maximedupre~instagram-story-viewer`) to collect public active Stories and Highlight Stories as structured JSON rows. No Instagram login is required.

For full input field details, see the [input schema](https://apify.com/maximedupre/instagram-story-viewer/input-schema?fpr=qn4m5w). For current per-Story and run-start rates, see [pricing](https://apify.com/maximedupre/instagram-story-viewer/pricing?fpr=qn4m5w). For additional API options, see the [API reference](https://apify.com/maximedupre/instagram-story-viewer/api?fpr=qn4m5w).

## Run protocol

Every workflow uses `curl` and the `APIFY_TOKEN` environment variable.

1. Start the run with a JSON input body:

```bash
RUN_RESPONSE=$(curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~instagram-story-viewer/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d "$INPUT_JSON")

RUN_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.id')
DATASET_ID=$(echo "$RUN_RESPONSE" | jq -r '.data.defaultDatasetId')
```

2. Poll the run until `data.status` is terminal (`SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`):

```bash
while true; do
  STATUS=$(curl -sS \
    "https://api.apify.com/v2/actor-runs/${RUN_ID}" \
    -H "Authorization: Bearer $APIFY_TOKEN" | jq -r '.data.status')
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
  esac
  sleep 5
done
```

3. When `STATUS` is `SUCCEEDED`, fetch the dataset items:

```bash
curl -sS \
  "https://api.apify.com/v2/datasets/${DATASET_ID}/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use cases

### 1. Collect active Stories from public accounts

Use when checking current 24-hour Stories from one or more public accounts.

1. Build `INPUT_JSON` with `resultType` set to `"activeStories"` and `instagramAccounts` containing bare usernames, `@handles`, profile URLs, or Instagram share URLs:

```json
{
  "resultType": "activeStories",
  "instagramAccounts": [
    "nasa",
    "@leomessi",
    "https://www.instagram.com/instagram/"
  ]
}
```

2. Execute the Run protocol above.
3. Read `storyId`, `owner.username`, `media.type`, `media.url`, `postedAt`, and `expiresAt` from each returned row.

### 2. Archive all Highlight Stories for public accounts

Use when collecting every Story saved in Highlights on one or more public profiles.

1. Build `INPUT_JSON` with `resultType` set to `"highlightStories"` and `highlightSource` set to `"accounts"`:

```json
{
  "resultType": "highlightStories",
  "highlightSource": "accounts",
  "instagramAccounts": [
    "nasa"
  ]
}
```

2. Execute the Run protocol above.
3. Group rows by `highlight.id` and `highlight.title` to reconstruct each Highlight reel.

### 3. Fetch Stories from specific Highlight IDs

Use when you already have numeric Highlight IDs or Highlight URLs and want only those Highlights.

1. Build `INPUT_JSON` with `resultType` set to `"highlightStories"`, `highlightSource` set to `"highlightIds"`, and `highlightIds` populated with numeric IDs or Highlight URLs:

```json
{
  "resultType": "highlightStories",
  "highlightSource": "highlightIds",
  "highlightIds": [
    "18418674406093901"
  ]
}
```

2. Execute the Run protocol above.
3. Read each Story row and its `highlight` object (`highlight.id`, `highlight.title`).

### 4. Audit Story links, mentions, hashtags, music, and paid partnerships

Use when analyzing creator campaigns, brand mentions, audio usage, or sponsored disclosures across active or Highlight Stories.

1. Choose the input shape from Use case 1, 2, or 3 for your target accounts or Highlights.
2. Execute the Run protocol above.
3. Read the optional metadata fields on each row (`links`, `mentions`, `hashtags`, `music`, `isPaidPartnership`, `sponsorTags`, `stickers`, `sharedMedia`). Read [references/output-fields.md](references/output-fields.md) when you need the exact field names and nested types for these fields.

## Gotchas

- **Always set `resultType` explicitly**: The API schema defaults `resultType` to `"activeStories"`, whereas the Apify Console UI prefills `"highlightStories"`. Setting it explicitly prevents collecting the wrong Story type.
- **`highlightIds` requires two flags**: The Actor ignores `highlightIds` unless `resultType` is `"highlightStories"` and `highlightSource` is `"highlightIds"`.
- **Media URLs expire**: `media.url` and `media.variants[].url` are source-hosted Instagram CDN links that expire (check `media.urlExpiresAt`). Download or archive media soon after the run finishes.
- **Public accounts only**: Private accounts and login-only Stories are not supported. If one account has no Stories or cannot be read, the Actor skips it without charging a Story event and continues with the remaining inputs.
- **Automatic deduplication**: Duplicate input targets and duplicate Stories across targets are deduplicated, keeping the first saved match.
- **Pay-per-event billing**: Runs incur a one-time start charge plus a per-Story charge for each saved row. Check [pricing](https://apify.com/maximedupre/instagram-story-viewer/pricing?fpr=qn4m5w) before large batch runs.
