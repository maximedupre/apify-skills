# Company profile output fields

Fields of a `companyProfile` row. A field with no value on Forge Global is left out of the row.


| Field | Type | What it does |
| --- | --- | --- |
| `input` | string | The page link, slug, or name you gave. |
| `companyName` | string | Company name. |
| `forgeUrl` | string | Link to the company page on Forge Global. |
| `description` | string | Short description of the company. |
| `website` | string | Company website. |
| `logoUrl` | string | Link to the company logo. |
| `sector` | string | Sector, such as Fintech. |
| `subsector` | string | Subsector. |
| `foundedYear` | integer | Year the company was founded. |
| `headquarters` | string | Headquarters location. |
| `marketActivity` | string | Market activity level, such as High. |
| `fundingSummary.totalFundingUsd` | number | Total money raised, in US dollars. |
| `fundingSummary.lastRoundType` | string | Type of the last funding round. This is the round with the newest date on the page. |
| `fundingSummary.lastRoundDate` | string | Date of the last round, `YYYY-MM-DD`. |
| `fundingSummary.lastRoundPostMoneyValuationUsd` | number | Post-money valuation after the last round, in US dollars. |
| `fundingSummary.lastRoundPricePerShareUsd` | number | Price per share in the last round, in US dollars. |
| `forgePrice.priceUsd` | number | Current Forge Price per share, in US dollars. |
| `forgePrice.change6MonthsPercent` | number | Forge Price change over six months, in percent. |
| `forgePrice.change1YearPercent` | number | Forge Price change over one year, in percent. |
| `forgePrice.history` | array | Daily Forge Price history, as far back as Forge Global shows it. |
| `forgePrice.history.date` | string | Day of the price, `YYYY-MM-DD`. |
| `forgePrice.history.priceUsd` | number | Forge Price on that day, in US dollars. |
| `fundingRounds` | array | Every funding round shown for the company. |
| `fundingRounds.date` | string | Date of the round, `YYYY-MM-DD`. |
| `fundingRounds.roundName` | string | Round or share class name, such as Series B. |
| `fundingRounds.amountRaisedUsd` | number | Money raised in the round, in US dollars. |
| `fundingRounds.pricePerShareUsd` | number | Price per share in the round, in US dollars. |
| `fundingRounds.postMoneyValuationUsd` | number | Post-money valuation after the round, in US dollars. |
| `fundingRounds.keyInvestors` | array | Names of the key investors in the round. |
| `fundingRounds.sharesOutstanding` | integer | Shares of this class that are outstanding. |
| `fundingRounds.liquidationPreferenceOrder` | string | Liquidation preference order of this share class. |
| `fundingRounds.liquidationPreferenceMultiple` | number | Liquidation preference multiple, such as 1 for 1x. |
| `fundingRounds.conversionRatio` | number | Conversion ratio to common shares. |
| `fundingRounds.dividendRatePercent` | number | Dividend rate, in percent. |
| `fundingRounds.isCumulative` | boolean | True when dividends are cumulative. |
| `fundingRounds.isParticipating` | boolean | True when the share class is participating. |
| `fundingRounds.participationCap` | string | Participation cap of the share class. |
| `keyInvestors` | array | Key investors of the company. |
| `keyInvestors.name` | string | Investor name. |
| `keyInvestors.otherCompanies` | array | Other companies of this investor, each with `name` and `forgeUrl`. |
| `founders` | array | Founder names. |
| `leadership` | array | Company leaders, each with `name` and `title`. |
| `boardMembers` | array | Board members, each with `name` and `role`. |
| `news` | array | Press stories, each with `publication`, `date`, `headline`, `summary`, and `url`. |
| `forgeArticles` | array | Forge Global articles about the company, each with `title`, `date`, `type`, `summary`, and `url`. |
| `similarCompanies` | array | Similar companies, each with `name` and `forgeUrl`. |
