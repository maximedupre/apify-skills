# Contact search details

## Working input

This example requests all three Linktree contact card types and a bounded search of linked websites. Enable only the options needed for the task.

```json
{
  "resultType": "bioLinkProfiles",
  "findBy": "urls",
  "profileUrls": [{"url": "https://linktr.ee/FlashMe.LW"}],
  "includeContactCardPhones": true,
  "maxContactCardPhones": 3,
  "includeContactCardEmails": true,
  "maxContactCardEmails": 3,
  "includeContactCardLocations": true,
  "maxContactCardLocations": 3,
  "includeWebsiteEmails": true,
  "maxWebsiteEmails": 5,
  "websitePageLimit": 3,
  "maxItems": 1
}
```

## Select sources and limits

- Linktree contact cards: `includeContactCardPhones`, `includeContactCardEmails`, and `includeContactCardLocations` default to false. Their matching `maxContactCardPhones`, `maxContactCardEmails`, and `maxContactCardLocations` limits default to 10 per profile; zero means all available card values. These switches apply only to Linktree.
- Linked websites: `includeWebsiteEmails` defaults to false. The search starts from bio-link outbound links or a TikTok profile's `bioLinkUrl`. `maxWebsiteEmails` defaults to 10 per profile; zero means all found within the page limit. `websitePageLimit` defaults to 10 and must be at least 1 per linked website search.
- Website search starts at the linked page and follows same-host links, nearer pages first. It reads initial page text and email links. Content that needs scripts, scrolling, clicks, or other browser actions may be missed. More pages do not guarantee more emails.

## Interpret results

Emails are objects with `address` and, when available, `sourceUrl`. Phone numbers are strings in `phones`; locations are strings in the singular field `location`. Different location strings can describe the same place. Linktree contact card names can appear in `contactCardNames` without enabling these options.

Main profile contact details can appear with contact switches off. Extra card and website results are merged into the profile row, so preserve source pages rather than assuming every email came from a card. An address on a shared website may belong to another party; the Actor does not verify ownership or deliverability.

Optional saved contact values add charges to the profile charge. An enabled option that finds no values has no contact event charge. Main profile contacts and contact card names have no separate contact charge. Use the [pricing tab](https://apify.com/maximedupre/biolink/pricing?fpr=qn4m5w) for current rates.
