# FazWaz Scraper Output Fields

Every dataset item uses the same 50-field JSON object in both `overview` and `detail` modes. Missing values are `null` (or `[]` for arrays).

## Core identity and dates

| Field | Type | Notes |
| --- | --- | --- |
| `listingId` | string | Stable FazWaz unit ID (for example `U6003334`). |
| `listingUrl` | string | Canonical FazWaz property page URL. |
| `title` | string | Exact source title shown by FazWaz. |
| `transaction` | string | `"sale"` or `"rent"`. |
| `propertyType` | string | Property type shown by FazWaz (for example `"Condo"`). |
| `publishedAt` | string \| null | ISO 8601 date-time when shown. |
| `updatedAt` | string \| null | ISO 8601 date-time when shown. |
| `discoveredFrom` | string | Province, place name, results URL, or property URL that first found the listing. |

## Pricing and yield

| Field | Type | Notes |
| --- | --- | --- |
| `price` | number \| null | Current asking price or monthly rent in source currency. |
| `originalPrice` | number \| null | Earlier price when reduced. |
| `currency` | string \| null | Three-letter currency code (for example `"THB"`). |
| `priceThb`, `priceUsd` | number \| null | Current price in THB and USD. |
| `originalPriceThb`, `originalPriceUsd` | number \| null | Original price in THB and USD. |
| `pricePerSqm`, `pricePerSqmThb`, `pricePerSqmUsd` | number \| null | Price per square meter in source currency, THB, and USD. |
| `estimatedMonthlyRent` | number \| null | Estimated monthly rent in source currency. |
| `rentalYieldPercent` | number \| null | Estimated yearly rental yield (%). |
| `maintenanceFee` | number \| null | Common-area maintenance fee in source currency. |
| `maintenanceFeePeriod` | string \| null | `"month"`, `"year"`, `"oneTime"`, or `null`. |

## Property facts

| Field | Type | Notes |
| --- | --- | --- |
| `bedrooms`, `bathrooms` | number \| null | Counts (`0` possible for studio bedrooms). |
| `indoorAreaSqm`, `plotAreaSqm` | number \| null | Floor and land area in square meters. |
| `floor` | string \| null | Floor or floor range (for example `"38 / 46"`). |
| `furnishing`, `view` | string \| null | Usually populated in `detail` mode. |
| `isProfessionalListing` | boolean \| null | Usually populated in `detail` mode. |
| `ownership` | string \| null | Ownership terms (for example `"Foreign Quota"`). |
| `listingReference` | string \| null | Public listing reference (`detail` mode). |
| `completionStatus` | string \| null | `"completed"`, `"offPlan"`, or `null`. |
| `completionDate` | string \| null | Completion date text (`detail` mode). |
| `yearBuilt` | integer \| null | Year built. |

## Location, media, and agency

| Field | Type | Notes |
| --- | --- | --- |
| `projectName` | string \| null | Development or project name. |
| `developerName` | string \| null | Developer name (`detail` mode). |
| `address`, `province`, `district`, `subdistrict`, `country` | string \| null | Location hierarchy (`country` usually in `detail` mode). |
| `latitude`, `longitude` | number \| null | Decimal coordinates (`detail` mode). |
| `description` | string \| null | Snippet in `overview`; full text in `detail`. |
| `photos` | string[] | Photo URLs (fuller set in `detail` mode). |
| `amenities` | string[] | Amenity labels (`detail` mode). |
| `nearbyLandmarks` | object[] | Array of `{ name, type, distanceMeters }`. |
| `agencyName`, `agencyPhone` | string \| null | Public agency contact details (`detail` mode). |
