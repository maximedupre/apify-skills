---
name: whatsapp-group-links
description: "Finds public WhatsApp group, Community, and Channel invite links and reads public invite details. Use when searching social posts for invites by topic, browsing a directory by category and country, checking existing WhatsApp invites, or extracting invite links from public web pages."
---

# WhatsApp Link Search

Choose one workflow below and save its example as `input.json`, with the user's values. Run it with curl and an `APIFY_TOKEN` environment variable. Keep the token out of logs and replies. See the [Actor Store page](https://apify.com/maximedupre/whatsapp-group-links?fpr=qn4m5w), [input schema](https://apify.com/maximedupre/whatsapp-group-links/input-schema?fpr=qn4m5w), [pricing](https://apify.com/maximedupre/whatsapp-group-links/pricing?fpr=qn4m5w), and [API tab](https://apify.com/maximedupre/whatsapp-group-links/api?fpr=qn4m5w) for field choices, charges, and API options.

## Run the Actor

1. Start the run. Save the response's `data.id` as `runId`. If the request fails before you get an ID, check whether a run was created before sending another POST, which can start a second paid run.

   ```bash
   curl -fsS -X POST 'https://api.apify.com/v2/acts/maximedupre~whatsapp-group-links/runs' \
     -H "Authorization: Bearer ${APIFY_TOKEN:?Set APIFY_TOKEN}" \
     -H 'Content-Type: application/json' --data-binary @input.json
   ```

2. Poll with the saved `runId`. Wait several seconds between polls. Continue until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. If a poll request fails temporarily, retry the GET with the same ID.

   ```bash
   curl -fsS "https://api.apify.com/v2/actor-runs/${runId}" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Copy `data.defaultDatasetId` into `defaultDatasetId` and fetch the JSON rows. Use `limit` and `offset` if you need to fetch a large dataset in pages. If the run ended without `SUCCEEDED`, report its status and label any saved rows as partial.

   ```bash
   curl -fsS "https://api.apify.com/v2/datasets/${defaultDatasetId}/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

## Find groups for a local topic

1. Enter the topic and place. Choose one `socialNetwork`. Use `linkScope` to include Channels. For dates, language, or wider searches, read [topic search options](references/topic-search.md) before submitting the input.

   ```json
   {"discoveryMethod":"topic","topics":["BBA students"],"socialNetwork":"reddit","region":"Jaipur","topicMatching":"related","maxResults":5}
   ```

2. Follow **Run the Actor**.
3. Check the location in the original post because `region` is a search term and results can come from elsewhere. Return `inviteUrl`, the name from `preview.name` when present, and `source.pageUrl` so the user can check the original post. Use `discovery.topic` to show which requested topic first produced each saved link.

## Build a directory shortlist by country and language

1. Choose a directory category, country, and language. Use the full labels from the input schema. Choose `linkScope` to collect groups, Channels, or both.

   ```json
   {"discoveryMethod":"category","category":"Business","categoryCountry":"India","categoryLanguage":"English","linkScope":"groups","maxResults":10}
   ```

2. Follow **Run the Actor**.
3. Return `inviteUrl` and available `groupDetails` such as name, category, country, and language. Treat those values as directory listings.

## Check a list of existing invites

1. Put each public invite URL or group invite code in `invites`. Replace the sample with the user's invites. See the result-limit rule in **Gotchas** when checking the full list.

   ```json
   {"discoveryMethod":"invite","invites":["https://www.whatsapp.com/channel/0029Va4K0PZ5a245NkngBA2M"]}
   ```

2. Follow **Run the Actor**.
3. Match returned `inviteUrl` values to the submitted invites by code or Channel ID. Report `linkType` and available `preview` fields, such as `memberCount` for groups or `followerCount` and `recentPosts` for Channels. Mark unmatched invites as unconfirmed because an unavailable preview or read failure can leave an invite out.

## Extract invites from known public pages

1. Enter the public pages as `pages` objects. For access by country or links inside a page, read [page scan limits](references/page-scan.md) before submitting the input.

   ```json
   {"discoveryMethod":"page","pages":[{"url":"https://hartford.imanet.org/discussion/wanna-join-study-group-2?ssopc=1"}],"maxResults":10}
   ```

2. Follow **Run the Actor**.
3. Return `inviteUrl` with `source.pageUrl`, the submitted page. Include `source.snippet` when available so the user can see the text around the invite.

## Gotchas

- All four methods require a public name or image in the WhatsApp preview. For groups found by topic, only a custom picture qualifies if the name is missing. Channels found by topic on Instagram, TikTok, LinkedIn, or Pinterest require a public name.
- Set a positive `maxResults` when you need a small batch. Zero or an omitted limit collects all available matches. Pricing can include a start charge and a charge per saved link.
- Leave `minMembers` and `maxMembers` unset if you need Channels or groups with no published count. Either filter needs a published group member count.
- An empty dataset means the run saved no rows. Check the run status and warnings before drawing conclusions about the source. A source read warning can also mean a successful run saved only some results.
