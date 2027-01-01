# Median asking price per m²

Run this on the items of one run, which holds one area and one property type. It uses land area for land, floor area otherwise, and monthly rent plus management fee for rentals. It drops ranged listings and repeats of one home.

```bash
jq 'map(. + {size: (if .propertyType == "land" then .landAreaSqm else .floorAreaSqm end)})
    | map(select(.priceYen and .size and (.priceMaxYen or .floorAreaMaxSqm or .landAreaMaxSqm | not)))
    | unique_by([.address, .size, .floorPlan, .unitFloor])
    | map((.priceYen + (if .propertyType == "rent" then .managementFeeYen // 0 else 0 end)) / .size)
    | sort
    | {count: length, medianYenPerSqm: (if length == 0 then null
        else (.[(length - 1) / 2 | floor] + .[length / 2 | floor]) / 2 | round end)}' items.json
```
