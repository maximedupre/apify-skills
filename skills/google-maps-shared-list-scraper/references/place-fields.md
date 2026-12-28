# Reading place rows

Read this when you reshape, join, or deduplicate rows, or when you explain odd values to a user.

## Place identifiers

- `cid` is a string that holds a signed 64-bit number. It is negative for many places. To get the usual unsigned CID, add 2^64 (18446744073709551616) to a negative value. Use big-integer math: the number does not fit in a float.
- `placeIdChIJ` (`ChIJ...`) is the ID that the Google Places API uses. `placeId` is the short `/g/...` ID. Use either one to join rows from different runs, because names and addresses can change.
- To link to a place, use `googleMapsUrl`. Leave the signed `cid` out of links you build.

## Opening hours

- `businessHours` holds one entry per day (`day`, `hours`). Google splits an opening that goes past midnight: `7 PM-12 AM` on Monday and `12 AM-1 AM` on Tuesday. To get "Monday 7 PM to 1 AM", join a day's interval that ends at `12 AM` with the next day's interval that starts at `12 AM`.
- The intervals in one day are not always in time order. Sort them before you compare them.
- `currentDayHours` is a separate statement for the day the run read it, in the place's own time zone. It has no day name, and a range in it can end after midnight, so it often differs from the matching `businessHours` day.

## Other values kept as Google shows them

- `address` usually starts with the place name, as in `Bruno, 211a Victoria Park Rd, London E9 7JN, United Kingdom`. Use `city`, `postalCode`, and `countryCode` when you need clean parts.
- `socialLinks` taken from Google Maps are kept as listed, so one can be a generic page such as `https://www.instagram.com/explore/`. Drop links that do not point to a profile before you use them for outreach.
- `isClaimed` is often absent. Treat a missing value as unknown, not as unclaimed.
- `externalRatings[].rating` can carry float noise, such as `4.800000190734863`. Round to one decimal for display.
- `prices` on hotels can repeat entries and can use a currency that differs from the place's country. Deduplicate on all keys and check `currency` before you compare prices.
- Some rows have only a few fields, such as `name`, coordinates, and list context, when Google shows no more for that place.
