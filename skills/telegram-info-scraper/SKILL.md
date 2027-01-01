---
name: telegram-info-scraper
description: "Looks up public Telegram users, bots, channels, groups and invite links through an Apify Actor and returns one row each with title, bio, member or subscriber counts, verification and scam flags, channel activity and bot commands. Use when the user has Telegram usernames, @handles or t.me links and wants to enrich a list, compare or track audience size, vet an account or invite link, get bot details or check a user's public stories. Not for finding new channels, reading message text or listing members."
---

# Telegram Info Scraper

Runs the [Telegram Info Scraper](https://apify.com/maximedupre/telegram-info-scraper?fpr=qn4m5w) Actor: known Telegram targets in, one row per resolved public entity out. It needs `APIFY_TOKEN` in the environment and no Telegram login.

Runs are pay-per-event: saved rows are charged, bot details and profile stories cost extra, and each run may carry its own start charge, so rerun missing targets together in one run. Check the [pricing tab](https://apify.com/maximedupre/telegram-info-scraper/pricing?fpr=qn4m5w) before a large list or when the user asks about cost.

## Run the Actor

Every use case below builds an input, then runs it this way.

1. Save the input to `input.json` and start the run:

```bash
curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~telegram-info-scraper/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  --data @input.json
```

Keep `data.id` (the run ID) and `data.defaultDatasetId`. To cap spend, append `?maxTotalChargeUsd=<usd>` to the URL. For a long list, also set `timeout=<seconds>` as a query parameter.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED` or `TIMED-OUT`:

```bash
curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

3. Fetch the rows, whatever the terminal status, because rows saved before a run stopped stay in the dataset:

```bash
curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

4. Account for every target. Match rows to targets by the `input` field (rows arrive in completion order). If a target has no row, read the log:

```bash
curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
```

| Log or state | Meaning | Action |
| --- | --- | --- |
| `Telegram did not return a public profile` | Private, missing or unavailable | Report it; a retry is unlikely to help |
| `Not a valid Telegram username, link, or invite link` | Unsupported format, such as a private `t.me/c/` link | Fix the target |
| `Telegram access failed` | Temporary access failure | Rerun that target |
| `Your spending limit won’t cover another charge` | Spend cap reached | Ask before raising the cap |
| No line, and another spelling of the same username or invite is in the list | Duplicates are looked up once | Reuse that row |
| No line, and `maxItems` rows were saved | Result limit reached | Expected |
| No line, and the run did not succeed | Run stopped early | Rerun only the missing targets, so saved rows are not paid twice |

The run is done when each target has a row or a stated reason.

Accepted targets: `name`, `@name`, `t.me/name`, `t.me/s/name`, `telegram.me/name`, `tg://resolve?domain=name`, and invite links (`t.me/+hash`, `t.me/joinchat/hash`, `tg://join?invite=hash`). All input fields are on the [input schema tab](https://apify.com/maximedupre/telegram-info-scraper/input-schema?fpr=qn4m5w); API details are on the [API tab](https://apify.com/maximedupre/telegram-info-scraper/api?fpr=qn4m5w).

## Use case: enrich a list of Telegram targets

For a CRM, lead sheet or research list that holds only handles or links.

1. Collect the targets from the user's data. Mixed kinds can share one run.
2. Run:

```json
{ "targets": ["@telegram", "https://t.me/durov", "@BotFather", "t.me/ru_python"] }
```

3. Join rows back to the source data on `input`.
4. Deliver `title`, `entityKind`, `bio`, `memberCount`, `isVerified`, `profilePhotoUrl` and `sourceUrl`, plus the targets that got no row and why. Download photos soon if the user needs the files, since the URLs point at Telegram's file host and may stop working.

## Use case: compare or track channel and group audiences

For competitor, community or sponsorship research on known channels and groups.

1. Put all channels and groups in one run:

```json
{ "targets": ["@telegram", "@durov", "@ru_python"] }
```

2. Rank by `memberCount` (subscribers for a channel, members for a group). Groups can also show `onlineCount`.
3. For channel activity, read `latestPostDate`, `latestMessageId`, `createdAt`, `photoCount`, `videoCount`, `fileCount` and `linkCount`. These come from the public web preview, so they are absent or `null` for groups and for channels without a preview.
4. To track change, save each run's rows with the run date and compare rows by their row key (see Gotchas). Schedule the run on Apify if the user wants it repeated.

Large channel counts are rounded as Telegram displays them (`8.87M` becomes `8870000`), so a small change between runs can be invisible. `previewPostCount` counts the posts on one preview page, not all posts of the channel.

## Use case: vet an account or invite link before trusting it

For moderation, fraud checks or deciding whether to join or reply.

1. Run the suspect username or invite link, plus the official account it claims to be when one is known:

```json
{ "targets": ["https://t.me/BotFather", "@telegram"] }
```

2. Compare `title`, `username`, `bio`, `isVerified`, `memberCount`, `createdAt` and `entityKind`. An invite link gives the preview that Telegram shows before joining, with `username` set to `null`.
3. Before reporting `isScam`, `isFake` or `isRestricted` as `true`, read `title` and `bio`: these flags match words on the public page (`scam`, `fake`, and `restricted` or `unavailable` for `isRestricted`), so a title such as "Fake News Watch" or a bio such as "we report scam accounts" sets one.
4. Report evidence, not a verdict. A missing verified badge or `false` flags do not prove that an account is safe.

## Use case: get bot descriptions and commands

For cataloguing or comparing Telegram bots.

1. Turn on `includeBotDetails`. `maxBotCommands` defaults to 10; `0` returns all available commands.

```json
{ "targets": ["@BotFather"], "includeBotDetails": true, "maxBotCommands": 0 }
```

2. Read `botInfo.description`, `botInfo.commands[]` (`command`, `description`) and `botActiveUsers` (monthly users, when shown).
3. When `botInfo` is missing, say the details were not available. It comes from a third-party bot directory that does not cover every bot, which does not mean the bot has no commands.

## Use case: check a user's public stories

1. Turn on `includeProfileStories`. `maxStoriesPerProfile` defaults to 10; `0` returns all available stories.

```json
{ "targets": ["@dmitry"], "includeProfileStories": true, "maxStoriesPerProfile": 10 }
```

2. Read `stories[]` (`id`, `postedAt`, `mediaType`, `isPinned`) and `hasPinnedStories`. The rows describe the stories and hold no media files.
3. Treat an empty `stories` list as "none visible" (the extra charge still applies), and a missing `stories` field as "not checked or not a user".

## Gotchas

- `SUCCEEDED` can still mean skipped targets, so always do step 4 of the run.
- `entityKind` is read from the public page: expect `group` for supergroups, and `unknown` when the page gives no clear signal.
- `telegramId` is usually `null` outside channels with a public preview. The row key is `username` compared without case, or `sourceUrl` when `username` is `null` (invite links).
- Leave `maxItems` out, or set `0`, to process every target.
