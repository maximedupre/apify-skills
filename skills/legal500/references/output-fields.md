# Legal 500 Scraper output fields

Each dataset item represents one ranked law-firm listing in one Legal 500 practice area.

## Required fields

Every item includes these five fields:

| Field | Type | Description |
| --- | --- | --- |
| `firmName` | string | Name of the ranked law firm. |
| `rankingTier` | string | Legal 500 ranking tier (for example, `"Tier 1"`). |
| `practiceArea` | string | Practice area name for this listing. |
| `jurisdiction` | string | Country or market jurisdiction name. |
| `position` | integer | 1-based place in the full practice table before filters. Firms can share a tier. |

## Optional fields

Included when published by Legal 500:

| Field | Type | Description |
| --- | --- | --- |
| `practiceGroup` | string | Broader practice group containing `practiceArea`. |
| `region` | string | Geographic region covered by this ranking. |
| `jurisdictionSlug` | string | Short jurisdiction slug used in Legal 500 URLs. |
| `guideYear` | integer | Legal 500 guide year for this ranking. |
| `firmId` | string | Legal 500 firm identifier for matching across rankings. |
| `firmProfileUrl` | string | Link to the firm's Legal 500 profile. |
| `rankingDetailUrl` | string | Link to the firm's ranking detail page for this practice. |
| `practiceAreaUrl` | string | Link to the Legal 500 practice-area page. |
| `editorialCommentary` | string | Editorial commentary from the ranking detail page. |
| `notableClients` | string[] | Key and notable clients named for this practice. |
| `recommendedLawyers` | string[] | Lawyer names recommended on the ranking detail page. |
| `rankedLawyers` | object[] | Ranked lawyers for this firm in this practice (see below). |
| `websiteUrl` | string | Firm's own website URL. |
| `lawyerCount` | integer | Total lawyers listed by Legal 500 for the whole firm (may be an estimate). |
| `offices` | object[] | Firm office locations and phone numbers (see below). |

## Nested object shapes

`rankedLawyers[]`:
- `name` (string, required): Lawyer name.
- `category` (string): Legal 500 recognition category (for example, Leading Partner).
- `profileUrl` (string): Link to the lawyer's Legal 500 profile.
- `position` (integer): 1-based place in the Legal 500 list for this practice and category across all firms.

`offices[]`:
- `city` (string): Office city.
- `address` (string): Office address as listed by Legal 500.
- `phoneNumbers` (string[]): Non-empty list of phone numbers for the office.
