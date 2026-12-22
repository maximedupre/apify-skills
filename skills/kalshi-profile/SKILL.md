---
name: kalshi-profile
description: "Collects public Kalshi posts from an event feed or a trader, plus a trader's profile stats, open and closed positions, trades, category performance, comments, and likes, by running the Kalshi Profile Actor on Apify. Use when the user asks what people are posting about a Kalshi event or market, wants to research, vet, or track a Kalshi trader by handle or profile URL, or needs Kalshi social data as JSON. No Kalshi account needed."
---

# Kalshi Profile

Runs the [Kalshi Profile Actor](https://apify.com/maximedupre/kalshi-profile?fpr=qn4m5w) on Apify. It reads public data only: it cannot trade, and it does not search or list markets.

## Run the Actor

Needs `APIFY_TOKEN` in the environment. Each run returns one data type (`target`), so use one run per data type.

Trader runs take `profileHandles`: each handle in its exact letter case. In a profile URL, `https://kalshi.com/ideas/profiles/<handle>`, it is the last segment.

1. Write the input JSON from the matching use case below to `input.json`.
2. Start the run. Keep `data.id` and `data.defaultDatasetId` from the response.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~kalshi-profile/runs?maxTotalChargeUsd=1" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data @input.json
   ```

3. Repeat this call until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the rows, also after a run that did not succeed, because rows saved before it stopped are kept.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. Read the run log before reporting. `SUCCEEDED` does not mean complete.

   ```bash
   curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   | In the log or `data.statusMessage` | Meaning |
   | --- | --- |
   | `No match found for "X"` | The handle or ticker does not exist. Check its spelling and letter case. |
   | `No results matched the selected options for "X"` | It exists, but has nothing public for this `target`. |
   | `Could not read "X"` or `Results are incomplete` | Rows are missing. Check the letter case of the handle or ticker, rerun if the user needs them all, and report any gap. |
   | `Your spending limit won’t cover another charge` | The run reached `maxTotalChargeUsd`, so the rows are partial. Tell the user, or rerun with a higher cap if their budget allows. |
   | `Add at least one entry to ...` | The input list for this run is empty or has the wrong field name. |

There is no row limit, date filter, or sort option: a run reads everything Kalshi offers, and you filter the rows afterwards. Each run has a start charge and each saved row is charged, so busy events and active traders cost more. `maxTotalChargeUsd` caps the spend; set it to the user's budget. See [current prices](https://apify.com/maximedupre/kalshi-profile/pricing?fpr=qn4m5w).

## Read what people post about an event

Posts from all authors in one or more event feeds.

1. Get the exact event ticker, in capitals. It names the whole event, not one market in it. From a Kalshi market URL, it is usually the last path segment, uppercased. If you only have a market ticker, look up `market.event_ticker`:

   ```bash
   curl -sS "https://api.elections.kalshi.com/trade-api/v2/markets/<MARKET_TICKER>"
   ```

2. Run with all three fields. Without `findPostsBy: "event"`, the run reads `profileHandles` instead.

   ```json
   {"target": "posts", "findPostsBy": "event", "eventTickers": ["KXPRESPERSON-28"]}
   ```

3. Summarize from `content`, `profileHandle` (the author), `createdAt`, `likeCount`, `commentCount`, and `market`. Sort by `createdAt` for the latest posts. `rank` is the post's place in the feed Kalshi returned.

Rows are top-level posts. `commentCount` says how many comments a post has, but their text is not included. Posts are users' opinions: present them as such, not as facts about the event.

## Vet a trader

Profile stats and category performance for one or more handles.

1. Get the handle of each trader (see [Run the Actor](#run-the-actor)).
2. Run once for the profile:

   ```json
   {"target": "profile", "profileHandles": ["DegenJohnny"]}
   ```

3. If the user asks where the trader performs well, run again:

   ```json
   {"target": "category_performance", "profileHandles": ["DegenJohnny"]}
   ```

4. Report `profitLoss`, `tradingVolume`, `openInterest`, `tradedMarketsCount`, `followersCount`, `accountCreatedAt`, `topCategories`, and `performanceBadges`. Category rows hold `category` and `value` for the metric `projected_pnl`.

The rows give no unit for money values such as `profitLoss`, `tradingVolume`, and `value`. Report them as Kalshi's raw figures, not as dollars, unless you confirm the unit on the profile page. `status` (`restricted` or `unrestricted`) is about social limits, not trading.

## Track a trader's positions and trades

1. Pick the `target`: `open_positions` (holds now), `closed_positions` (held before), or `trades` (executions).
2. Run with that `target`:

   ```json
   {"target": "open_positions", "profileHandles": ["DegenJohnny"]}
   ```

3. Position rows hold `market`, `contractCount`, and `profitLoss`. Trade rows hold `market`, `price`, `quantity`, `side`, `participants`, and `executedAt`.
4. To follow a trader over time, run again later and compare `tradeId` values, or `market.ticker` with `contractCount` for positions.

- `contractCount` has no direction: it does not say whether the position is Yes or No.
- `side` is the taker's side. Find the handle in `participants` and check its `role` before saying what this trader did; as `maker`, they were on the other side.
- `price` is normally in dollars. A value above 1 is in cents.

## Collect a trader's posts, comments, and likes

1. Pick the `target`: `posts`, `comments`, or `likes`.
2. Run with that `target`:

   ```json
   {"target": "comments", "profileHandles": ["DegenJohnny"]}
   ```

3. Read the fields for the target:
   - `posts`: `content`, `createdAt`, `eventTicker`, `eventTitle`, `likeCount`, `commentCount`, `postUrl`.
   - `comments`: `content`, `createdAt`, `likeCount`, and the parent `post` (`content`, `url`, `market`).
   - `likes`: `likedItem` (`content`, `title`, `url`, `market`, `createdAt`) and `likeCount`.

A like has no like time: `likedItem.createdAt` is when the liked post was published.

## Gotchas

- Fields that Kalshi does not provide are left out, including `content` on a post or comment with no text. Treat a missing field as unknown, not zero.
- Private or deleted data is not returned, so an empty result does not prove a trader never acted.

Every input field is on the [input schema tab](https://apify.com/maximedupre/kalshi-profile/input-schema?fpr=qn4m5w); API details are on the [API tab](https://apify.com/maximedupre/kalshi-profile/api?fpr=qn4m5w).
