# Market cap and listing currency

- `marketCap` is the Stocktwits amount for the listed symbol in full units. Keep the ticker suffix and exchange when two rows share a company title.
- Report a null `marketCap` as unavailable and exclude it from calculations.
- Show the amount with `marketCapCurrency` when present. The Actor includes this code when matching Stocktwits fundamentals and quote data confirm the listing currency.
- Label an amount with no currency code as currency unconfirmed. Keep it out of currency-normalized comparisons until the currency is verified. For example, when a Toronto listing reports CAD and a New York listing reports USD, convert to a common currency before calculating a difference or ratio.
