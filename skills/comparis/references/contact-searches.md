# Contact search switches

All fields are for `resultType` `listings`. A switch is off unless set to `true`.

| Switch | Adds to `contacts[]` | Per-listing limit field |
| --- | --- | --- |
| `discoverContactEmails` | `emails` | `maxEmailsPerListing` |
| `discoverBusinessWebsites` | `websiteUrl`, `websitePhones` | `maxWebsitePhonesPerListing` |
| `discoverSocialProfiles` | `socialProfiles` | `maxSocialProfilesPerListing` |
| `discoverCommercePlatforms` | `commercePlatforms`, `paymentProcessors` | `maxCommercePlatformsPerListing` |

Each limit defaults to `5`, and `0` keeps everything found. `maxWebsitePagesPerBusiness` (default `5`, at least `1`) sets how many website pages are visited: more can find more, but takes longer.
