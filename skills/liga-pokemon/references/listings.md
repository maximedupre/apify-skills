# Rank seller listings

Each listing in `offers` has `priceBrl`, `quantityInStock`, `language`, and `seller` (`name`, `city`, `state`, `rating`, `isVerified`, `hasPhysicalStore`, `averageTimeToShip`, `isOnBreak`). Card listings add `condition`, `finish`, `isGraded`, `gradingCompany`, and `grade`.

Save the dataset items to `items.json`, then list the 10 cheapest listings per item from sellers who are shipping:

```bash
jq 'map({name, collectorNumber, url,
  offers: ([.offers[]? | select(.seller.isOnBreak != true)] | sort_by(.priceBrl) | .[:10])})' items.json
```

- Compare like with like: state the `condition`, `finish`, and grading of each listing, since a damaged or graded copy is priced very differently.
- Prices exclude shipping. Listings carry no purchase link; give the user the item `url`.
- When the command shows no listings for an item, check that item in `items.json`. An empty `offers` there with `listingCount` above 0 means no listing passed the language or condition filter. A non-empty one means every matching seller is on break.

## Filter values

`offerLanguages` takes these exact values: `Inglês` (English), `Português` (Portuguese), `Português / Inglês`, `Japonês` (Japanese), `Espanhol` (Spanish), `Francês` (French), `Alemão` (German), `Italiano` (Italian), `Coreano` (Korean), `Chinês` (Chinese, TW), `Chinês Simplificado`, `Indonésio`, `Polonês`, `Russo`, `Tailandês`.

`offerConditions` takes `M`, `NM`, `SP`, `MP`, `HP`, `D` (mint to damaged) and applies to cards only.
