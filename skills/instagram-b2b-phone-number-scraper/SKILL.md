---
name: instagram-b2b-phone-number-scraper
description: "Scrapes public Instagram profiles for B2B leads with phone numbers, emails, and WhatsApp contacts, using an Apify Actor. Use when the user wants contacts or profile data for a list of Instagram accounts, wants to find businesses or creators on Instagram by keyword, hashtag, or city, or wants leads from an account's followers, related accounts, or a post's commenters or likers."
---

# Instagram B2B email and phone scraper

This skill runs the Apify Actor [`maximedupre/instagram-b2b-phone-number-scraper`](https://apify.com/maximedupre/instagram-b2b-phone-number-scraper?fpr=qn4m5w). Each dataset row is one public Instagram profile. No Instagram login or cookies are needed.

## Rules for every input

- **Turn contacts on.** `includePhoneNumbers`, `includeEmails`, and `includeWhatsappContacts` are all `false` by default, and rows then carry no contacts. Turn on only the types the user needs, because each delivered contact is charged.
- **Set `maxItems`.** It caps profile rows for the whole run. Omitted or `0` means every available one. Start small (10 to 25), show the user the rows, then scale.
- **Require a contact only with its switch on.** `contactRequirement` drops profiles that lack a contact, and it counts only enabled types:

| `contactRequirement` | Keeps profiles with | Switches to turn on |
| --- | --- | --- |
| `any` (default) | anything, contacts or not | none |
| `contact` | at least one contact | any of the three |
| `email` | an email | `includeEmails` |
| `phoneOrWhatsapp` | a phone number or WhatsApp contact | `includePhoneNumbers`, `includeWhatsappContacts`, or both |
| `emailAndPhone` | an email and a phone number | `includeEmails` and `includePhoneNumbers` |

- **Cap spend** with the `maxTotalChargeUsd` query parameter on the start request. Charges cover the run start, each profile row, each contact, and each email check. Read current prices on the [pricing tab](https://apify.com/maximedupre/instagram-b2b-phone-number-scraper/pricing?fpr=qn4m5w) before you quote a cost or start a large run.

## Run the Actor

Needs `APIFY_TOKEN` in the environment. Every use case below runs this way.

1. Write the input JSON to `input.json`.
2. Start the run and keep `data.id` (run id) and `data.defaultDatasetId` (dataset id):

```bash
curl -sS -X POST \
  "https://api.apify.com/v2/acts/maximedupre~instagram-b2b-phone-number-scraper/runs?maxTotalChargeUsd=1&timeout=3600" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d @input.json
```

Raise both query values to fit the job: `maxTotalChargeUsd` in US dollars, `timeout` in seconds.

3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

```bash
curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

4. Fetch the rows. Do this for every terminal status, because a stopped run keeps the rows it already saved:

```bash
curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
  -H "Authorization: Bearer $APIFY_TOKEN"
```

5. If rows are missing or fewer than expected, read `data.statusMessage` from step 3 and the log, then apply [Gotchas](#gotchas):

```bash
curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
```

## Use case 1: get contacts for accounts the user already has

For a CRM list, a prospect sheet, or a few named businesses.

1. Put each account in `profiles` as a username, `@handle`, profile URL, or numeric account ID.
2. Turn on the contact types needed. Keep `contactRequirement` at `any` so accounts without contacts still return a row.
3. To check email quality, set `includeEmailChecks` to `true` (needs `includeEmails`, charged per checked email).
4. [Run the Actor](#run-the-actor).
5. Match rows to the submitted list by `username` (ignore case) or `accountId`, and report the accounts with no row.

```json
{
  "findBy": "profiles",
  "profiles": ["starbucks", "https://www.instagram.com/bluebottle/"],
  "includePhoneNumbers": true,
  "includeEmails": true,
  "includeEmailChecks": true
}
```

## Use case 2: find local or niche businesses

For a new call or email list, such as coffee shops in New York.

1. Choose the discovery method: `keywords` for words or phrases, `hashtags` for tags.
2. Narrow by place:
   - With `keywords`: `country` matches Instagram's "Account based in" country, and `location` matches a city or area written in the name, biography, business address, or account country. Both work only with `keywords`.
   - With `hashtags`: use `profileLocations`.
3. Narrow by fit as needed: `accountType` (`professional` keeps business and creator accounts), `requiredKeywords`, `excludedKeywords`, `categories`, `minFollowers`, `maxFollowers`.
4. Set `contactRequirement` and turn on the matching switches, so every row is reachable.
5. On a repeat search, put accounts already collected in `excludedProfiles`, so the run does not save and charge them again.
6. [Run the Actor](#run-the-actor).

```json
{
  "findBy": "keywords",
  "keywords": ["coffee shop", "specialty coffee roaster"],
  "country": "United States",
  "location": "New York",
  "accountType": "professional",
  "contactRequirement": "phoneOrWhatsapp",
  "includePhoneNumbers": true,
  "includeWhatsappContacts": true,
  "maxItems": 25
}
```

## Use case 3: turn a competitor or partner account into leads

For prospects who follow an account, or accounts similar to a good customer.

1. Choose `followers` (people who follow the seed account) or `related` (similar accounts Instagram suggests, a short list).
2. Put the seed accounts in `profiles`. Use public accounts for `followers`.
3. Set `maxProfilesPerItem` to cap how many accounts are read per seed, and `maxItems` to cap rows. Filters drop some of the accounts read, so keep `maxProfilesPerItem` larger than the rows wanted from each seed.
4. To keep only prospects, add filters such as `accountType`, `requiredKeywords`, or `minFollowers`, and `contactRequirement` with its switches.
5. [Run the Actor](#run-the-actor). `discoveryTerm` on each row names the seed account.

```json
{
  "findBy": "followers",
  "profiles": ["bluebottle"],
  "accountType": "professional",
  "includeEmails": true,
  "contactRequirement": "email",
  "maxProfilesPerItem": 200,
  "maxItems": 25
}
```

## Use case 4: collect people who engaged with a post or reel

For leads who showed interest, such as commenters on a product launch.

1. Choose `commenters` or `likers`.
2. Put each post or reel URL in `postUrls` as an object with a `url` key.
3. Set `maxProfilesPerItem` and `maxItems`. Instagram shows only a limited list of likers, so tell the user that `likers` may not be complete.
4. Add filters and contact switches as needed.
5. [Run the Actor](#run-the-actor). `discoveryTerm` on each row names the post. The rows describe the people, without their comment text.

```json
{
  "findBy": "commenters",
  "postUrls": [{ "url": "https://www.instagram.com/p/DhVeGJ2ohfv/" }],
  "includeEmails": true,
  "includePhoneNumbers": true,
  "maxProfilesPerItem": 100,
  "maxItems": 25
}
```

## Read the rows

Common fields: `username`, `fullName`, `biography`, `category`, `accountType`, `followersCount`, `externalUrl`, `bioLinks`, `businessLocation`, `accountCountry`, `engagementRate` (a percent), `discoveryTerm`, `position`.

Contacts:

- `phoneNumbers[].number`, `emails[].address`, `whatsappContacts[].number` and `.url`.
- `publications[].category` on each contact says where it was found: `contactDetails` (the profile's contact button), `biography`, `recentCaption`, `businessWebsite`, or `linkedBusiness` (another biography link). `pageUrl` is the page that shows it. A contact from a caption or linked page can belong to someone else, so prefer `contactDetails` and `biography` for outreach.
- `emails[].checks`: `syntaxValid`, `domainAcceptsMail`, `mailboxAccepted`, `domainCatchAll`. A missing key means that check did not finish, not that it failed. `mailboxAccepted` does not prove delivery, and it says little when `domainCatchAll` is `true`.

## Gotchas

- **`SUCCEEDED` can mean zero rows.** Input the Actor cannot use, such as a missing list for the chosen `findBy` or `minFollowers` above `maxFollowers`, ends this way too, with the reason in `data.statusMessage` and the log. Judge a run by its rows.
- **"No matching public Instagram profile was found"**: check the username against the live profile. If the account exists, run it again later. Share parameters on a profile URL are ignored, so editing them changes nothing.
- **"Did not meet the selected filters"** or **"No profiles matched the selected filters"**: relax filters, or turn on the switch that `contactRequirement` needs.
- **Zero or few rows with no warning that explains it**, or a warning that Instagram is limiting requests: Instagram data was likely unavailable for a while. Retry later, with saved usernames in `excludedProfiles`.
- **Empty contact lists are normal.** Many profiles publish no contact, and the row is still charged. Use `contactRequirement` to keep only reachable profiles.
- **Phone numbers are not normalized to one format** and may lack a country code. Check against `accountCountry` or `businessLocation` before dialing.
- **Keyword and hashtag searches are samples.** They find accounts behind posts Instagram shows for the term, not every matching account.
- **Private accounts** have no `recentPosts`, so `postedSince` and `minEngagementRate` drop them.
- **Picture and post image links expire** (`profileImageUrlExpiresAt`, `mediaUrlsExpiresAt`). Download images soon if the user needs them.

## More

- [Input schema](https://apify.com/maximedupre/instagram-b2b-phone-number-scraper/input-schema?fpr=qn4m5w): every input field, including `verifiedOnly`, `websiteOnly`, `postedSince`, per-profile contact limits, and `websitePagesToVisit`.
- [API tab](https://apify.com/maximedupre/instagram-b2b-phone-number-scraper/api?fpr=qn4m5w): other ways to call the Actor.
