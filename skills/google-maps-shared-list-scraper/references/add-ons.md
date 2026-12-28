# More add-ons

Read this when the user wants company contacts, email checks, social profile details, VAT or registration numbers, or more facts about each place. Add the switches to the input of the use case. All are off by default.

## Business details for leads

| Switch | Limit (default) | Row field |
| --- | --- | --- |
| `includeContacts` | `maxContactsPerPlace` (3) | `contacts[]`: `name`, `jobTitle`, `emails[].address`, `phones`, `profileUrls`, `company` |
| `includeContactEmailVerification` (needs `includeContacts`) | `maxContactEmailVerificationsPerPlace` (3) | `contacts[].emails[].deliverability` |
| `includeSocialProfiles` | `maxSocialProfilesPerPlace` (5) | `socialProfiles[]` for Facebook, Instagram, YouTube, TikTok, and X: `platform`, `url`, `name`, `followerCount` |
| `includeLegalCompany` | `maxLegalCompaniesPerPlace` (1) | `legalCompany.vatIds`, `legalCompany.registrations[]` |

`websitePagesPerPlace` (default 3, at least 1) sets how many pages of each website are searched for these, and for emails and social links. Raise it when results are sparse.

Example input:

```json
{
  "listUrls": ["https://maps.app.goo.gl/RokrZ6ZxUJTnt5hu8"],
  "websitePresence": "withWebsite",
  "includeContacts": true,
  "maxContactsPerPlace": 2,
  "includeContactEmailVerification": true
}
```

- VAT IDs and registration numbers can belong to another company named on the website, such as a hosting or booking provider. Confirm the company name before you present them as the place's own.
- Register names and courts come only for France, Czechia, Finland, and Switzerland.
- `followerCount` is a number, or short text such as `6.24K`. Parse both.
- Profile image links expire. Download the images when the user needs to keep them.

## Place facts

| Switch | Limit (default) | Row field |
| --- | --- | --- |
| `includeQuestions` | `maxQuestionsPerPlace` (5) | `questionsAndAnswers[]` |
| `includeQuestionAnswers` (needs `includeQuestions`) | `maxQuestionAnswersPerPlace` (5) | `questionsAndAnswers[].answers[]` |
| `includeCustomerUpdates` | `maxCustomerUpdatesPerPlace` (5) | `customerUpdates[]` |
| `includePopularTimes` | `maxPopularTimesDaysPerPlace` (7) | `popularTimes[]`: `day`, `hour`, `busynessPercent` |
| `includeLiveBusyness` | `maxLiveBusynessPerPlace` (1) | `liveBusyness` (at the time of the run) |
| `includeRelatedPlaces` | `maxRelatedPlacesPerPlace` (5) | `relatedPlaces[]` |
| `includePhotoCategories` | `maxPhotoCategoriesPerPlace` (10) | `photoCategories[]` |
| `includeDiningOptions` | `maxDiningOptionsPerPlace` (10) | `diningOptions[]` |
| `includePaymentOptions` | `maxPaymentOptionsPerPlace` (10) | `paymentOptions[]` |
| `includeOfferings` | `maxOfferingsPerPlace` (10) | `offerings[]` |
| `includeAmenities` | `maxAmenitiesPerPlace` (10) | `amenities[]` |
| `includeAttributes` | `maxAttributesPerPlace` (10) | `attributes[]`: `group`, `name`, `value` |

`popularTimes[].day` is the day under which Google Maps shows the level: an hour after midnight can stay with the day before.
