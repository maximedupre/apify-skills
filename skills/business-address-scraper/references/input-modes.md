# Input Modes and Filter Reference

Consult this reference when choosing among the 16 `findBusinessesBy` modes, supported eBay marketplaces, Florida filters, or change-monitoring field groups. For full schema definitions, see the [Input schema](https://apify.com/maximedupre/business-address-scraper/input-schema?fpr=qn4m5w).

## `findBusinessesBy` mode mapping

Set `resultType: "businessAddresses"` and populate only the input field that matches `findBusinessesBy`:

| `findBusinessesBy` | Required input field | Item format |
| --- | --- | --- |
| `websites` | `websites` | `{"url": "example.com", "country": "US"}` (`country` optional, up to 10,000 items) |
| `terms` | `businessTerms` | String search terms (e.g., `"coffee shops"`) |
| `names` | `businessNames` | Whole business name strings |
| `categories` | `categories` | Category name strings (also narrows `terms` and `names`) |
| `businessLinks` | `businessLinks` | Objects with full business profile or place URLs |
| `ebayKeywords` | `ebayKeywords` | Product search phrase strings |
| `ebayCategories` | `ebayCategories` | eBay category ID strings for `ebayMarketplace` |
| `ebaySellers` | `ebaySellers` | Exact eBay seller username strings |
| `ebayLinks` | `ebayLinks` | Objects with full eBay search or category URLs |
| `floridaNames` | `floridaNames` | Legal-name prefix strings |
| `floridaPostal` | `floridaPostal` | Five-digit Florida ZIP code strings |
| `floridaStreets` | `floridaStreets` | Street address strings |
| `floridaOfficers` | `floridaOfficers` | Officer or director name strings |
| `floridaAgents` | `floridaAgents` | Registered-agent name strings |
| `floridaTaxIds` | `floridaTaxIds` | Nine-digit federal EIN strings (`NNNNNNNNN` or `NN-NNNNNNN`) |
| `newFlorida` | `floridaDateRanges` | `{"startDate": "YYYY-MM-DD", "endDate": "YYYY-MM-DD"}` (up to 31 business days each) |

## Supported eBay marketplaces (`ebayMarketplace`)

Valid values for `ebayKeywords`, `ebayCategories`, and `ebaySellers` (default: `"Germany"`):

- `Germany`, `United Kingdom`, `France`, `Italy`, `Spain`, `Netherlands`, `Austria`, `Ireland`, `Poland`, `United States`, `Canada`, `Australia`

## Florida registration filters

- `floridaStatus`: `"any"` (default), `"active"`, or `"inactive"`.
- `floridaEntityTypes`: Array of legal entity types to keep.
- `floridaPrincipalCities`, `floridaMailingCities`: Filter by principal or mailing city.
- `floridaPrincipalZips`, `floridaMailingZips`: Filter by five-digit principal or mailing ZIP.
- `newFlorida` only: `newFloridaNameIncludes`, `newFloridaNameExcludes`, `newFloridaOfficerTitles`.

## Change-monitoring field groups (`monitorFields`)

When `monitoringResults` is `"changes"`, leave `monitorFields` unset to track all groups, or pass a subset of:

- `names`, `addresses`, `contacts`, `categories`, `hours`, `status`, `legal`, `reviews`, `complaints`

## Optional enrichments

Turning on enrichments adds per-event charges; see [Pricing](https://apify.com/maximedupre/business-address-scraper/pricing?fpr=qn4m5w) before enabling them on large runs:

- `includeWebsiteContacts` (`maxWebsiteContactsPerBusiness`, default `5`)
- `includeReviews` (`maxReviewsPerBusiness`, default `10`)
- `includeComplaints` (`maxComplaintsPerBusiness`, default `10`)
- `includeEmailDomainChecks` (`maxEmailDomainChecksPerBusiness`, default `3`)
- `includeLegalRepresentatives` (`maxLegalRepresentativesPerSeller`, default `5`, eBay modes only)
