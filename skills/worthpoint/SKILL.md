---
name: worthpoint
description: "Searches WorthPoint's catalog of sold antiques and collectibles through an Apify Actor, returning titles, item links, sold dates, marketplaces or auction houses, categories, descriptions, and photo files, but no prices. Use when the user wants WorthPoint data, sold comps for a piece, help identifying an antique or collectible or its maker's mark from past sales and photos, or a dataset of a category such as Glass, Jewelry, or Toys."
---

# WorthPoint sold-item research

Runs the [WorthPoint Actor](https://apify.com/maximedupre/worthpoint?fpr=qn4m5w) on Apify. It needs `APIFY_TOKEN` in the environment, and each run costs money.

**The output has no price field.** `highestPrice` and `lowestPrice` change the order of results only. When the user asks what something is worth, say that this data shows what sold, when, and where, and give the item links so the user can look further. State no price or value from it.

## Run the Actor

1. Write the input from the use case below to `input.json`. All fields are on the [input schema tab](https://apify.com/maximedupre/worthpoint/input-schema?fpr=qn4m5w).
2. Start the run. `maxTotalChargeUsd` caps the spend, and a cap that is too low saves fewer items or photos than asked. Replace `<cap>` with at least: run start charge + `maxItems` × item charge + the number of photo files you expect × photo file charge, using the user's tier on the [pricing tab](https://apify.com/maximedupre/worthpoint/pricing?fpr=qn4m5w). If the user's budget is lower, lower `maxItems` or the photo limit to fit.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~worthpoint/runs?maxTotalChargeUsd=<cap>" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     --data @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId`.
3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the items. Do this for every terminal status, because a run that stopped early keeps the items it saved.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. Read the run log for warnings. `SUCCEEDED` alone does not prove that every search ran.

   ```bash
   curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

The run is done when you have the items and have told the user about each skipped or incomplete search. If there are fewer items than `maxItems`, check the log for the spending limit before you treat the set as all there is.

For other ways to call the Actor, see the [API tab](https://apify.com/maximedupre/worthpoint/api?fpr=qn4m5w).

## Choose how to find items

| `findBy` | Required | Also applies |
| --- | --- | --- |
| `keyword` (default) | `keywords`: one search per string | `categories`, `location`, `sortOrder` |
| `category` | `categories` | `location`, `sortOrder` |
| `searchLink` | `searchLinks` | no `categories`, `location`, or `sortOrder`: each link keeps its own filters and order |

`maxItems` and the photo fields apply to all three.

Use `searchLink` when the user already has a WorthPoint search set up:

```json
{
  "findBy": "searchLink",
  "searchLinks": [{ "url": "https://www.worthpoint.com/inventory/search?query=meissen" }],
  "maxItems": 50
}
```

- `location`: `worldwide` (default), `unitedStates`, `unitedKingdom`.
- `sortOrder`: `bestMatch` (default), `newestSold`, `oldestSold`, `highestPrice`, `lowestPrice`.
- `categories`, spelled exactly: `Advertising`, `Alcohol & Smoking`, `Antiquities`, `Books, Paper & Magazines`, `Ceramics`, `Coins & Currency`, `Entertainment`, `Ethnic, Folk & Native American Art`, `Fine Art`, `Firearms and Accessories`, `Fraternal, Political, Organizations`, `Furniture & Furnishings`, `Glass`, `Jewelry`, `Metals`, `Militaria & Weapons`, `Natural History`, `Sports`, `Stamps`, `Textiles, Clothing & Accessories`, `Tools`, `Toys, Dolls, Games & Puzzles`, `Transportation and Vehicles`, `Uncategorized`.

## Find sold comps for a piece

For "has one like mine sold, when, and where?"

1. Build one to three keywords from what identifies the piece: maker, pattern or model, object type.
2. Run:

   ```json
   {
     "findBy": "keyword",
     "keywords": ["Meissen porcelain figural lamp"],
     "sortOrder": "newestSold",
     "maxItems": 30
   }
   ```

3. Drop items whose `title` or `description` shows a different object. If few or none remain, remove the most specific word and run again.
4. Report each match with `title`, `soldDate`, `marketplace`, and `url`.

## Identify a piece from photos and descriptions

For "what is this, who made it, is this mark right?"

1. Search for what is visible: object type, material, motif, any text of a mark. Keep `bestMatch`, and add `categories` when the type is clear.
2. Run with photo files on:

   ```json
   {
     "findBy": "keyword",
     "keywords": ["blue crossed swords mark figurine"],
     "categories": ["Ceramics"],
     "includePhotoFiles": true,
     "maxPhotoFilesPerItem": 3,
     "maxItems": 15
   }
   ```

   Keep both limits small to control the cost. Marks are often on a later photo, so you may need a higher `maxPhotoFilesPerItem` (`0` saves all). A run cannot target chosen items: a repeat run applies the limit to every item it saves and charges again for those items and photos. Narrow the keywords and lower `maxItems` before such a run.
3. Download each `photos[].fileUrl` (a JPEG, no token needed) and compare it with the user's piece. Save the files you need to keep, because run storage is temporary.
4. Present the closest candidates with their `url` and the features that match and differ. Call it a likely identification, not an authentication.

## Build a category dataset

For "what has been selling in this category?": counts by marketplace, recurring makers or subjects, a reference catalog.

1. Pick the categories. Add `keywords` with `findBy: "keyword"` to narrow to a subject.
2. Run:

   ```json
   {
     "findBy": "category",
     "categories": ["Glass"],
     "sortOrder": "newestSold",
     "maxItems": 500
   }
   ```

3. Filter and group the items yourself. There is no date range input, so filter on `soldDate`.
4. Report the number of items and the range of `soldDate` they cover, and call it a sample, not the whole market.

## Gotchas

- **Invalid input fails in one of two ways.** A value that breaks the input schema, such as an unlisted category or a negative `maxItems`, makes the start call return an error and creates no run: fix the input and start again. Input that passes the schema but gives nothing to search (no keywords, no category to browse, or no WorthPoint search link) ends `SUCCEEDED` with no items and the reason in `data.statusMessage`. Read it before you report "no results".
- **A search can be skipped.** The log warns when WorthPoint did not apply the chosen `location` or `sortOrder`. Tell the user, or run again with the default for that field.
- **Set `maxItems`.** It covers the whole run, not each search, and leaving it out or `0` gets all available items. Searches share it unevenly, so give each keyword its own run when each needs a quota.
- **One search reaches at most 1,000 results.** Each keyword, category, or link is a search, and a keyword with several categories is one search per category. Narrower searches reach more items.
- **Items are unique within a run.** An item that matches several searches is saved once, with `foundBy` and `rank` from the search that saved it. Across runs, deduplicate on `url`.
- **Optional fields are left out**, not empty: `soldDate`, `marketplace`, `category`, `description`, and `photos`.
