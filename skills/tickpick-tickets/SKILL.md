---
name: tickpick-tickets
description: "Gets TickPick ticket prices, event details, and seat-level ticket listings with the Apify TickPick Tickets Scraper. Use when the user wants to check or track TickPick prices for a concert, game, or show, list upcoming events of a team, performer, search, or category, or find the cheapest seats by section, row, and quantity."
---

# TickPick tickets

Runs the [TickPick Tickets Scraper](https://apify.com/maximedupre/tickpick-tickets?fpr=qn4m5w) on Apify. It reads TickPick links and saves one dataset item per event. It collects data only and cannot buy tickets; send the user to the item's `url` to buy.

Needs `APIFY_TOKEN` in the environment, plus `curl` and `jq`. Runs are paid: an event charge per saved event, a listings charge (many times the event charge) per event that gets ticket listings, and a run start charge. Read the [pricing tab](https://apify.com/maximedupre/tickpick-tickets/pricing?fpr=qn4m5w) before a large run or to answer cost questions.

## Pick the use case

| The user has or wants | Use case |
| --- | --- |
| Specific events, and their price figures | [Check prices of known events](#check-prices-of-known-events) |
| A team, performer, search term, or category, and the events behind it | [Find events and compare them](#find-events-and-compare-them) |
| Actual seats: section, row, price per ticket, quantity, seat map | [Find the best seats](#find-the-best-seats) |

## Run the Actor

Every use case writes `input.json`, then runs this as one script. Set `maxTotalChargeUsd` to the most the run may cost in USD; the Actor stops saving events at that limit.

```bash
API=https://api.apify.com/v2
AUTH="Authorization: Bearer $APIFY_TOKEN"
RUN=$(curl -sS -X POST "$API/acts/maximedupre~tickpick-tickets/runs?maxTotalChargeUsd=1" \
  -H "$AUTH" -H "Content-Type: application/json" --data @input.json)
RUN_ID=$(jq -r '.data.id // empty' <<<"$RUN")
[ -n "$RUN_ID" ] || { echo "$RUN" >&2; exit 1; }
while :; do
  RUN=$(curl -sS "$API/actor-runs/$RUN_ID?waitForFinish=60" -H "$AUTH")
  STATUS=$(jq -r '.data.status // empty' <<<"$RUN")
  case "$STATUS" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    "") echo "$RUN" >&2; sleep 10 ;;
    *) sleep 5 ;;
  esac
done
echo "run $RUN_ID: $STATUS $(jq -r '.data.statusMessage // ""' <<<"$RUN")"
curl -sS "$API/datasets/$(jq -r .data.defaultDatasetId <<<"$RUN")/items?format=json" -H "$AUTH" > events.json
jq length events.json
curl -sS "$API/logs/$RUN_ID" -H "$AUTH" | grep -E '⚠️|❌|No |spending limit' || true
```

The run is complete when the status is terminal and you have read the printed log lines. They name links that failed and events that are missing or incomplete, so tell the user about them; a `SUCCEEDED` run can hold zero events. A run that did not succeed may still have saved events in `events.json`.

All input fields are in the [input schema tab](https://apify.com/maximedupre/tickpick-tickets/input-schema?fpr=qn4m5w); API details are in the [API tab](https://apify.com/maximedupre/tickpick-tickets/api?fpr=qn4m5w).

## Check prices of known events

1. Get the full TickPick event link of each event. If the user only names the event, do [Find events and compare them](#find-events-and-compare-them) with a search link and take `url` from the matching item.
2. Write `input.json` with the user's links in place of the example, which stops working once the event has passed:

```json
{
  "findEventsFrom": "eventLinks",
  "eventUrls": [
    { "url": "https://www.tickpick.com/buy-vancouver-canucks-vs-tampa-bay-lightning-tickets-rogers-arena-1-7-27-7pm/8139654/" }
  ]
}
```

3. [Run the Actor](#run-the-actor).
4. Report the figures:

```bash
jq -r '.[] | [.name, .startDateLocal, .venue.name, .minPrice, .averagePrice, .maxPrice, .currency, .ticketCount, .url] | @tsv' events.json
```

5. To track prices over time, keep the event links, run again later, save each result with the time of the run, and compare by `eventId`. The data is a snapshot with no price history.

Done when every requested link has an item or a stated reason it has none.

## Find events and compare them

1. Choose the page link:
   - Performer or team page, such as `https://www.tickpick.com/nhl/vancouver-canucks-tickets/`: all of their upcoming events. Best when you know it.
   - Search link, `https://www.tickpick.com/search/?q=TERM` with `TERM` URL-encoded: up to 300 events. Use it when you have only a name. Its items carry `performers[].url`, which gives the performer page link.
   - Category page, such as `https://www.tickpick.com/concert-tickets/`: only the events listed on that page, up to 16.
   - Venue pages are not supported. Use a search link with the venue name and filter on `venue.name`.
2. Write `input.json`. `maxEventsPerPage` limits each link and `maxItems` limits the whole run; leaving both out gets every event.

```json
{
  "findEventsFrom": "pageLinks",
  "pageUrls": [
    { "url": "https://www.tickpick.com/nhl/vancouver-canucks-tickets/" }
  ],
  "maxItems": 25
}
```

3. [Run the Actor](#run-the-actor).
4. Filter on the user's dates, city, and performer, because a search also matches loosely. Items are not saved in order, so sort them:

```bash
jq -r 'sort_by(.startDateLocal) | .[]
  | select(.startDateLocal >= "2027-01-01")
  | [.startDateLocal, .name, .venue.city, .venue.name, .minPrice, .url] | @tsv' events.json
```

5. If the user needs seats for some of these events, continue with [Find the best seats](#find-the-best-seats) for those events only, which avoids paying the listings charge on the rest.

Done when the list answers the user's filters and says if a limit or page cap may have cut it off.

## Find the best seats

Read [references/listings.md](references/listings.md) before this use case: it has the listing fields, the filters, and the seat map steps.

1. Get the event links (see [Find events and compare them](#find-events-and-compare-them)).
2. Write `input.json`. `maxListingsPerEvent: 0` gets all listings. A limit keeps the first ones TickPick returns, which are not necessarily the cheapest, and the charge per event is the same either way.

```json
{
  "findEventsFrom": "eventLinks",
  "eventUrls": [
    { "url": "https://www.tickpick.com/buy-vancouver-canucks-vs-tampa-bay-lightning-tickets-rogers-arena-1-7-27-7pm/8139654/" }
  ],
  "includeListings": true,
  "maxListingsPerEvent": 0
}
```

3. [Run the Actor](#run-the-actor).
4. Show the cheapest listings that sell the number of tickets the user needs:

```bash
jq -r --argjson n 2 '.[] | .name as $event | .url as $url
  | [.listings[]? | select(.price != null and ((.sellableQuantities // []) | index($n)))]
  | sort_by(.price) | .[:10][]
  | [$event, .section, .row, .price, .deliveryType, (.notes // [] | join("; ")), $url] | @tsv' events.json
```

5. Quote the seller `notes` with each pick, since they state problems such as a blocked view.

Done when each event has its matching seats, or a statement that none matched or that it came without listings.

## Gotchas

- A field TickPick does not state is absent from the item, not `null` or `0`.
- `maxPrice`, `averagePrice`, and `ticketCount` are TickPick's stated figures and may leave out some tickets on sale. Do not present them as the true maximum or total. Parking passes are apart, under `parking`.
- When the time is not decided yet, `startDateLocal` is a date only and `startDateUtc` is absent.
- Links containing `/organizer/event/` are events sold by their organizer. Their items have `ticketTypes` and `endDateLocal`, no `averagePrice`, `ticketCount`, or `parking`, their listings have no `dealScore` or seat view images, and prices are before sales tax.
- An event without `listings` means none were on sale, they could not be read, or the spending limit did not cover them.
