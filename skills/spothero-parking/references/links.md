# SpotHero link input

Set `searchMode` to `link`; otherwise `startUrls` is ignored. Each link carries its own times, so `destinations` and the date and time fields are not used. `sortBy`, `maxDistanceFeet`, `includeUnavailable` and both limits still apply.

```json
{
  "searchMode": "link",
  "startUrls": [
    { "url": "https://spothero.com/search?latitude=41.8839288418&longitude=-87.6309569143&starts=2027-01-15T09%3A00&ends=2027-01-15T12%3A00" }
  ],
  "maxItemsPerSearch": 10
}
```

A usable link:

- is a `spothero.com` search, destination page, airport page or city page;
- has `starts` and `ends` as `YYYY-MM-DDTHH:MM`, with the end after the start. Add them to a page link that lacks them, using future times the user wants.

These are also skipped with a log warning while the other links go on: a single facility (`spot-id`), several parking periods, a facility filter and reservation rebooking.
