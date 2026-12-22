---
name: uneed-scraper
description: "Collects public product data from Uneed (uneed.best) with the Apify Actor maximedupre/uneed-scraper: launches, votes, categories, tags, alternatives, pricing, makers, website emails, reviews, upvoters, and for-sale details. Use when the user asks to scrape or monitor Uneed, track Uneed launches, research competitors or startups listed on Uneed, build a maker outreach list, or analyze a Uneed product's engagement."
---

# Uneed Scraper

Run the [Uneed Scraper](https://apify.com/maximedupre/uneed-scraper?fpr=qn4m5w) Actor to get one dataset row per public Uneed product. It needs `APIFY_TOKEN` in the environment, plus `curl` and `jq`. It needs no Uneed account.

## Run the Actor

Every use case below writes `input.json`, then runs this script. In a discovery input (any `target` except `productPages`), `maxNbItemsToScrape: 0` means no limit.

```bash
set -euo pipefail
AUTH="Authorization: Bearer $APIFY_TOKEN"

RUN=$(curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~uneed-scraper/runs" \
  -H "$AUTH" -H "Content-Type: application/json" -d @input.json)
RUN_ID=$(jq -er .data.id <<<"$RUN") || { echo "$RUN" >&2; exit 1; }
echo "RUN_ID=$RUN_ID"

while :; do
  RUN=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID?waitForFinish=60" -H "$AUTH")
  STATUS=$(jq -er .data.status <<<"$RUN") || { echo "$RUN" >&2; exit 1; }
  case $STATUS in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;; esac
  sleep 5
done

jq '.data | {id, status, statusMessage, defaultDatasetId}' <<<"$RUN"
curl -sS "https://api.apify.com/v2/datasets/$(jq -r .data.defaultDatasetId <<<"$RUN")/items?format=json" \
  -H "$AUTH" -o items.json
jq length items.json
curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID/log" -H "$AUTH" | grep -E '⚠️|⛔' || true
```

If your shell call has a time limit, start the run once, keep `RUN_ID`, and repeat only the status request until the status is terminal. Starting the script again starts a second paid run.

Report to the user the row count, `statusMessage`, and every warning line, because a `SUCCEEDED` run can be incomplete, or empty from a bad input. Check them before saying Uneed has no products.

Rows are large. To answer a narrow question, read selected keys with `jq` instead of loading `items.json` whole.

## Cost

A run charges for its start, for each saved product, and once more for each saved product that has website emails. See the [pricing tab](https://apify.com/maximedupre/uneed-scraper/pricing?fpr=qn4m5w) for current prices. To cap spending, add `?maxTotalChargeUsd=<amount>` to the start URL. The run stops at the cap and keeps the saved rows.

## Track the current launch

For "what launched on Uneed", daily or recurring launch monitoring, and vote rankings.

1. Write the input for the whole latest daily ladder (dated in Los Angeles time).

   ```json
   { "target": "currentLaunch", "maxNbItemsToScrape": 0 }
   ```

2. Run the Actor.
3. Rank by votes yourself, because rows are saved in the order they finish, and a positive limit does not pick the top products:

   ```bash
   jq 'sort_by(-(.voteCount // 0)) | map({name, tagline, voteCount, clickCount, launchDate, websiteUrl, sourceUrl})' items.json
   ```

4. To track changes over time, save each result with its date and compare by `slug`.

## Map a market or find competitors

For "which tools are in this niche", "alternatives to X", pricing comparisons, and finding products for sale.

1. Pick one `target` and its URL list. URLs must start with `https://www.uneed.best/`.

   | Question | `target` | URL field | URL path |
   | --- | --- | --- | --- |
   | A category | `categoryPages` | `categoryUrls` | `/categories/<name>` or `/best-products-by-category/<name>` |
   | A tag | `tagPages` | `tagUrls` | `/tags/<name>` or `/best-products-by-tag/<name>` |
   | Alternatives to a product | `alternativesPages` | `alternativesUrls` | `/alternatives/<name>` |
   | All of Uneed | `fullCatalog` | none | none |

2. Write the input, starting with a small limit to check that the target is the right one:

   ```json
   {
     "target": "alternativesPages",
     "alternativesUrls": [{ "url": "https://www.uneed.best/alternatives/zapier" }],
     "maxNbItemsToScrape": 20
   }
   ```

   The other two URL lists have the same shape, for example `"categoryUrls": [{ "url": "https://www.uneed.best/categories/marketing" }]` or `"tagUrls": [{ "url": "https://www.uneed.best/tags/ai" }]`.

3. Run the Actor. Once the sample looks right, run again with `maxNbItemsToScrape` at `0`.
4. Compare the rows:

   ```bash
   jq 'map({name, tagline, category: .category.name, tags: [.tags[].name], pricing, startingPrice: .startingPrice.amount, rating, voteCount, domainRating, websiteUrl})' items.json
   ```

5. For acquisition research, keep the products for sale. The Actor has no for-sale input, so filter after the run, which does not lower the cost:

   ```bash
   jq 'map(select(.isOnSale) | {name, sourceUrl, business})' items.json
   ```

   `business` holds what the maker disclosed (asking price, revenue, profit, team size, technologies). The user contacts the maker of a product for sale by signing in on the `sourceUrl` page.

## Build a maker outreach list

For lead generation, partnerships, and contacting makers.

1. Take any discovery input from the two sections above and turn on website emails, which are off by default:

   ```json
   {
     "target": "categoryPages",
     "categoryUrls": [{ "url": "https://www.uneed.best/categories/marketing" }],
     "maxNbItemsToScrape": 25,
     "includeWebsiteEmails": true,
     "maxWebsiteEmailsPerProduct": 5,
     "maxWebsitePagesPerProduct": 10
   }
   ```

2. Run the Actor. The email search visits product websites, so it takes longer.
3. Flatten to one lead per product, keeping products without an email when another contact path exists:

   ```bash
   jq 'map({name, websiteUrl, emails: .websiteEmails, makers: [.contacts[] | {name, profileUrl, links}], social: (.socialLinks | with_entries(select(.value)))})' items.json
   ```

Emails come from the product website's HTML, so an empty `websiteEmails` means none was found, not that none exists. Raise `maxWebsitePagesPerProduct` to search further. `maxWebsiteEmailsPerProduct: 0` keeps every email found.

## Research specific products and their audience

For due diligence on named products, launch feedback, and who upvoted or commented.

1. Put each product page URL (`https://www.uneed.best/tool/<slug>`) in `startUrls`:

   ```json
   {
     "target": "productPages",
     "startUrls": [{ "url": "https://www.uneed.best/tool/nextbigproduct" }]
   }
   ```

2. Run the Actor. Every submitted product is processed, so `maxNbItemsToScrape` has no effect here.
3. Read the engagement data:

   ```bash
   jq 'map({name, rating, ratingCount, voteCount, reviews, upvoters: (.upvoters | length), audience: [.profiles[] | {name, followerCount, links}], makerPosts, uneedReview, featuredGuides})' items.json
   ```

`reviews` holds both reviews and launch comments. A review can lack `text`. `profiles` covers makers, reviewers, and upvoters.

## Gotchas

- Each run takes one `target`. URL lists of other targets are ignored, so use one run per target.
- Discovery leaves out promoted listings (`isPromoted`). Set `"shouldIncludePromotedListings": true` when the user wants everything shown on Uneed.
- `maxNbItemsToScrape` is one limit for the whole run, so the first URL can use it all. Run URLs separately for an even sample.
- A large run, above all `fullCatalog`, can end as `TIMED-OUT` with only part of the results. Add `?timeout=<seconds>` to the start URL (join it to other parameters with `&`).
- Unpublished facts are `null` or `[]`. Report them as unknown.

For every input field, see the [input schema](https://apify.com/maximedupre/uneed-scraper/input-schema?fpr=qn4m5w). For other API options, see the [API tab](https://apify.com/maximedupre/uneed-scraper/api?fpr=qn4m5w).
