---
name: biolink
description: "Collects public bio-link profiles, outbound links, TikTok creator profiles, and available contact details. Use when an agent needs structured rows from supplied Linktree, Beacons, Komi, link.me, Pillar, bio.link, or Stan Store profiles, needs to compare TikTok creators, or needs published contact details with source pages."
---

# Bio-Link Scraper

Use supplied profile URLs or usernames. This Actor does not discover creators by keyword. See the [Store page](https://apify.com/maximedupre/biolink?fpr=qn4m5w), [input schema](https://apify.com/maximedupre/biolink/input-schema?fpr=qn4m5w) for all fields, [pricing](https://apify.com/maximedupre/biolink/pricing?fpr=qn4m5w) for cost questions, and [API tab](https://apify.com/maximedupre/biolink/api?fpr=qn4m5w) for API details.

## Run and read results

Save the selected workflow's example as `input.json` and replace its targets with the requested profiles. Use curl and jq. Set `APIFY_TOKEN` in the environment; keep it out of saved files and logs. Runs have a start charge plus saved profile and optional contact charges.

1. Start the run. Keep its ID so a lost connection does not cause a second paid run.

```bash
curl --fail-with-body --silent --show-error \
  -X POST 'https://api.apify.com/v2/acts/maximedupre~biolink/runs' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data-binary @input.json > run.json
run_id=$(jq -er '.data.id' run.json)
```

2. Poll that run until terminal. On an HTTP or JSON error, recover polling of the same run before continuing; do not repeat the POST.

```bash
while true; do
  curl --fail-with-body --silent --show-error \
    "https://api.apify.com/v2/actor-runs/$run_id" \
    -H "Authorization: Bearer $APIFY_TOKEN" > status.json || break
  status=$(jq -er '.data.status' status.json) || break
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 5 ;;
  esac
done
```

3. Confirm `status.json` has a terminal `data.status`. For `FAILED`, `ABORTED`, or `TIMED-OUT`, report the status and `data.statusMessage`; saved rows are partial. Fetch the dataset, including after a terminal failure when partial rows are useful.

```bash
dataset_id=$(jq -er '.data.defaultDatasetId' status.json)
curl --fail-with-body --silent --show-error \
  "https://api.apify.com/v2/datasets/$dataset_id/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN" > profiles.json
```

4. Compare the returned array with the requested targets. A successful run can have missing profiles or optional details; consult its log for gaps. For large datasets, fetch pages with `&offset=0&limit=1000`, advance the offset by the page length, and stop at an empty page.

## Collect a bio-link inventory

1. Use URL input for known profiles across platforms, including Stan Store. Example:

```json
{
  "resultType": "bioLinkProfiles",
  "findBy": "urls",
  "profileUrls": [{"url": "https://linktr.ee/shopify"}],
  "maxItems": 1
}
```

2. For usernames on one platform, use this alternative example. `bioLinkPlatform` accepts `linktree`, `beacons`, `komi`, `link.me`, `pillar`, or `bio.link`. Split usernames across runs when they belong to different platforms.

```json
{
  "resultType": "bioLinkProfiles",
  "findBy": "usernames",
  "bioLinkPlatform": "linktree",
  "usernames": ["shopify"],
  "maxItems": 1
}
```

3. Follow Run and read results. Build the inventory from `url`, `platform`, `displayName`, `bio`, `links`, and `socialAccounts`. Preserve link titles, positions, and featured flags when present.
4. Deliver one entry per saved profile with its source URL and destinations. Identify requested profiles without a saved row.

## Collect published contact details

1. Read [contact search details](references/contact-search.md) when emails, phone numbers, or locations are needed. It gives the working input and limits for each contact source.
2. Select the needed contact options, then follow Run and read results with that input.
3. Deliver `emails`, `phones`, and `location` with the profile `url`. Preserve each email's `sourceUrl` when present. State which requested details are absent, and check the source page before attributing an email to a creator.

## Compare supplied TikTok creators

1. Supply creator usernames or handles with the separate TikTok result type. Example:

```json
{
  "resultType": "tiktokCreators",
  "findBy": "usernames",
  "usernames": ["@thatlittlepuff"],
  "maxItems": 1
}
```

2. Follow Run and read results. For URL input instead, set `findBy` to `urls`, replace `usernames` with `profileUrls`, and use full profile URLs such as `https://www.tiktok.com/@thatlittlepuff`.
3. Compare `displayName`, `bio`, `followerCount`, `bioLinkUrl`, and available `emails`. Return each profile's `url` alongside the comparison. These are profile details, not video or engagement statistics.
4. Treat `avatarUrl` as a source-hosted image URL. Preserve `avatarUrlExpiresAt` when present, and refresh the profile when a current avatar link is needed.

## Gotchas

- Always send `resultType` and `findBy`. Form prefills are not API defaults. Only the list selected by `findBy` is read; that list must have at least one entry.
- `maxItems` caps saved profiles. Omit it or use zero to process all supplied profiles that can be read; it does not discover more profiles.
- Usernames accept letters, digits, dots, hyphens, and underscores. TikTok accepts a leading `@`. URL input needs full HTTP or HTTPS URLs without login details.
- Repeated input URLs and duplicate returned profile URLs are skipped. Data from duplicate matches is not combined.
- Only `type` and `url` are guaranteed in a saved row. Optional fields can be absent, and arrays can be empty; retain that distinction instead of inventing values.
