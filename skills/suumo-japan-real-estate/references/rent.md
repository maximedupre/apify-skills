# Rental costs and needs

## Rank by real cost

`priceYen` is the monthly rent and excludes `managementFeeYen`. Set the budget and floor plans, and delete the `select` line of any limit the user did not give.

```bash
jq --argjson budget 150000 --argjson plans '["1K","1LDK"]' 'map(select(.priceYen) | . + {
      monthlyYen: (.priceYen + (.managementFeeYen // 0)),
      depositAndKeyMoneyYen: ((.depositYen // 0) + (.keyMoneyYen // 0))
    }
    | select(.monthlyYen <= $budget)
    | select(.floorPlan | IN($plans[]))
    ) | sort_by(.monthlyYen)' items.json > shortlist.json
```

## Terms for needs

- `moveInConditions`: for example `ペット相談` pets negotiable, `二人入居可` two occupants allowed.
- `amenities`: for example `バストイレ別` separate bath and toilet, `エアコン` air conditioner, `オートロック` auto-locking entrance.

## Other move-in costs

Report `brokerageFee`, `initialCosts`, `guarantorCompany`, `tenantInsuranceCost`, and `otherCosts` as stated text. They are not part of the computed totals.
