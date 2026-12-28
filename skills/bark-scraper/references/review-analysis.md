# Review analysis

Reviews are embedded in each provider's `reviews` array. Use this procedure after retrieving `results.json` for a customer-feedback analysis.

1. Keep `providerName` and `profileUrl` with every review so findings remain attributable.
2. Read `reviews[].text`, `rating`, `date`, `author`, `platform`, and `reply.text` when present. `platform` is the origin named on the review; null leaves that origin unknown. Owner replies are separate evidence from customer feedback.
3. Compare the number of embedded reviews with the provider's `reviewCount`. The count can exceed the reviews available on the public profile page, so describe the analysis as a sample of available reviews.
4. Group recurring feedback by service quality, communication, or other themes actually present in the text. Preserve the raw date when its format cannot be interpreted reliably, and distinguish missing ratings from low ratings.
5. Report themes with supporting excerpts and provider links, plus the number of reviews analyzed. Treat missing reviews as missing evidence.

For a flat JSON export, run this command in the directory containing the fetched results:

```bash
jq '[.[] | {providerName, profileUrl} as $provider
  | .reviews[]? | $provider + .]' results.json > review-rows.json
```

This keeps each review's fields and provider identity without changing the original provider dataset.
