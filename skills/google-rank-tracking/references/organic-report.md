# Organic report fields

Fields marked `?` can be absent.

Top level: `resultType`, `countryCode`, `languageCode`, `coverage.status`, `coverage.requestedKeywords`, `checkedDepth`, `movementThreshold`, `visibilitySummary?` (`websiteDomain`, `averagePosition` or null), `keywordResults`.

Each `keywordResults[]` entry is one keyword at one location:

- `keyword`, `location?` (`placeName`, or `latitude` and `longitude`), `checkedAt`, `searchUrl` (lets the user verify the search), `accessStatus`
- `organicResults[]`: `position`, `title`, `url`, `displayedUrl?`, `snippet?`, `sourceName?`, `positionOnPage?` (among all items on the page)
- `trackedWebsites?[]`: `websiteDomain`, `position`, `rankingPageUrl?`, `paidPosition`, `localPackPosition?`, `aiOverviewCitationPosition?`, `aiModeCitationPosition?`, `history?` (`checkedAt`, `position`), `movementAlerts?` (`kind`: `gain`, `loss`, `entry`, `dropout`; `previousPosition`, `currentPosition`)
- `trackedPages?[]`: `pageUrl`, `position`
- `localPack?[]`: `position`, `isPaidPlacement`, `business` (`name`, `rating?`, `googleId?`, `website?`)
- `paidResults?[]`: `kind` (`searchAd` or `shopping`), `position?`, `title?`, `url?`, `displayedUrl?`, `snippet?`, `sourceName?`, `price?`
- `aiOverview` (object or null): `content`, `sources?` (`position`, `title`, `url`)
- `aiMode?`: `sources[]` (`position`, `title`, `url`), which can be empty
- `peopleAlsoAsk?[]`: `position`, `question`, `answer?`, `sources?` (`position`, `sourceName`, `sourceUrl`)
- `relatedQueries?[]`, `resultsPageFeatures?[]` (kinds of sections on the page)
