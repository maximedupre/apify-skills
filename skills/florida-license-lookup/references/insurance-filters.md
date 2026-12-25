# DFS Insurance Search Filter Values

Exact menu labels required by `target: "insuranceLicenseSearch"`.

## `insuranceCategory`

Pass one of these 20 exact strings:

- `Adjuster`
- `Adjusting Firm`
- `Bail Bonds`
- `Company/MGA service staff`
- `Customer Representative`
- `Debit Agent`
- `Health`
- `Insurance Agency`
- `Legal Expense`
- `Life & Annuity`
- `Limited Lines`
- `MGA`
- `Mediator`
- `Navigator`
- `Neutral Evaluator`
- `Property & Casualty`
- `Reinsurance`
- `Surplus Lines`
- `Title`
- `Warranty`

## `insuranceCounty`

Use the exact Florida county name from the DFS Business County menu (for example `Dade`, `Broward`, `Hillsborough`, `Orange`, `Palm Beach`, `St. Johns`, `St. Lucie`), or `"Out of state"` for business addresses outside Florida. Note that DFS uses `Dade` rather than `Miami-Dade`.

## `insuranceStatus`

- `"Valid"` — active licenses only
- `"Invalid"` — inactive licenses only
- `"Both"` or omit — either status
