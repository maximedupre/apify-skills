# Output fields

Each dataset item is one Etsy listing. Fields that Etsy does not show are `null` (or an empty array).

| Field | Meaning |
| --- | --- |
| `listingId`, `title`, `url` | Etsy listing ID, title, and link. |
| `rank` | Place in the search or page results, from 1. `null` for listing links. |
| `searchInput` | The keyword or link that found the listing. |
| `imageUrl`, `videoUrl`, `images[].url`, `images[].altText` | Main image, video, and all images. |
| `price`, `currency` | Current price and its currency code. |
| `originalPrice` | Price before the sale, when on sale. |
| `minPrice`, `maxPrice` | Lowest and highest price across listing options. |
| `shippingCost` | Shipping cost to the region of the chosen marketplace. `0` means free. |
| `shipsFrom` | Two-letter country code the item ships from. |
| `rating`, `reviewCount` | Average listing rating (1 to 5) and number of listing reviews. |
| `badge` | Badge text, such as Popular now. |
| `isSponsored`, `hasFreeShipping`, `isBestseller`, `isStarSeller`, `acceptsReturns`, `inStock` | Flags. `isStarSeller` is about the shop. |
| `quantity`, `deliveryEstimate` | Items available and the delivery estimate as Etsy shows it. |
| `description`, `highlights`, `materials`, `categoryPath` | Full description, highlights, materials, and category path from the top down. |
| `variations[].name`, `variations[].options` | Option names, such as Color, and their choices. |
| `shop.id`, `shop.name`, `shop.url`, `shop.logoUrl` | The shop that sells the listing. |
| `shop.salesCount`, `shop.reviewCount` | Shop sales and shop reviews. |
| `shop.faqs[].question`, `shop.faqs[].answer` | Shop FAQ. |
| `recentReviews[].position`, `.author`, `.rating`, `.date`, `.text` | Buyer reviews, newest first. Present only when `includeReviews` is `true`. |
