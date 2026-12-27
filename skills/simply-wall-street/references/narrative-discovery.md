# Narrative discovery

## Country market rankings

```json
{
  "resultType": "investmentNarratives",
  "narrativeDiscovery": "countryMarkets",
  "countryMarkets": ["us"],
  "narrativeOrder": "undervaluation",
  "maxItems": 5
}
```

Choose `popularity`, `undervaluation`, or `overvaluation` for `narrativeOrder`. Country market results include `countryMarket` and `rank`. Treat the order as a source ranking of community narratives, not a recommendation to trade.

Use codes from the [input schema](https://apify.com/maximedupre/simply-wall-street/input-schema?fpr=qn4m5w); for example, `us`, `au`, `gb`, `ca`, and `in` are accepted. Prefer the schema's lowercase codes because most uppercase variants are rejected.

## A contributor's narratives

Obtain a public handle from a profile URL or the contributor-profile workflow. Then use this input, replacing `HANDLE_FROM_PROFILE` with that exact handle:

```json
{
  "resultType": "investmentNarratives",
  "narrativeDiscovery": "handles",
  "contributorHandles": ["HANDLE_FROM_PROFILE"],
  "maxItems": 5
}
```

For either discovery mode, follow the shared run protocol in SKILL.md and retain source attribution. Some contributors or stocks have no available narratives; report an empty result without inferring an investment opinion.
