# Search filters

Filters for company search (`findCompaniesBy: "companySearch"`) and match count (`resultType: "matchCount"`). Different filters narrow the result together; several values inside one list match any of them. A company with no value for a set filter is left out.

## Company search filters

| Field | Value |
| --- | --- |
| `keywords` | Words matched in the company name or website domain |
| `countryOrRegion` | One country name or code, spelled correctly. Run once per country |
| `state` | State code such as `CA`, or the full name of a US state or Canadian province |
| `city` | Exact city name |
| `postalCode` | Exact postal code |
| `industries` | Values from the industries menu on the [input schema tab](https://apify.com/maximedupre/company-domains/input-schema?fpr=qn4m5w), such as `Fintech`, `SaaS`, `Healthcare` |
| `technologies` | Exact tool names, such as `HubSpot`, `Stripe`, `Shopify` |
| `agencies` | Exact web agency names |
| `stockTickers` | Stock tickers of listed companies |
| `minEmployees`, `maxEmployees` | Whole numbers |
| `minRevenue`, `maxRevenue` | Yearly US dollars, written in full |
| `minTechnologySpend`, `maxTechnologySpend` | Same units as `technologySpend` in the output |
| `minProductCount`, `maxProductCount` | Store products |
| `minMonthlyVisits`, `maxMonthlyVisits`, `hasTraffic` | Website traffic |
| `minPopularityRank`, `maxPopularityRank` | Rank 1 is the most popular |
| `advertising` | `any`, `withAds`, or `withoutAds` (finds very few) |
| `complianceLabels` | `GDPR`, `GDPR-Similar`. `.com` websites get no label |
| `hasEmail`, `hasPhone` | `true` keeps companies that have one |
| `phoneCallingCode` | Such as `+44` |
| `socialNetworks` | `linkedin`, `x`, `facebook`, `instagram`, `youtube`, `tiktok`, `pinterest`, `github`; all chosen ones are required |

## Rejected combinations

The run saves nothing and logs a warning when:

- `industries` is set with `keywords`, `technologies`, `hasEmail`, `hasPhone`, or `complianceLabels`.
- `sortBy` is `popularity` with `countryOrRegion`, `state`, or `city`.
- A minimum is larger than its maximum.

## Sort order

`sortBy` puts the highest first: `monthlyVisits`, `revenue`, `employees`, `popularity` (most popular first), `technologySpend`, `productCount`. Keep `default` unless the user asks for a ranking, because every other order covers only its own smaller list:

- `monthlyVisits`: the top 100 websites of a country or the world.
- `technologySpend`: about 2,000 companies per list.
- `productCount`: Shopify stores.
- `revenue`, `employees`, `popularity`: limited sets.

With number orders, the shown values may not be in order.

## Coverage limits

A search by keyword, technology, email, phone, or privacy label can end at about 500 companies per filter combination. Split it, for example by country, when the user needs more. A search can also leave out companies with an unknown employee count.

## Match count

Use filters from one group only:

- Group 1: `countryOrRegion`, `industries`, `state`, `city`, `minEmployees`, `maxEmployees`.
- Group 2: one `keywords` value, `countryOrRegion`, one `technologies` value, `hasEmail`, `hasPhone`, `complianceLabels`.

Any other filter is rejected. A counted keyword also matches the website title and description, so the count is wider than the search.
