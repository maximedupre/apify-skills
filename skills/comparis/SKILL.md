---
name: comparis
description: "Scrapes Comparis.ch for Swiss property listings, car listings, and real estate agencies, with optional business emails, websites, and social links. Use when the user wants Swiss rent or sale prices, homes for rent or sale in Switzerland, Swiss used-car prices, alerts for new Comparis listings, a list of Swiss real estate agencies, or contacts for the agencies and car dealers behind listings."
---

# Comparis

Runs the Apify Actor `maximedupre~comparis` ([Store page](https://apify.com/maximedupre/comparis?fpr=qn4m5w)). It reads public pages of `www.comparis.ch`. Comparis insurance, banking, telecom, and health comparisons are outside what it can read.

Each run is paid by the user's Apify account: a run start fee, one fee per saved row, and a fee for each extra search that finds something. Check the [pricing tab](https://apify.com/maximedupre/comparis/pricing?fpr=qn4m5w) before a large run.

## Run the Actor

Requires the `APIFY_TOKEN` environment variable. Every use case below supplies the JSON input for step 1.

1. Write the input to `input.json` and start the run. Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~comparis/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     --data @input.json
   ```

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. `waitForFinish=60` holds each request for up to 60 seconds.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the rows. Do this for `FAILED`, `ABORTED`, and `TIMED-OUT` too, because rows saved before the stop remain in the dataset.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Read `data.statusMessage` and the log before reporting, then tell the user about anything incomplete:

   ```bash
   curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

Run options go in the step 1 URL: `?timeout=<seconds>` gives a large run more time, and `?maxTotalChargeUsd=<amount>` caps what it can spend.

## Input rules for every run

- `resultType` is required: `listings` or `agencies`.
- Set `maxItems` to what the user needs. Left out or `0`, the run returns every match, which can be very large and costly. It counts rows across the whole run.
- All input fields are on the [input schema tab](https://apify.com/maximedupre/comparis/input-schema?fpr=qn4m5w). API details are on the [API tab](https://apify.com/maximedupre/comparis/api?fpr=qn4m5w).

## Comparis URLs for listings

`startUrls` is an array of `{"url": "..."}` objects on `https://www.comparis.ch`. Property and car URLs can be mixed.

| Wanted | URL path |
| --- | --- |
| All property | `/immobilien/result/list` |
| One property listing | `/immobilien/marktplatz/details/show/<id>` |
| All cars | `/carfinder/marktplatz` |
| Cars of one make | `/carfinder/marktplatz/audi` |
| One car listing | `/carfinder/marktplatz/details/show/<id>` |

For other filters, ask the user for the search URL from their browser, or use it if they gave one: the Actor keeps its filters. Remove any `page` parameter, because the search would start at that page.

A property search can also carry filters in a URL-encoded JSON `requestobject` parameter:

| Key | Value |
| --- | --- |
| `DealType` | `10` for rent, `20` for sale |
| `LocationSearchString` | A canton in German after `Kanton`, such as `Kanton Zürich`, `Kanton Genf`, `Kanton Waadt` |
| `PriceFrom`, `PriceTo` | Swiss francs, as text |
| `RoomsFrom`, `RoomsTo` | Number of rooms, as text |

For example, `{"DealType":10,"LocationSearchString":"Kanton Zürich","PriceTo":"3000"}` encodes to the URL in the first use case.

## Research property rents or sale prices

1. Build or take the search URL (see Comparis URLs).
2. Run with:

   ```json
   {
     "resultType": "listings",
     "startUrls": [
       {
         "url": "https://www.comparis.ch/immobilien/result/list?requestobject=%7B%22DealType%22%3A10%2C%22LocationSearchString%22%3A%22Kanton%20Z%C3%BCrich%22%2C%22PriceTo%22%3A%223000%22%7D"
       }
     ],
     "maxItems": 100
   }
   ```

3. Compare `price.amount` (Swiss francs) with `property.dealType`, `property.rooms`, `property.livingArea`, `property.category`, and `location`. Rent rows can also have `price.netRent`, `price.ancillaryCosts`, and `price.grossRent`, so compare like with like. Some rows include `property.priceHistory` and `property.valuationRating`.
4. Report the sample size. A run capped by `maxItems` is a sample, not the whole market.

## Compare car prices

1. Take the user's car search URL, or use a make URL.
2. Run with:

   ```json
   {
     "resultType": "listings",
     "startUrls": [{"url": "https://www.comparis.ch/carfinder/marktplatz/audi"}],
     "maxItems": 100
   }
   ```

3. Group by `vehicle.model`, then compare `price.amount` against `vehicle.mileage`, `vehicle.firstRegistration`, `vehicle.fuel`, and `vehicle.powerKw`. Some rows include `vehicle.priceRating` and `vehicle.marketPrice`.
4. A car search gives up to about 1,000 listings. For more, split it into several searches, such as one per make.

## Watch a search for new listings

A listing counts as new when no earlier run on the same Apify account delivered it, whatever that run's search or `onlyNewListings` setting. So new means new since a complete baseline, and listings that an earlier run already delivered are not repeated in it.

1. Narrow the search (see Comparis URLs) to keep the baseline cost down. A car search must stay within its result limit (see Compare car prices), or the baseline is incomplete.
2. Build the baseline with `maxItems` at `0`, so every match is delivered. This is the one case where an unlimited run is intended:

   ```json
   {
     "resultType": "listings",
     "startUrls": [{"url": "https://www.comparis.ch/immobilien/result/list?requestobject=%7B%22DealType%22%3A10%2C%22LocationSearchString%22%3A%22Kanton%20Uri%22%7D"}],
     "onlyNewListings": true,
     "maxItems": 0
   }
   ```

3. Confirm the baseline is complete: the run is `SUCCEEDED` and its log reports no unread or unsaved listings, no spending limit reached, and no `Could not remember some delivered listings` warning. Otherwise repeat the same input until a run does. That warning means delivered listings were not recorded, so later runs can return them again.
4. Repeat that input later, for example with an Apify schedule. Report the rows of these runs as new. If a run logs the `Could not remember` warning, tell the user that later runs can repeat some of its listings, and match `id` against rows already reported. No rows with a `No new listings` log line means nothing new, not a failure.

## Build a real estate agency list

1. Choose `agencyCantons` (two-letter codes such as `ZH`, `GE`, `VD`, or `all`). This is where the advertised property is, which can differ from the office canton.
2. Narrow by office or name if needed: `agencyTowns`, `agencyPostalCodes`, `agencyNames` (part of a name), `agencyOfferType` (`all`, `rent`, `sale`), `agencyRequirePhone`.
3. Run with:

   ```json
   {
     "resultType": "agencies",
     "agencyCantons": ["ZH"],
     "agencyRequirePhone": true,
     "discoverAgencyContacts": true,
     "maxItems": 100
   }
   ```

4. Use `name`, `contactPerson`, `phone`, `email`, `websiteUrl`, `location`, and `exampleListingUrl`. `discoverAgencyContacts` searches for a website or email that the Comparis partner page lacks; leave it off if the user needs no more than phone and address.
5. Before delivering outreach data, flag private people: advertisers can be individuals, not agencies.

## Find contacts for the agencies and dealers behind listings

1. Take the user's search or listing URLs (see Comparis URLs) and how many listings they need.
2. See what rows include at no extra charge by running a small batch of those URLs with every search switch off:

   ```json
   {
     "resultType": "listings",
     "startUrls": [{"url": "https://www.comparis.ch/carfinder/marktplatz/audi"}],
     "maxItems": 10
   }
   ```

   `contacts[]` carries `name`, `phone`, and `address` as Comparis shows them, and property rows can also carry `contactPerson` and `emails`.
3. If those are enough, run the same input with `maxItems` at the user's number and go to step 6.
4. Otherwise, read [references/contact-searches.md](references/contact-searches.md) to choose switches for only what the rows lack. Fees count per listing, so ten listings from one agency can be charged ten times. Emails cost far more than the others. Trial the choice on a small batch to see how often details are found:

   ```json
   {
     "resultType": "listings",
     "startUrls": [{"url": "https://www.comparis.ch/carfinder/marktplatz/audi"}],
     "discoverContactEmails": true,
     "discoverBusinessWebsites": true,
     "maxEmailsPerListing": 2,
     "maxItems": 10
   }
   ```

5. Run the trial input with `maxItems` at the user's number. This full run returns and charges the trial listings again. Leave `onlyNewListings` off, because it would also drop every listing any earlier run delivered.
6. Check every entry in `contacts[]` of the last run, because found details are on only one of them. Deduplicate businesses by email or website before outreach.

## Gotchas

- `SUCCEEDED` with no rows can mean a rejected input or an unsupported URL. The `statusMessage` or the log says which.
- One bad URL does not stop the run. It is skipped with a log warning, so check the log when a mixed run returns less than expected.
- Fields with no published value are left out of rows. Check that a field exists before reading it.
- `listingType` is `property`, `vehicle`, or `agency`. Split on it when a run mixes property and cars.
- Source text such as titles, categories, and fuel types is as Comparis states it, often in German. Town filters match the whole town name, so try both spellings, such as `["Zürich", "Zurich"]`.
- Agency filters are applied while reading property search results, so a narrow town or name filter across `all` cantons still takes a long run. Set `agencyCantons` when the user's area allows it.
- `description` can contain HTML.
- `FAILED` with a message that Comparis could not be read is temporary: retry later.
