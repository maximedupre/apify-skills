# Mortgage Enrichment Switches and Filter Interactions

Reference for `resultType: "mortgages"` optional enrichments and filters. Each enabled enrichment charges only when a value is saved; see the [pricing tab](https://apify.com/maximedupre/florida-license-lookup/pricing?fpr=qn4m5w) for per-event rates.

## Company-Only Enrichments

These switches apply to mortgage company rows and are ignored for `mortgageMethod: "parent"` and `mortgageEntity: "individual"`:

| Switch | Limit Field (default) | Notes |
| --- | --- | --- |
| `includePriorLegalNames` | `priorLegalNamesLimit` (`3`) | Former legal names (`0` = all available) |
| `includeCompanyFormation` | `companyFormationLimit` (`1`) | Legal form, jurisdiction, formation date (max 1/row) |
| `includeFiscalYearEnd` | `fiscalYearEndLimit` (`1`) | Fiscal year end (max 1/row) |
| `includeCompanyFax` | `companyFaxLimit` (`1`) | Extra verified fax number (max 1/row) |
| `includeCompanyTollFree` | `companyTollFreeLimit` (`1`) | Extra verified toll-free number (max 1/row) |
| `includeCompanyWebsite` | `companyWebsiteLimit` (`1`) | Extra verified website (max 1/row) |
| `includeCompanyEmail` | `companyEmailLimit` (`1`) | Extra published email (max 1/row) |
| `includeCurrentHolderAliases` | `currentHolderAliasesLimit` (`3`) | Current DBA/business aliases (`0` = all available) |
| `includeStockSymbol` | `stockSymbolLimit` (`1`) | Public stock ticker symbol (max 1/row) |

## Holder-Wide and Loan Originator Enrichments

- `includeRegulatoryActions` / `regulatoryActionsLimit` (default `3`, `0` = all): applies to all mortgage holder rows; returns description, regulator, date, and case reference when available.
- `includeWorkplaceAddresses` / `workplaceAddressesLimit` (default `1`, `0` = all within candidate limit) / `workplaceCandidateLimit` (default `3`, min `1`): applies to loan originators in `state`, `name`, and `id` methods.

## Filter Interactions

- `activeOnly: true` + `issuedWithinDays`: the same Florida license on the holder must satisfy both conditions.
- `requirePhone`: satisfied by the published holder phone or (when `includeCompanyTollFree: true`) the extra toll-free number.
- `requireEmail`: satisfied by an email already in the holder record or (on company rows with `includeCompanyEmail: true`) the extra company email.
- `requireWebsite`: satisfied by a website already in the holder record or (on company rows with `includeCompanyWebsite: true`) the extra company website.
- `cities`: for mortgage companies, cities outside Florida are also accepted; a match in any listed city counts.
