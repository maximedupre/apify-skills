# Output fields

Each dataset item is one company. A field is `null` or an empty array when LinkedIn did not show it on the public page. For the full schema, see the [Actor API tab](https://apify.com/maximedupre/linkedin-company-scraper/api?fpr=qn4m5w).

| Field | Type | Meaning |
| --- | --- | --- |
| `matchedInput` | string | The input entry or search query that produced this row. Use it to join rows back to your list. |
| `linkedinUrl` | string | Canonical LinkedIn company URL. |
| `companyId` | string or null | LinkedIn numeric company ID. |
| `name`, `tagline`, `description` | string or null | Profile text. |
| `website` | string or null | Company website. |
| `industry`, `companySize` | string or null | About section values, in the `languageHint` language. |
| `organizationType` | string or null | For example `Privately Held`. |
| `employeeCount`, `followerCount`, `foundedYear` | integer or null | Numbers shown on the page. |
| `headquarters` | string or null | Headquarters text. |
| `specialties` | array | Specialties text. |
| `locations` | array | Office addresses. |
| `phoneNumbers` | array | Public company phone numbers. |
| `employeeStatistics` | object | Employee groups with `label` and `count`, for example `byLocation` and `bySchool`. |
| `employees` | array | Public employee previews, not a full employee list. |
| `jobs`, `jobSearchUrl` | array, string | Open jobs shown on the page and the LinkedIn job search link. |
| `recentPosts` | array | Recent public posts. Each post appears once. |
| `affiliatedPages`, `similarCompanies` | array | Related LinkedIn pages. |
| `logoUrl`, `coverImageUrl` | string or null | Media links. |
| `actionLinks`, `pageAttributes` | array, object | Other page links and flags. |

With `"details": "basic"` in Keyword search, rows hold the company link and not the profile fields.
