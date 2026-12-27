# Output fields reference

Each dataset item represents one public Xing company profile. Optional fields are `null` or `[]` when Xing does not show them.

## Identity and profile text

| Field | Type | Notes |
| --- | --- | --- |
| `sourceUrl` | `string` | Public Xing company page URL. |
| `originalInput` | `string` | Submitted URL, slug, or name that matched. |
| `slug` | `string` | Xing page slug. |
| `companyId` | `string \| null` | Stable Xing company identifier. |
| `entityPageId` | `string \| null` | Stable Xing entity page identifier. |
| `companyName` | `string` | Public company name. |
| `slogan` | `string \| null` | Public company slogan. |
| `headline` | `string \| null` | Short public profile headline. |
| `summary` | `string \| null` | Short company summary, separate from `description`. |
| `description` | `string \| null` | Full public About text when shown by Xing. |
| `websiteUrl` | `string \| null` | Company website URL from the Xing page. |
| `logoUrl` | `string \| null` | Company logo image URL. |
| `coverImageUrl` | `string \| null` | Company cover image URL. |

## Firmographics, locations, and legal

| Field | Type | Notes |
| --- | --- | --- |
| `followersCount` | `integer \| null` | Public Xing follower count. |
| `employeesOnXing` | `integer \| null` | Unfiltered total employees linked on Xing. |
| `companySizeMin` | `integer \| null` | Lower bound of Xing company size range. |
| `companySizeMax` | `integer \| null` | Upper bound of Xing company size range. |
| `industry` | `string \| null` | Public industry label. |
| `contractType` | `string \| null` | Xing profile contract type (e.g. `COMPANY`, `PAID`). |
| `foundedYear` | `integer \| null` | Founding year shown on Xing. |
| `city`, `countryCode`, `countryName`, `streetAddress`, `postcode` | `string \| null` | Primary location fields. |
| `contactEmail`, `contactPhone` | `string \| null` | Primary location contact details. |
| `imprintUrl` | `string \| null` | Legal notice (Impressum) URL. |
| `legalNotice` | `string \| null` | Legal notice text shown on Xing. |
| `locations` | `array` | Objects with `label`, `city`, `address`, `postcode`, `countryCode`, `countryName`, `latitude`, `longitude`, `email`, `phone`, `fax`, `websiteUrl`. |

## People, jobs, media, and website enrichments

| Field | Type | Notes |
| --- | --- | --- |
| `employeePreview` | `array` | Objects with `name`, `profileUrl`, `imageUrl`, `occupations`. |
| `jobPreview` | `array` | Objects with `title`, `url`, `city`, `country`, `refreshedAt`, `activeUntil`. |
| `relatedCompanies` | `array` | Objects with `name`, `pageUrl`. |
| `contactPeople` | `array` | Objects with `name`, `profileUrl`, `occupations`, `gender`. |
| `mediaUrls` | `string[]` | Usable image, media, or video URLs (including YouTube/Vimeo when provided by Xing). |
| `websiteEmails` | `string[]` | Present only when `includeWebsiteEmails` is `true`. Empty array if none found. |
| `employerReviewUrl` | `string \| null` | Present only when `includeEmployerReviewLink` is `true`. |
