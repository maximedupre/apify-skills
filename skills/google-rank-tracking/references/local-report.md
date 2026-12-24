# Local report fields

Fields marked `?` can be absent.

Top level:

- `resultType`, `countryCode`, `languageCode`, `coverage` (`status`, `requestedKeywords`, `requestedPoints`)
- `grid` (`resolution`, `radiusKm`), `priorityLens`, `competitorDensity` (average competing businesses per checked point), `marketReport` (short text)
- `keywordResults[]`, described below
- `trackedBusinesses?[]`: `trackedBusiness`, `business?` (the matched listing), `averagePosition` or null, `topThreeShare`
- `topThreeBusinesses?[]`: `rank`, `business`, `topThreeShare`
- `opportunityAreas?[]`: `keyword`, `trackedBusiness`, `location` (a point where that business is not in the top 3)
- `history?[]`: `checkedAt`, `keyword`, `location`, `trackedBusiness?`, `averagePosition?`, `rating?`, `reviewCount?`
- `changeAlerts?[]`: `keyword`, `location`, `kind` (`newCompetitor`, `leftResults`, `rankChange`, `mover`, `ratingChange`, `reviewChange`), `businessName`, `previousPosition`, `currentPosition`, `previousRating?`, `currentRating?`, `previousReviewCount?`, `currentReviewCount?`

Each `keywordResults[]` entry is one keyword at one location:

- `keyword`, `location`, `checkedAt`, `accessStatus`
- `gridPoints[]`: `location` (`latitude`, `longitude`), `accessStatus`, `searchUrl`, `results[]` (`position`, `isPaidPlacement`, `business`), `trackedPositions?[]` (`trackedBusiness`, `position` or null)
- `competitors[]`: `rank`, `business`, `averagePosition`
- `visibilitySummary?[]`: `trackedBusiness`, `averagePosition` or null, `topThreeShare`, `shareOfLocalVoice` (share of points where it appears)

Shares run from 0 to 1.

`trackedBusiness` echoes what you entered: `name?`, `websiteDomain?`, `googleId?`, `address?`.

`business` holds the business fields listed in [SKILL.md](../SKILL.md) under "Look up business details".

To draw a rank map, plot each `gridPoints[].location` and label it with that point's `trackedPositions[].position`.
