# App research

Use the [input schema](https://apify.com/maximedupre/hubspot-marketplace-scraper/input-schema?fpr=qn4m5w) for accepted values of these app options:

| Input | Meaning |
| --- | --- |
| `appCategories` | Array of HubSpot category names. |
| `certifiedAppsOnly` | Boolean certification filter. |
| `appBuiltBy` | `hubspot`, `partners`, or `both`. |
| `appPricing` | `free`, `paid`, or `both`; a free or freemium app may also offer paid plans. |
| `appHubSpotFeatures` | Array of HubSpot feature codes. |
| `appSortOrder` | `relevance`, `mostInstalled`, `newest`, `name`, or `NAME_ZA`. |
| `languages` | Array of supported language names, such as `English`, used as a search filter. |
| `appLanguage` | Listing text language code for search and URL lookups, such as `de` or `ja`, when translated; defaults to English. |

Use `installCount` as the exact public numeric count when present. `installCountLabel` is HubSpot's display label and may coexist with that count: `installCount: 45` and `installCountLabel: "40+ installs"` are compatible. Preserve both fields; a rounded label is not an exact measurement.

App rows can include plan details in `pricing`, compatibility in `hubCompatibility`, and object sync details in `integrationMappings`. Compare published plan terms rather than treating a listing's free-plan flag as a complete pricing model. Public support, legal, website, and media links are included when available.
