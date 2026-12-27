# Output fields

Each dataset item is one company. Fields with no available value are left out. For the full schema, see the [Actor API tab](https://apify.com/maximedupre/linkedin-company-scraper/api?fpr=qn4m5w).

| Field | Type | Meaning |
| --- | --- | --- |
| `matchedInput` | string | The input entry or search query that produced this row. Use it to join rows back to your list. |
| `linkedinUrl` | string | Canonical LinkedIn company URL. |
| `companyId` | string or null | LinkedIn numeric company ID. |
| `rank` | integer | Search result position starting at 1; omitted for direct company lookups. |
| `name`, `tagline`, `description` | string or null | Profile text. |
| `website` | string or null | Company website. |
| `industry`, `companySize` | string or null | About section values, in the `languageHint` language. |
| `organizationType` | string or null | For example `Privately Held`. |
| `employeeCount`, `followerCount`, `foundedYear` | integer or null | Numbers shown on the page. |
| `headquarters` | string or null | Headquarters text. |
| `specialties`, `hashtags` | array | Specialties text and listed company hashtags. |
| `locations` | array | Office addresses, map links, and map group coordinates. |
| `phoneNumbers` | array | Public company phone and fax numbers. |
| `employeeStatistics` | object | Employee groups with `label` and `count`, for example `byLocation` and `bySchool`. |
| `employees` | array | Public employee previews, not a full employee list. |
| `jobs`, `jobSearchUrl` | array, string | Open jobs shown on the page and the LinkedIn job search link. |
| `recentPosts` | array | Recent public posts with positions and media links. Each post appears once. |
| `affiliatedPages`, `similarCompanies`, `parentCompany` | array, array, object | Related LinkedIn pages and parent company (`name`, `linkedinUrl`, `companyId`). |
| `logoUrl`, `coverImageUrl` | string or null | Media links, omitted when LinkedIn shows a default placeholder; paired with `*ExpiresAt` when known. |
| `actionLinks`, `pageAttributes` | array, object | Call-to-action links and page flags (`verified`, `pageType`, `automaticallyCreated`, `activityStatus`). |

With `"details": "basic"` in Keyword search, rows include the validated company name and LinkedIn company URL. Full adds the other profile fields.
