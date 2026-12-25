# Docket Enrichments

Use these optional flags only when `target` is `"dockets"` and you need nested filings, participants, or full case names. Every returned enrichment item incurs its own pay-per-event charge in addition to the docket record. See the [pricing page](https://apify.com/maximedupre/courtlistener/pricing?fpr=qn4m5w) for current rates.

## Enrichment flags and caps

Each list enrichment defaults to `false`. When enabled, its paired cap defaults to `10` per docket (`0` means all available).

| Enable flag | Cap field (default `10`, `0` = all) | Output field under `docket` |
| --- | --- | --- |
| `includeFilings` | `maxFilingsPerDocket` | `docket.entries` |
| `includePartyNames` | `maxPartyNamesPerDocket` | `docket.partyNames` |
| `includeAttorneyNames` | `maxAttorneyNamesPerDocket` | `docket.attorneyNames` |
| `includeLawFirmNames` | `maxLawFirmNamesPerDocket` | `docket.lawFirmNames` |
| `includePartyIds` | `maxPartyIdsPerDocket` | `docket.partyIds` |
| `includeAttorneyIds` | `maxAttorneyIdsPerDocket` | `docket.attorneyIds` |
| `includeLawFirmIds` | `maxLawFirmIdsPerDocket` | `docket.lawFirmIds` |
| `includeFullCaseName` | *(none — single value)* | `docket.fullCaseName` |

## Example enriched docket input

```json
{
  "target": "dockets",
  "caseName": "New York Times",
  "courts": ["nysd"],
  "includeFilings": true,
  "maxFilingsPerDocket": 5,
  "includePartyNames": true,
  "maxPartyNamesPerDocket": 10,
  "includeLawFirmNames": true,
  "maxLawFirmNamesPerDocket": 10,
  "maxItems": 5
}
```
