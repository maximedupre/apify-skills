# Ticket listings

## Fields of one listing

`listings[]` on an event item. Every field except `listingId` can be absent.

| Field | Meaning |
| --- | --- |
| `listingId` | Listing ID. |
| `section`, `row` | Where the seats are. |
| `seatNumbers` | Seat numbers, when TickPick shows them. |
| `price` | Price of one ticket with fees included, in the item's `currency`. |
| `quantity` | Tickets in the listing. |
| `sellableQuantities` | How many tickets you can buy from it. A listing of 4 may not sell 3. |
| `deliveryType` | How the tickets are delivered. |
| `notes` | Seller and seat notes, such as a partial view. |
| `dealScore` | TickPick's deal score for the listing. |
| `inHandDate` | Date the seller has the tickets; today or earlier means now. |
| `venueSectionId` | Matches `venueSections[].sectionId` on the same item. |
| `seatViewImageUrls`, `seatViewPanoramaUrls` | Images of the view from the section. |

Parking passes are not listings.

## Filters

General admission offers of organizer events often have no `sellableQuantities`, so the quantity filter in SKILL.md drops them. For those events, select on `price` and report `quantity` when present.

Seats in one zone (a zone is an area of the venue, such as `100s`):

```bash
jq -r --arg zone "100s" '.[] | .name as $event
  | ([.venueSections[]? | select(.zone == $zone) | .sectionId]) as $ids
  | .listings[]? | select(.venueSectionId as $id | $ids | index($id))
  | [$event, .section, .row, .price] | @tsv' events.json
```

List the zone names first, because they differ by venue: `jq '[.[].venueSections[]?.zone] | unique' events.json`. Organizer event listings have no `venueSectionId`; select those on `section`.

## Seat map and seat views

1. `seatMapImageUrls` holds links to SVG maps of the venue. Download each one the user wants with `curl -sS -o seat-map.svg "LINK"`.
2. Download them in the same session: they live in the run's storage, which Apify removes after a while.
3. Maps show sections, and rows for only some venues. Some venues have no map.
4. For the view from a seat, give the user the listing's `seatViewImageUrls` links.
