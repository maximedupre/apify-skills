# Building size and lot risks

## Largest building per lot

Set the budget and minimum lot size.

```bash
jq --argjson budget 80000000 --argjson minLand 100 'map(
      select(.priceYen and .priceYen <= $budget and ((.landAreaMaxSqm // .landAreaSqm // 0) >= $minLand))
      | . + {
        maxFloorSqmLow: (if .landAreaSqm and .floorAreaRatioPercent then .landAreaSqm * .floorAreaRatioPercent / 100 else null end),
        maxFloorSqmHigh: (if .landAreaSqm and .floorAreaRatioPercent then (.landAreaMaxSqm // .landAreaSqm) * (.floorAreaRatioMaxPercent // .floorAreaRatioPercent) / 100 else null end),
        maxFootprintSqmLow: (if .landAreaSqm and .buildingCoverageRatioPercent then .landAreaSqm * .buildingCoverageRatioPercent / 100 else null end),
        maxFootprintSqmHigh: (if .landAreaSqm and .buildingCoverageRatioPercent then (.landAreaMaxSqm // .landAreaSqm) * (.buildingCoverageRatioMaxPercent // .buildingCoverageRatioPercent) / 100 else null end)
      })' items.json > lots.json
```

## Reading the results

Report both `Low` and `High`: the extremes of a range can belong to different lots or zones, so a building that fits only `High` needs confirmation from the agency. All four values are ceilings, which a narrow front road and local rules can lower.

## Facts to flag

- `buildingConditionRequired: true`: the buyer must build with the seller.
- `privateRoadBurden` other than `無` (none).
- `roadFrontage`, `landCategory`, and `landCondition`.
