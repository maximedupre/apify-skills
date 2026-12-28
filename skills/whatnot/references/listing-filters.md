# Listing filters

These apply to `listings`, `mixedSearch`, and seller profiles found by `productKeywords` or product search links. Leave out whatever the user did not ask for.

| Need | Field and value |
|---|---|
| Sale format | `saleFormats`: `["BUY_IT_NOW"]`, `["LIVESTREAM_AUCTION"]`, or both |
| Price range | `minPrice`, `maxPrice`, in each listing's own currency |
| Order | `listingOrder`: `relevance`, `newest`, `oldest`, `priceLowToHigh`, `priceHighToLow` |
| Only items in a live show | `liveOnly: true` |
| Categories to keep | `categories`: names or slugs |
| Graded or autographed only | `gradedOnly: true`, `autographedOnly: true` |
| Condition | `conditions`: `["..."]` |
| Grading company | `gradingServices`: `["..."]` |
| Item traits | `itemAttributes`: `[{"name": "...", "value": "..."}]`, all must match |
| Seller quality | `minSellerRating`, `premierOnly: true` |
| Seller ships from | `sellerCountries`: two-letter codes such as `US`, `GB` |

`conditions`, `gradingServices`, and `itemAttributes` values must be copied exactly, case and spaces included, from the filter menu of that search or shop on Whatnot, and menus differ between searches. Ask the user for the label they see, or first run without the filter and take values from the `condition`, `gradingService`, or `attributes` fields of the rows. A log warning names a value that the menu does not offer.

Example:

```json
{"resultType": "listings", "findBy": "keywords", "keywords": ["pokemon slab"], "saleFormats": ["BUY_IT_NOW"], "gradedOnly": true, "maxPrice": 200, "listingOrder": "priceLowToHigh", "sellerCountries": ["US"], "maxItems": 25}
```
