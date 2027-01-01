---
name: google-maps-phone-number-scraper
description: "Scrapes business phone numbers and lead details from Google Maps by search term and location, Google Maps link, or place ID, with optional website emails, social links, owners and staff. Use when the user wants local business leads, a cold-call or outreach list, phone numbers for known businesses, businesses without a website, or only businesses that earlier runs of a repeated search did not return, in a city, postal code, radius, or drawn area."
---

# Google Maps Scraper: leads with emails and phone numbers

Runs the Apify Actor [maximedupre~google-maps-phone-number-scraper](https://apify.com/maximedupre/google-maps-phone-number-scraper?fpr=qn4m5w). It saves one row per business that has a public phone number. Businesses without one are skipped.

Runs cost money. Check the [pricing tab](https://apify.com/maximedupre/google-maps-phone-number-scraper/pricing?fpr=qn4m5w) for cost questions. Set `maxPhoneNumbers` to the number the user needs, because an empty value or `0` saves every available result.

## Run the Actor

Needs `APIFY_TOKEN` in the environment.

1. Write the JSON input of the matching use case to `input.json`.
2. Start the run. Keep `data.id` (the run ID) and `data.defaultDatasetId` from the reply. A reply with `error` instead means no run started, so fix what `error.message` names.

   ```sh
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~google-maps-phone-number-scraper/runs?timeout=3600" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data-binary @input.json
   ```

   `timeout=3600` (seconds) replaces the Actor's short default, which can end large, uncapped, or website-detail runs early. If a run still ends `TIMED-OUT`, its input was not fully searched. To cap spend, append `&maxTotalChargeUsd=<usd>` to the URL.

3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`.

   ```sh
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the rows. Do this for every terminal status, because a run that stopped early keeps the rows it already saved.

   ```sh
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

   Use `format=csv` when the user wants a spreadsheet.

5. Read `data.statusMessage` and the log, then report the row count and any input that gave nothing or was only partly read. A `SUCCEEDED` run can still have missing inputs.

   ```sh
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

All input fields: [input schema tab](https://apify.com/maximedupre/google-maps-phone-number-scraper/input-schema?fpr=qn4m5w). API details: [API tab](https://apify.com/maximedupre/google-maps-phone-number-scraper/api?fpr=qn4m5w).

## Build a local lead list

For a call list of one or more business types in chosen places.

1. Put business types in `targets` and places in `locations`. Each term is searched in each location. A single term that names its place, such as `plumbers in Austin`, works without `locations`, but one such search stops at a few hundred places at most.
2. Set `country` to the country of the places, as a two-letter code such as `DE`. It defaults to the United States.
3. Add only the filters the user asked for: `websiteFilter` (`withoutWebsite` finds businesses to sell a website to), `minimumRating`, `categories` (Google Maps category names, such as `Plumber`), `skipClosed`, `openNow`, `onlyNameMatches`.
4. Set `maxPhoneNumbers`, which caps the whole run across all terms and locations.
5. Run the Actor.

```json
{
  "targets": ["plumbers", "electricians"],
  "locations": ["Austin, TX", "78704"],
  "country": "US",
  "websiteFilter": "withoutWebsite",
  "skipClosed": true,
  "maxPhoneNumbers": 200
}
```

To search a radius or a drawn shape instead of named places, use `searchCircle` or `searchArea` (at least 3 corner points in order):

```json
{
  "targets": ["dentists"],
  "searchCircle": { "latitude": 30.2672, "longitude": -97.7431, "radiusKm": 5 },
  "maxPhoneNumbers": 100
}
```

## Enrich leads with emails, social links, and staff

For outreach that needs more than the listed phone number.

1. Start from the input of any other use case.
2. Set `includeWebsiteContactDetails` to `true` for `emails`, `websitePhones`, and `socialLinks`. Set `includeWebsitePeople` to `true` for `people` (names with any job title, email, phone, and LinkedIn profile the website shows). Each costs extra per business where something is found, so turn on only what the user needs.
3. Set `websiteFilter` to `withWebsite` when every row must be a business that can be enriched.
4. If coverage is low, raise `maxWebsitePagesPerBusiness` (default 5). `maxContactDetailsPerBusiness` and `maxPeoplePerBusiness` default to 5, and `0` keeps all found on the pages visited.
5. Run the Actor.

```json
{
  "targets": ["dentists"],
  "locations": ["Austin, TX"],
  "websiteFilter": "withWebsite",
  "includeWebsiteContactDetails": true,
  "includeWebsitePeople": true,
  "maxPhoneNumbers": 25
}
```

## Look up phone numbers for known businesses

For a user who already has names, Google Maps links, or place IDs.

1. Pick one input kind. Only the fields of the chosen `findBy` are read, so use a separate run for each kind.
   - Names with a city: `targets`, with `onlyNameMatches` set to `true` to drop other businesses.
   - Google Maps search links, business links, or short share links: `findBy` set to `urls`, links in `startUrls`.
   - Google place IDs: `findBy` set to `placeIds`, IDs in `placeIds`.
2. For names, set `maxPhoneNumbers` only as a safety cap above the number of names, because one name can match several branches.
3. Run the Actor.
4. Join rows back to the user's list with `matchedInput`. A business matched by two inputs is saved once, under one of them. For an input without a row, report the reason its log line gives, such as no match, no public phone number, filtered out (`onlyNameMatches` can do this), already found for another input, or could not be read. If it has no log line and the run reached `maxPhoneNumbers` or the spend cap, it was not fully searched: rerun it.

```json
{ "targets": ["Joe's Pizza, Boston"], "onlyNameMatches": true, "maxPhoneNumbers": 10 }
```

```json
{ "findBy": "urls", "startUrls": [{ "url": "https://www.google.com/maps/search/dentists+in+Boston" }], "maxPhoneNumbers": 20 }
```

```json
{ "findBy": "placeIds", "placeIds": ["ChIJN1t_tDeuEmsRUsoyG83frY4"] }
```

## Get only new businesses on repeat runs

For recurring prospecting that must not return the same lead twice.

1. Build the input as for a lead list and set `onlyNewBusinesses` to `true` from the first run. The first run returns current matches and remembers the ones it saved, so with a `maxPhoneNumbers` cap, later runs also deliver matches the cap left out.
2. Repeat with the same `country` and the same search wording, locations, circle, or area. A changed value counts as a new search and returns known businesses again.
3. Run the Actor on the user's schedule, for example with an Apify schedule.
4. An empty dataset with a log line that the options left out every match means no new business passed the filters.

```json
{
  "targets": ["coffee shops"],
  "locations": ["Portland, OR"],
  "onlyNewBusinesses": true,
  "maxPhoneNumbers": 100
}
```

"New" means not returned before by this search, not recently opened.

## Output

Every row has `matchedInput`, `name`, `phoneNumber` (international format), and `googleMapsUrl`. Other fields appear only when a value was found, so treat each as optional. Common ones: `address`, `addressParts`, `website`, `categories`, `rating`, `reviewCount`, `businessStatus`, `openingHours`, `googleMapsId`, `coordinates`, and with website details `emails`, `websitePhones`, `socialLinks`, `people`.

```json
{
  "matchedInput": "dentists in Austin",
  "name": "Austin City Dental",
  "phoneNumber": "+15124518256",
  "website": "http://www.austincitydental.com/",
  "emails": ["info@austincitydental.com"],
  "rating": 5,
  "googleMapsUrl": "https://www.google.com/maps/place/?q=place_id:ChIJBy72toXKRIYRhRa4pGMKusA"
}
```

## Gotchas

- `FAILED` with the status message `Google Maps is unavailable. Please try again later.` means Google Maps could not be read and nothing was saved. The input is not at fault: run the same input again after a few minutes, and tell the user if it keeps failing.
- A log line `Could not read <input>` means that input is missing or incomplete. Rerun only that input.
- Input that passes the input schema but that the Actor rejects, such as a missing `targets` list or a country that is not available at the moment, ends as `SUCCEEDED` with no rows and the reason in `data.statusMessage`. Fix what it names before a rerun.
- `maxPhoneNumbers` counts businesses, despite its name.
- `searchCircle`, `searchArea`, and `locations` add to each other and do not narrow one another. A circle or area keeps only businesses inside it, but a location without a Google Maps outline (a street, an address, some postal codes) can return nearby businesses.
- `priceLevels` (`$` to `$$$$`) only has an effect on food and drink searches, and a weak one. The `priceLevel` output is Google's price text, not one of these levels.
- `websitePhones` can include fax numbers and numbers of other organizations, so prefer `phoneNumber` for calls.
- Website reading does not run page scripts, so some emails and people are missed.
