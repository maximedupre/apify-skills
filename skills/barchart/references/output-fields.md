# Barchart Dataset Output Fields

Each dataset item includes `recordType` to identify its shape. Optional fields are omitted when Barchart does not supply them. For full input options, see the [Barchart input schema](https://apify.com/maximedupre/barchart/input-schema?fpr=qn4m5w).

## Contents

- [financialNews](#financialnews)
- [stockEtfQuote](#stocketfquote)
- [unusualOptionsActivity](#unusualoptionsactivity)
- [optionsChain](#optionschain)
- [tickerOptionFlow](#tickeroptionflow)
- [tickerOptionFlowSummary](#tickeroptionflowsummary)
- [mostActiveOptions](#mostactiveoptions)

## `financialNews`

- `recordType`: `"financialNews"`
- `symbol`: First submitted symbol that matched the story.
- `storyId`, `headline`, `publishedAt` (ISO 8601), `provider`, `summary`, `sourceUrl`, `shareUrl`.

## `stockEtfQuote`

- `recordType`: `"stockEtfQuote"`
- Core quote: `symbol`, `name`, `assetClass` (`stocks`, `etfs`, `indices`, `futures`, `forex`, `crypto`, `mutualFunds`, `options`), `exchange`, `lastPrice`, `priceChange`, `priceChangePercent`, `openPrice`, `highPrice`, `lowPrice`, `previousClose`, `bid`, `ask`, `week52High`, `week52Low`, `volume`, `averageVolume`, `openInterest`, `tradeTime`, `sourceUrl`.
- Contract / option quote fields (when applicable): `contractSymbol`, `expirationDate`, `daysToExpiration`, `firstNoticeDate`, `strikePrice`, `optionType`, `impliedVolatility`, `delta`, `gamma`, `theta`, `vega`.
- Fundamentals (when applicable): `marketCap`, `sharesOutstanding`, `peRatio`, `forwardPeRatio`, `eps`, `nextEarningsDate`, `priceToBook`, `priceToSales`, `dividendRate`, `dividendYield`, `analystRating`, `analystTargetPrice`.
- Nested objects (when applicable):
  - `companyProfile`: `sector`, `industry`, `ceo`, `employees`, `website`, `description`.
  - `contractSpecs` (futures): `contractSize`, `tickSize`, `pointValue`, `margin`, `dailyLimit`, `tradingHours`.
  - `technicalOpinion`: `overallRating`, `shortTermRating`, `mediumTermRating`, `longTermRating`, `trendSignal`.
  - `volatilityAndOptions`: `impliedVolatility`, `ivRank`, `ivPercentile`, `historicVolatility`, `putCallVolumeRatio`, `putCallOpenInterestRatio`, `totalOptionsVolume`, `totalOptionsOpenInterest`.

## `unusualOptionsActivity`

- `recordType`: `"unusualOptionsActivity"`
- `symbol`, `assetClass` (`stocks`, `etfs`, `indices`), `rank`, `contractSymbol`, `expirationDate`, `daysToExpiration`, `strikePrice`, `optionType` (`call` or `put`).
- Pricing and activity: `bid`, `ask`, `lastPrice`, `volume`, `openInterest`, `volumeOpenInterestRatio`, `premium`, `underlyingPrice`, `moneyness`, `sentiment`, `tradeTime`.
- Volatility and Greeks: `impliedVolatility`, `weightedVolatility`, `delta`, `gamma`, `theta`, `vega`.

## `optionsChain`

- `recordType`: `"optionsChain"`
- `symbol`, `assetClass` (`stocks`, `etfs`, `indices`, `futures`), `contractSymbol`, `expirationDate`, `daysToExpiration`, `strikePrice`, `optionType` (`call` or `put`).
- Pricing and activity: `bid`, `ask`, `lastPrice`, `volume`, `openInterest`, `volumeOpenInterestRatio`, `premium`, `underlyingPrice`, `moneyness`, `sentiment`, `tradeTime`.
- Volatility and Greeks: `impliedVolatility`, `weightedVolatility`, `delta`, `gamma`, `theta`, `vega`.

## `tickerOptionFlow`

- `recordType`: `"tickerOptionFlow"`
- `symbol`, `assetClass` (`stocks`, `etfs`, `indices`), `contractSymbol`, `expirationDate`, `strikePrice`, `optionType` (`call` or `put`).
- Trade details: `tradePrice`, `bid`, `ask`, `volume`, `openInterest`, `premium`, `impliedVolatility`, `delta`, `sentiment`, `tradeTime`, `tradeConditionCodes` (string array).
- Underlying context: `underlyingPrice`, `underlyingChange`, `underlyingChangePercent`.

## `tickerOptionFlowSummary`

- `recordType`: `"tickerOptionFlowSummary"`
- `symbol`, `contractCount`, `callPremiumTotal`, `putPremiumTotal`, `putCallPremiumRatio`, `netDeltaShareExposure`, `callVolume`, `putVolume`, `maxVolumeOpenInterestRatio`, `topContractSymbol`, `nextEarningsDate`.

## `mostActiveOptions`

- `recordType`: `"mostActiveOptions"`
- `symbol`, `assetClass` (`stocks`, `etfs`, `indices`), `rank`, `contractSymbol`, `expirationDate`, `daysToExpiration`, `strikePrice`, `optionType` (`call` or `put`).
- Pricing and activity: `bid`, `ask`, `lastPrice`, `volume`, `openInterest`, `volumeOpenInterestRatio`, `premium`, `underlyingPrice`, `moneyness`, `tradeTime`.
- Volatility and Greeks: `impliedVolatility`, `weightedVolatility`, `delta`, `gamma`, `theta`, `vega`.
