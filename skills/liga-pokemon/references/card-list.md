# Total a card list

Each card-list row carries `quantity`. Save the dataset items to `items.json`, then run:

```bash
jq --argjson finishes '{}' '
  map(. + {unit: (
    $finishes[.searchInput] as $finish | (.finishPrices // []) as $ranges
    | if $finish == null then .priceBrl
      elif ($ranges | length) == 1 then $ranges[0].priceBrl
      else first($ranges[] | select(.finish == $finish) | .priceBrl) // null
      end)})
  | {
    totalBrl: {
      lowest:  (map((.unit.lowest  // 0) * .quantity) | add),
      average: (map((.unit.average // 0) * .quantity) | add),
      highest: (map((.unit.highest // 0) * .quantity) | add)
    },
    unpriced: map(select(.unit == null) | .searchInput),
    lines: map({searchInput, name, setCode, collectorNumber, quantity, unitAverageBrl: .unit.average,
      finishes: [.finishPrices[]? | {finish, average: .priceBrl.average}]})
  }' items.json
```

When the user knows the finish of some copies, fill `finishes` with the card list line and the finish name, such as `{"4 Charizard ex (125/197)": "Foil"}`.

- A line without a named finish is priced with `priceBrl`. Say so, and show the other ranges in `finishes` when they differ: the total can be far off for foil copies.
- A card with a single `finishPrices` entry uses it for any finish, whatever its label.
- A named finish with no matching entry among several is `unpriced`. Estimate it from the `offers` entries whose `finish` matches, label the figure as an estimate from those listings, or report the line as unpriced when there are none.
- Present `average` as the estimate, with `lowest` and `highest` as bounds. They are asking prices across languages and conditions.
- A line with no row is missing from the total. Compare the input lines with the `searchInput` values, read the log warnings, and list every missing and `unpriced` line beside the total.
- For a line that found nothing, check the card name and number: run a name search for that card and take the `name` and `collectorNumber` it shows.
- Check `setName` on each row. If a line matched the wrong set, run a name search and pass the wanted row's `url` through `"findBy": "links"`; that row has no `quantity`, so multiply it yourself.
