---
name: tiktok-email-finder
description: "Finds public emails, phone numbers, social links, and audience stats of TikTok creators by running an Apify Actor. Use when the user wants TikTok creator or influencer emails for a niche, keyword, or hashtag; contact details for known TikTok usernames or links; creators similar to given accounts; leads from the followers or followed accounts of a TikTok account; only new creators since an earlier search; or follower, median view, and engagement numbers to vet TikTok creators."
metadata:
  actor: "maximedupre/tiktok-email-finder"
---

# TikTok Email Finder

Runs the [TikTok Email Finder Actor](https://apify.com/maximedupre/tiktok-email-finder?fpr=qn4m5w) on Apify. Each result row is one TikTok creator with contacts, profile data, and recent video stats. It needs no TikTok login.

Pick the use case that fits the request, write its input, then follow [Run the Actor](#run-the-actor).

| The user has | Use case |
| --- | --- |
| A niche, topic, or hashtag | [Build an outreach list for a niche](#build-an-outreach-list-for-a-niche) |
| Usernames or TikTok links, and wants contacts | [Get contacts for known accounts](#get-contacts-for-known-accounts) |
| Creators that already work well | [Find similar creators](#find-similar-creators) |
| A competitor, brand, or community account | [Find leads around an account](#find-leads-around-an-account) |
| An earlier search to repeat | [Get only new creators](#get-only-new-creators) |
| Candidate creators to compare | [Vet creators before a deal](#vet-creators-before-a-deal) |

## Run the Actor

The environment variable `APIFY_TOKEN` must hold an Apify API token. If it is missing, ask the user to set it, and keep its value out of your output.

1. Save the input as `input.json` and start the run. `maxTotalChargeUsd` is the most the run may cost; set it to fit the user's budget. `timeout` is the run time limit in seconds. Without it, the run stops after 300 seconds, which is too short for long account lists, website visits, and searches where filters remove most creators.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~tiktok-email-finder/runs?timeout=3600&maxTotalChargeUsd=2" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response. An `error` object in place of `data` means that no run started: fix what its message names.

2. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. Each call waits up to 30 seconds for the run to end, so repeat it without a sleep.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=30" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

3. Fetch the rows, whatever the final status is, because rows saved before a run stopped stay in the dataset.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o creators.json
   ```

4. Read the run log after every run, also when the status is `SUCCEEDED`. Only the log tells which values were skipped and whether contact details are missing because a page could not be read.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. Act on the final status and on what the log says:
   - `FAILED` with "could not be read right now": TikTok did not answer, which is temporary. Run the same input once more after a few minutes. If it fails again, tell the user that the data could not be read. This does not show that the account is missing or has no email.
   - A sign from [Continue a partial result](#continue-a-partial-result): follow that section.
   - "Some contact details of ... could not be read": follow [Confirm empty contact lists](#confirm-empty-contact-lists).
   - "No result for": the reason is final for that value. Correct the value or report it.
   - "does not match the selected options": a filter removed the creator.

### Continue a partial result

The rows are only part of the result when you see one of these signs. The status can still be `SUCCEEDED`.

| Sign | Change before the next run |
| --- | --- |
| Status `TIMED-OUT` | Raise `timeout` |
| Status `ABORTED` | None, but someone stopped the run, so ask the user before you start another |
| Status `FAILED` without "could not be read right now" in the log | None |
| Log: "Stopping now. Your spending limit", and creators are still missing | Raise `maxTotalChargeUsd` if the user's budget allows it. Otherwise stop and report the partial result. |
| Log: "TikTok did not answer after several tries", "could not be read in full after several tries", or "could not be saved in full" | None |
| Log: "left out, because" a page could not be read and the selected options could not be checked | None. If the sign returns, remove the contact filter or report how many creators were left out. |

A run that ended as `TIMED-OUT`, `ABORTED`, or `FAILED` can stop before it writes its closing log messages, so a log with none of these signs does not show that everything was read.

1. Build the next input so that creators you already have are not charged again:
   - `profiles`: keep only the accounts that have no row and no final reason in the log. After an early stop, the log says nothing about accounts that the run did not reach.
   - Any other `target`: keep the same input, add `onlyNewCreators: true`, and lower `maxItems` to the number still missing.
2. Run it and combine the rows of both runs, with one row for each `userId`.
3. Check the new run for the signs again. If a sign with the change "None" returns after its retry, tell the user what is missing instead of running a third time.

After a stop at the cost limit, the last saved row can lack contacts from outside TikTok, because the limit did not cover their charge.

### Confirm empty contact lists

An empty `emails` list means "no public email found" only when that creator's contacts were read. The log tells:

- `profiles`: the message "Some contact details of "<username>" could not be read" names the creator and what was not read. Run that account again. If the message returns, report those contacts as not read.
- Any other `target`: the message comes only at the end of the run and gives only a number of creators. Every empty list is therefore unconfirmed when the message is present, and also when the run ended as `TIMED-OUT`, `ABORTED`, or `FAILED`. Look up the creators with an empty list that matters to the user, with `"target": "profiles"`, their usernames, and the same contact options. Then use the `profiles` rule above.

In all other cases the empty lists are confirmed, for the contact sources that were turned on.

## Choose the contacts and filters

These options work in every use case. The [input schema tab](https://apify.com/maximedupre/tiktok-email-finder/input-schema?fpr=qn4m5w) lists every input field.

**More contacts.** Emails in the TikTok bio and behind the profile's Email button are always included. Turn on an option below only when the user needs it, because each makes the run slower and can add a charge per creator:

- `includeEmailsOutsideTikTok`: emails from the website that the profile links to. If there is still no email, also the creator's linked YouTube channel and Instagram bio.
- `includeLinkedPagePhones` and `includeLinkedPageSocialLinks`: phone numbers and social links from that website.
- `includeEmailDomainCheck`: adds `domainHealth` to emails, which tells whether the domain can receive mail.

**Filters.** The most useful ones:

- `emailRequirement`: `"email"` keeps only creators with an email. `"checkedEmail"` keeps only those with a `healthy` email domain and needs `includeEmailDomainCheck: true`.
- `minimumFollowers`, `maximumFollowers`, `minimumMedianViews`: audience size and recent reach.
- `languages`: TikTok language codes such as `"en"`.
- `countries`: uppercase two-letter codes such as `"US"`. This matches only countries that creators show in their profile, and many show none. Add `includeUnknownCountry: true` to keep those too.

**Cost.** A run has a start charge, one charge for each saved creator with an email, and one for each extra contact type found for a creator. Creators with no email have no email charge. Get current prices from the [pricing tab](https://apify.com/maximedupre/tiktok-email-finder/pricing?fpr=qn4m5w).

## Read the rows

```json
{
  "username": "kelleyautoplexsa",
  "profileUrl": "https://www.tiktok.com/@kelleyautoplexsa",
  "followerCount": 84377,
  "recentMedianViews": 18800,
  "recentEngagementRate": 7.12,
  "websiteUrl": "https://www.kelleyautoplex.com/",
  "emails": [
    {
      "address": "sales@kelleyautoplex.com",
      "sourceUrl": "https://www.kelleyautoplex.com/",
      "sourceType": "linked_page",
      "domainHealth": "healthy",
      "isRoleAddress": true,
      "isFreeMailbox": false,
      "isThrowaway": false
    }
  ],
  "phoneNumbers": [
    {
      "number": "210-251-3644",
      "sourceUrl": "https://www.tiktok.com/@kelleyautoplexsa",
      "sourceType": "tiktok_bio"
    }
  ],
  "socialLinks": [],
  "matchedAccount": "kelleyautoplexsa"
}
```

This row is shortened. `matchedKeyword`, `matchedHashtag`, or `matchedAccount` holds the input value that led to the creator. A field is left out when TikTok does not show the data, so report it as unknown, not as zero or false.

## Build an outreach list for a niche

1. Turn the niche into 2 to 5 specific keywords, such as `"vegan recipes"` and `"plant based meals"`. Each keyword is a separate search that TikTok ends on its own, so several give more creators than one.
2. Set `maxItems` to the number of creators the user wants, and `emailRequirement` to `"email"` so that each one has an email.
3. Add audience, language, or country filters only if the user named them.

   ```json
   {
     "target": "keyword",
     "keywords": ["vegan recipes", "plant based meals"],
     "emailRequirement": "email",
     "minimumFollowers": 5000,
     "languages": ["en"],
     "maxItems": 25
   }
   ```

   For creators who post under a hashtag, use `"target": "hashtag"` with `"hashtags": ["veganrecipes"]` in place of `keywords`.
4. Run the Actor. If the result is complete but has too few rows, add keywords, set `includeRelatedTopics: true` (keyword search only), set `includeEmailsOutsideTikTok: true`, or loosen a filter.
5. Drop emails with `isThrowaway: true`. Give the user the username, profile URL, email, email source, follower count, and median views of each creator.

## Get contacts for known accounts

1. Put every account in `profileTargets`. Each value can be a username, @handle, profile link, video link (meaning the creator who posted it), short link, or creator ID written as `id:107955`.
2. Leave out `maxItems` and the filters, so that every account TikTok shows gets a row.

   ```json
   {
     "target": "profiles",
     "profileTargets": ["kelleyautoplexsa", "https://www.tiktok.com/@duolingo"],
     "includeEmailsOutsideTikTok": true
   }
   ```

3. Run the Actor and join the rows to the user's list on `matchedAccount`, which is the value exactly as entered. Two values for the same creator give one row.
4. Account for every value: contacts found, no public contact, contacts not read, or no row. For no row, give the reason from the log, or say that another value gave the same creator.
5. Offer to store `userId` with each creator. It stays the same when the username changes, and `id:<userId>` finds the creator again.

## Find similar creators

Finds creators who use the same hashtags as the latest videos of the accounts you enter.

1. Choose 1 to 5 accounts that post about one clear topic. Accounts that use mostly broad hashtags such as #fyp give weak matches.
2. Set the follower range near that of the accounts, so that the results are comparable.

   ```json
   {
     "target": "similar",
     "profileTargets": ["kelleyautoplexsa"],
     "emailRequirement": "email",
     "minimumFollowers": 10000,
     "maximumFollowers": 250000,
     "maxItems": 25
   }
   ```

3. Run the Actor. If the log says that an account shows no hashtags, use another account or [search by keyword](#build-an-outreach-list-for-a-niche).
4. Compare `bio` and `recentHashtags` with the topic, and leave out creators who do not fit. A shared hashtag alone does not prove a fit.

## Find leads around an account

1. Choose `target` from what the user wants:
   - `following`: accounts that a brand or creator follows. Good for finding creators a competitor may work with.
   - `followers`: the audience of an account. Good for finding businesses or creators interested in a brand.
   - `followersOfFollowers`: a wider audience, when `followers` gives too few leads.
2. Use filters, because most followers are ordinary users with no public contact.

   ```json
   {
     "target": "following",
     "profileTargets": ["gymshark"],
     "emailRequirement": "email",
     "minimumFollowers": 10000,
     "maxItems": 50
   }
   ```

3. Run the Actor. If the log says that an account "is private or hides this list", no list is available for it: use another account or [find similar creators](#find-similar-creators).
4. Describe the results as accounts that follow, or are followed by, the account. A follow does not prove a paid partnership. TikTok shows only the newest followers, from about 50 to about 10,000 for each account, so do not call a follower list complete.

## Get only new creators

1. Take the input of the earlier search. Keep `target` and the list of keywords, hashtags, or accounts exactly the same, because they identify the search. Filters and `maxItems` can change.
2. Add `onlyNewCreators: true`.

   ```json
   {
     "target": "keyword",
     "keywords": ["vegan recipes", "plant based meals"],
     "emailRequirement": "email",
     "onlyNewCreators": true,
     "maxItems": 25
   }
   ```

3. Run the Actor with a token of the same Apify account, because the list of returned creators is stored in that account.
4. If the result is complete but has few or no rows, the search has no more new matches. Suggest new keywords or hashtags. A changed list starts a new search, so remove creators the user already has by comparing `userId`.

## Vet creators before a deal

1. List the candidates in `profileTargets`. Add no filters, so that weak candidates stay visible in the comparison.

   ```json
   {
     "target": "profiles",
     "profileTargets": ["duolingo", "gymshark"]
   }
   ```

2. Run the Actor and compare these fields. The `recent...` fields, `latestVideoAt`, `hasCommercialLabel`, and `hasSponsoredCaption` come from up to 15 of the latest videos. The others are profile data.
   - `recentMedianViews` against `followerCount`: the reach a new video usually gets.
   - `recentEngagementRate`: likes, comments, and shares divided by views, as a percentage. `5` means 5%.
   - `recentPostCount` (sampled videos from the last 30 days, so at most about 15) and `latestVideoAt`: whether the creator is active.
   - `hasCommercialLabel` and `hasSponsoredCaption`: signs of recent brand deals. `false` does not rule out older deals.
   - `recentHashtags`: topic fit.
   - `language` (the account's language setting) and `countries` (countries shown in the profile): market fit.
3. Check that every candidate has a row, and name each one that is missing with the reason.
4. Give the user a table sorted by the measure they care about, with a short reason for each recommendation. Mark private accounts (`isPrivate: true`) as not comparable, because they have no recent video data.

## Gotchas

- Without `maxItems`, or with `0`, the run looks for every available creator until it reaches its time or cost limit. Set it for every `target` except `profiles` to control time and cost.
- `maxItems` counts saved rows, including creators with no email unless `emailRequirement` removes them.
- Invalid option combinations can end as `SUCCEEDED` with zero rows. Read `data.statusMessage` of the run and the log before you conclude that nothing matched. An example is a `minimumFollowers` above `maximumFollowers`.
- Only the list that belongs to `target` is used. `keywords` does nothing when `target` is `"profiles"`.
- `domainHealth: "healthy"` is about the domain. It does not prove that the mailbox exists.
- The Actor returns only contacts that creators publish. Leave an empty list empty, and never fill it with a guessed address.
