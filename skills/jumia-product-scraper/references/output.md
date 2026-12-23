# Output fields

One item per product. Every item has `name`, `url`, `price`, and `currency`; every other field appears only when it has a value, so treat a missing field as unknown.

## Product

- `price`: current price. For a product with options it can be the lowest option price.
- `previousPrice`: price before the discount.
- `sku`, `brand`, `categories` (broad to narrow).
- `rating` (0 to 5), `ratingCount`.
- `isInStock`, `stockNote` (for example units left).
- `variations[]`: `name`, `sku`, `price`, `previousPrice`, `isAvailable`, `stockNote`. Present for products with more than one option.
- `isOfficialStore`, `isJumiaExpress`, `promotionLabels[]`, `coupons[]`.
- `imageUrls[]` (main image first), `description`, `keyFeatures[]`, `specifications[]` (`name`, `value`).

## Seller and delivery

- `seller`: `id`, `name`, `scorePercent`, `followerCount`, `performanceRatings[]` (`label`, `value`).
- `returnWindowDays`.
- `delivery`: `location`, `methods[]` (`method`, `feeText`, `estimatedDate`). Fees and dates hold only for that `location`, the store's default, so do not quote them for the user's address.

## Search context

- `keyword`: the keyword that found the product. Keyword runs only.
- `position` (starts at 1), `listingTotalResults`: place in the search or list and the total Jumia reports for it. Absent for product links.

## Reviews

`reviews[]`, newest first: `rating`, `title`, `text`, `reviewerName`, `date` (`YYYY-MM-DD`), `isVerifiedPurchase`.

## Monitoring

- `changes[]`: which `monitorFor` choices the product matched.
- `earlierPrice`, `earlierPreviousPrice`: values seen before a price change.
- `observedAt`: when the product was checked.
