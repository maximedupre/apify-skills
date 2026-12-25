# Output Fields Reference

Each dataset item represents one Costco product. Only `name` and `itemNumber` are guaranteed; all other fields appear only when Costco provides them for that product.

## Pricing and promotions

| Field | Type | Description |
| --- | --- | --- |
| `currentPrice` | number | Current selling price in `currency`. May be absent when `isPriceShownOnlyInCart` is `true`. |
| `listPrice` | number | Costco list price for comparing against `currentPrice`. |
| `currency` | string | Currency code (`USD` for `costco.com`, `CAD` for `costco.ca`). |
| `priceRange` | object | `{ lowestPrice, highestPrice }` for multi-price products. |
| `unitPrice` | object | `{ amount, unit }` (e.g., `each`, `ounce`, `kilogram`). |
| `isPriceShownOnlyInCart` | boolean | `true` when Costco hides the price until added to cart. |
| `promotions` | array | Active offers: `[{ text, details, startDate, endDate }]` (UTC timestamps). |

## Availability and buying rules

| Field | Type | Description |
| --- | --- | --- |
| `isInStock` | boolean | `true` when in stock, `false` when out of stock (at the store's fixed warehouse). |
| `isBuyable` | boolean | Whether Costco marks the item as buyable. |
| `isOnBackorder` | boolean | Whether the item is on backorder. |
| `isMemberOnly` | boolean | Whether Costco restricts the item to members. |
| `isFsaEligible` | boolean | Whether the item is FSA-eligible. |
| `isSoldByVariableWeight` | boolean | Whether the item is sold by variable weight. |
| `fulfillmentPrograms` | array of strings | Eligible delivery, shipping, and warehouse programs (e.g., `2DayDelivery`, `ShipIt`, `InWarehouse`). |
| `orderQuantityLimits` | object | `{ minimum, maximum }` orderable quantities. |

## Product details and media

| Field | Type | Description |
| --- | --- | --- |
| `name` | string | Product title on Costco. |
| `itemNumber` | string | Costco item number. |
| `brand` | string | Brand name. |
| `description` | string | Product description text. |
| `marketingStatement` | string | Short marketing callout (e.g., `$8 OFF`). |
| `featureHighlights` | array of strings | Bullet-point feature highlights. |
| `attributes` | array | Named specifications: `[{ name, values }]`. |
| `badges` | array of strings | Product labels such as online-only tags. |
| `imageUrl` | string | Main product image URL. |
| `additionalImageUrls` | array of strings | Additional product image URLs. |
| `listedDate` | string | Date Costco listed the product online. |
| `averageRating` | number | Average customer rating. |
| `reviewCount` | integer | Total customer review count. |

## Catalog and search context

| Field | Type | Description |
| --- | --- | --- |
| `productUrl` | string | Product page URL on `costco.com` or `costco.ca`. |
| `categoryPaths` | array of arrays | Category hierarchies from broadest to most specific. |
| `productGroupId` | string | Costco product group ID (shared by child items of a group). |
| `itemClass` | string | Costco item class (e.g., `Standard`). |
| `departmentCode` | string | Costco department code. |
| `merchandiseCategoryCode` | string | Costco merchandise category code. |
| `manufacturerSkus` | array of strings | Manufacturer SKU codes, when published. |
| `merchandisingKeywords` | array of strings | Merchandising tags attached by Costco. |
| `keyword` | string | Search term that matched the product (`keyword` mode only). |
| `searchPosition` | integer | 1-based rank in Costco search results (`keyword` mode only). |
