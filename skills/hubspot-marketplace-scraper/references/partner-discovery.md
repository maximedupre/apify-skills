# Partner discovery

Use the [input schema](https://apify.com/maximedupre/hubspot-marketplace-scraper/input-schema?fpr=qn4m5w) to select the exact accepted names for these arrays:

| Input | Meaning |
| --- | --- |
| `partnerTiers` | `Elite`, `Diamond`, `Platinum`, or `Gold`. |
| `partnerCountries` | Countries served, such as `United States`. |
| `partnerServices` | Services offered, such as `CRM Implementation`. |
| `partnerIndustries` | Industries served, such as `Technology - software`. |
| `partnerBudgets` | `$0 - 2,500`, `$2,500 - 5,000`, `$5,000+`, or `Any budget`. |
| `languages` | Working language names, such as `English`. |

Empty arrays leave the corresponding filter unrestricted. `Any budget` selects profiles that explicitly list that value; omitting `partnerBudgets` applies no budget filter.

`countries` describes stated operating coverage rather than a verified office location. `budgetRanges` contains listed ranges rather than a project quote. `websiteUrl` holds the public link used by the profile's website and contact buttons; partner rows have no separate `contactUrl`. Use that link for further qualification without inferring an email address or phone number.
