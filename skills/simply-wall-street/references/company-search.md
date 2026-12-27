# Company search

Use this input instead of company report URLs when the request starts with tickers:

```json
{
  "resultType": "companyReports",
  "companyDiscovery": "companySearchTerms",
  "companySearchTerms": ["NASDAQ:AAPL", "XTRA:SAP"],
  "companyMatch": "exactTicker",
  "maxItems": 2
}
```

`exactTicker` selects the first exact ticker match. Exchange qualification reduces ambiguity. It is not a general company-name search.

For company suggestions related to search words, use:

```json
{
  "resultType": "companyReports",
  "companyDiscovery": "companySearchTerms",
  "companySearchTerms": ["semiconductor"],
  "companyMatch": "relatedCompanies",
  "maxItems": 5
}
```

Run the shared protocol in SKILL.md. Suggestions include `searchTerm` and source `rank`; verify each company's identity and business before including it in a research universe. Suggestions reflect source search relevance, not a financial screening rule. Search exposes at most 1,000 matches per search term, including when no result cap is requested.
