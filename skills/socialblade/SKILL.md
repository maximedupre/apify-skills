---
name: socialblade
description: "Gets public Social Blade stats for YouTube, TikTok, Twitch, Instagram, and Facebook creators: subscribers or followers, views, grades, ranks, history, growth, estimated earnings (YouTube only), and top or bottom creator rankings, by running an Apify Actor. Use when asked for Social Blade data, to vet or compare influencers, to estimate what a YouTube channel earns, to chart follower or subscriber growth, to list the top creators by a metric, or to find a creator's accounts by name."
---

# Social Blade creator stats

Runs the [Social Blade Actor](https://apify.com/maximedupre/socialblade?fpr=qn4m5w) on Apify. It needs `APIFY_TOKEN` in the environment, plus `curl` and `jq`. Every saved row is billed to the token's account.

## Choose the use case

| The user wants | Section |
| --- | --- |
| Stats, grade, ranks, or YouTube earnings for creators they can name by link, handle, or ID | Check known creators |
| Change over time: follower history, growth, projections | Track growth |
| The highest or lowest creators by a metric | Rank creators |
| A creator's accounts when only the name is known | Find creators by name |

All input fields are on the [input schema tab](https://apify.com/maximedupre/socialblade/input-schema?fpr=qn4m5w).

## Run the Actor

Every use case runs this way. Write the use case's input to `input.json`, then:

```bash
API=https://api.apify.com/v2
AUTH="Authorization: Bearer $APIFY_TOKEN"
run=$(curl -sS -X POST "$API/acts/maximedupre~socialblade/runs" \
  -H "$AUTH" -H "Content-Type: application/json" --data @input.json)
RUN_ID=$(echo "$run" | jq -er .data.id) || { echo "$run"; exit 1; }
while :; do
  run=$(curl -sS "$API/actor-runs/$RUN_ID?waitForFinish=60" -H "$AUTH")
  status=$(echo "$run" | jq -r .data.status)
  case "$status" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
  sleep 5
done
echo "$RUN_ID $status $(echo "$run" | jq -r '.data.statusMessage // ""')"
DATASET_ID=$(echo "$run" | jq -r .data.defaultDatasetId)
curl -sS "$API/datasets/$DATASET_ID/items?format=json" -H "$AUTH" > items.json
jq length items.json
```

Then check the log, whatever the status, because a `SUCCEEDED` run can hold zero or partial rows. Invalid input also ends `SUCCEEDED` with no rows, and the status message says why:

```bash
curl -sS "$API/actor-runs/$RUN_ID/log" -H "$AUTH" > run.log
grep -E 'Could not process|Some work could not|No profile was found|No results were found' run.log
```

| Log line | Meaning | Report it as |
| --- | --- | --- |
| `Could not process "<value>"` | The fetch failed or the reference is not supported | Not retrieved: fix the reference or retry it |
| `Some work could not be saved or completed (N)` | N items are missing or incomplete | Partial results |
| `No profile was found for "<value>"` | Social Blade showed no profile for that reference | Not found |
| `No results were found for "<name>" on <platform>` | That search matched nothing | No match on that network |

To cap spend, add `maxItems` to the input, or append `?maxTotalChargeUsd=<amount>` to the start URL. Current prices are on the [pricing tab](https://apify.com/maximedupre/socialblade/pricing?fpr=qn4m5w). For calling the API another way, see the [API tab](https://apify.com/maximedupre/socialblade/api?fpr=qn4m5w).

## Check known creators

1. Collect one reference per creator. Accepted forms:
   - a Social Blade profile URL, such as `https://socialblade.com/youtube/handle/veritasium`
   - `youtube.com/@handle`, `youtube.com/channel/<ID>`, `tiktok.com/@handle`, `instagram.com/<name>`, `twitch.tv/<name>`, or `facebook.com/<name>`, each with `https://`
   - a YouTube channel ID (`UC...`)
   - a plain handle, read on `handlePlatform` (`youtube` when left out)
2. Write the input. Full URLs can mix platforms; plain handles all use the one `handlePlatform`, so use URLs for a mixed list.

   ```json
   {
     "resultType": "profiles",
     "profileTargets": [
       "https://socialblade.com/youtube/handle/veritasium",
       "https://www.tiktok.com/@khaby.lame"
     ]
   }
   ```

3. Run the Actor.
4. Summarize, one line per creator:

   ```bash
   jq '.[] | {platform, creatorId, name, handle, username, identifiers, profileUrl, audience, grade, metrics, ranks,
     earnings: [.earnings.ranges[]? | select(.period == "monthly" or .period == "yearly")]}' items.json
   ```

   Only YouTube rows carry `earnings`. When the user asks what a creator earns on another platform, say the Actor does not provide it, and skip a run made only for that.

5. Match rows to the requested creators on the same `platform`. Take each reference's last path segment, or the plain value, drop a leading `@`, and compare it ignoring case with `handle`, `username`, `identifiers[].value`, and `creatorId`. A reference may name a username or ID that differs from the handle and the `profileUrl`. Report every creator that has no row, as not found or not retrieved according to the log.

`earnings.ranges` are Social Blade's low and high estimates, not payouts. Say so, and give the range, not a midpoint. Other `period` values include `daily` (with `date`), `daily-average`, `weekly-average`, `last-14-days`, and `last-30-days`.

## Track growth

1. Run a profile lookup exactly as in Check known creators.
2. Read [references/growth.md](references/growth.md) to extract history, period changes, and projections from the rows.
3. To build a longer history, rerun the same lookup on a schedule. The Actor keeps daily history in the key-value store `socialblade-creator-history` in the user's account and adds it to later profile runs, for up to about three years.

## Rank creators

1. Read [references/rankings.md](references/rankings.md) to pick the platform, metric, and filters. Each run returns one ranking of up to 100 creators.
2. Write the input:

   ```json
   {
     "resultType": "ranking",
     "rankingPlatform": "youtube",
     "youtubeRankingMetric": "subscribers",
     "rankingCountry": "US",
     "rankingCategory": "games",
     "maxItems": 20
   }
   ```

3. Run the Actor.
4. List by position:

   ```bash
   jq 'sort_by(.ranking.position) | .[] | {position: .ranking.position, name, handle, value: .ranking.value, profileUrl}' items.json
   ```

5. If the log shows `Could not process` or `Some work could not`, say the list is incomplete. This matters most for the five-creator metrics, which fetch each creator separately.
6. Ranking rows are lighter than profile rows. For grades, history, or YouTube earnings of chosen creators, pass their `profileUrl` values to Check known creators.

## Find creators by name

1. Write the input. Leave out `searchPlatforms` to search all five networks.

   ```json
   {
     "resultType": "profiles",
     "profileDiscovery": "names",
     "creatorNames": ["MrBeast"],
     "searchPlatforms": ["youtube", "tiktok"],
     "maxItems": 10
   }
   ```

2. Run the Actor. One name can match many accounts and each is billed, so keep `maxItems`, which counts across all names and networks.
3. Compare the matches:

   ```bash
   jq '.[] | {keyword, platform, name, handle, audience, verified, country, profileUrl}' items.json
   ```

4. Present the likely accounts with the evidence (name, audience size, verification). If the log has `Could not process "<name>"`, say the search for that name is incomplete: the line names no network, and one line covers all of them. A search hit is a candidate, not proof that the account belongs to the person, so list close calls as uncertain.

## Gotchas

- `FAILED` means the run could not get the data. It does not show that the creators do not exist. Keep any rows in `items.json`, then retry the missing creators later. `ABORTED` and `TIMED-OUT` runs can also hold rows.
- Fields Social Blade does not show are left out. Report them as unavailable, not as zero.
- Rows do not follow input order.
- `youtube.com/c/...` and `youtube.com/user/...` links are not supported. Use the `@handle` or channel ID.
- One creator listed twice gives one row.
- Grades, ranks, and earnings come from Social Blade and are not independently verified. Private, login-only analytics and post or video feeds are not available.
