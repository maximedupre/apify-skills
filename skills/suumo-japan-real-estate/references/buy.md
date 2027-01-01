# Comparing homes for sale

## Filter to candidates

Set the values, and delete the `select` line of any limit the user did not give. For houses, add a lot size line on `landAreaMaxSqm // landAreaSqm`.

```bash
jq --argjson budget 50000000 --argjson minFloor 60 --arg plan 3LDK --arg builtSince 2000 'map(
      select(.priceYen and .priceYen <= $budget)
      | select((.floorAreaMaxSqm // .floorAreaSqm // 0) >= $minFloor)
      | select(.floorPlan // "" | contains($plan))
      | select((.buildDate // "") >= $builtSince)
    )' items.json > candidates.json
```

For a walk-time limit, add the line `| select(FILTER)` as the last line inside `map(`, where `FILTER` is the walk-time expression in the SKILL.md Gotchas. A ranged `floorPlan` such as `1LDK～3LDK` also covers the plans between its ends, so check ranged listings in `items.json` before you drop them.

## Price per m²

Compare only listings with a single price and a single area. In a range, the lowest price and the smallest area can belong to different units.

```bash
jq 'map(select(.priceYen and .floorAreaSqm and (.priceMaxYen or .floorAreaMaxSqm | not))
        | {title, url, priceYen, floorAreaSqm, yenPerSqm: (.priceYen / .floorAreaSqm | round)})
    | sort_by(.yenPerSqm)' candidates.json
```

Ranged candidates are absent from this output. Report them too, from `candidates.json`, without a price per m².

## Facts to report

Take these from `candidates.json`, where present:

- `managementFeeYen` and `repairReserveFeeYen` (condos, monthly).
- `repairReserveInitialYen` and `managementReserveInitialYen` (new condos, one-time).
- `landRights`: `所有権` is freehold; leasehold lowers the value.
- `renovation`, `availableFrom`, and `remarks`.
