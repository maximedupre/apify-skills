# Availability checks

Use the [input schema](https://apify.com/maximedupre/opentable-resy-scraper/input-schema?fpr=qn4m5w) for date and party-size constraints.

| Platform | Inputs | Result |
| --- | --- | --- |
| OpenTable | `includeAvailability: true`, `reservationDate`, `reservationTime`, `partySize`, `maxAvailabilitySlots` | `openTable.availability` |
| Resy | `availabilityDate`, `partySize`; optional `calendarStartDate`, `calendarEndDate`, `bookableOnly` | `resy.availability`, `resy.calendar` where available |

1. Set `partySize` from 1 to 12. For OpenTable, use `reservationDate` as a calendar date or relative value such as `tomorrow`; `reservationTime` uses `HH:MM` in the restaurant's local time. For Resy, use calendar dates in `YYYY-MM-DD` form. Set both platforms' dates explicitly when comparing the same day.
2. Enable `includeAvailability` for OpenTable. Its positive `maxAvailabilitySlots` caps seating times per restaurant; `0` requests all available times. Each completed saved check has an additional charge, even when it finds no bookable times. Leaving the switch off skips this addition regardless of the slot limit.
3. Resy availability is included without the OpenTable switch. Use `bookableOnly: true` to retain only Resy venues with bookable times, or leave it false to retain profiles even when no tables are available. This switch does not filter OpenTable profiles. For multi-day Resy calendar context, set a calendar end date on or after the start date.
4. Interpret the returned availability object using its date, party size, and slots. A completed check with no slots means no times were found for that context. A missing availability object means the result does not establish availability; check warnings before retrying or reporting it as unavailable. Optional calendar data and booking policies may also be absent.
5. Return each profile's checked date, party size, seating times, and booking link where present. Availability is a snapshot and can change before booking.
