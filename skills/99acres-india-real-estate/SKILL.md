---
name: 99acres-india-real-estate
description: "Searches 99acres India by city and locality for rentals, paying guest rooms, homes for sale, new projects and commercial properties. Use when a user wants a linked shortlist by monthly budget, a purchase price comparison or commercial space filtered by area."
---

# Search 99acres India

Choose a workflow and save its adapted JSON as `input.json`. Use one city per run. Check the [input schema](https://apify.com/maximedupre/99acres-india-real-estate/input-schema?fpr=qn4m5w) for supported filters and values. Set a positive `maxItems` because zero or omission removes the row limit. [Pricing](https://apify.com/maximedupre/99acres-india-real-estate/pricing?fpr=qn4m5w) covers each start and each saved row.

## Compare monthly housing costs

1. Set the monthly cap in INR. Use `rent` for homes or `pg` for paying guest rooms. Apply `tenantTypes` and `furnishing` only to rentals.
2. Run the search below with the chosen input.

   ```json
   {"city":"Bangalore","localities":["Whitefield"],"listingType":"rent","bedrooms":["2"],"tenantTypes":["family"],"maxPrice":50000,"maxItems":20}
   ```

   ```json
   {"city":"Pune","listingType":"pg","maxPrice":15000,"maxItems":15}
   ```

3. Rank matching listings by monthly `price`. Show `securityDeposit` separately and preserve the wording of `brokerage` because it may be expressed in months of rent.

## Check homes and new projects against a purchase budget

1. Set the total purchase cap in INR and select the requested possession status.
2. Run the search below.

   ```json
   {"city":"Bangalore","listingType":"buy","possession":"ready-to-move","maxPrice":12000000,"maxItems":30}
   ```

3. Compare `type: listing` rows by `price`. If any row has `type: project`, read [Project prices](references/project-prices.md) before reporting project options separately.

## Find commercial space by size

1. Choose the commercial property type and enter area bounds in square feet.
2. Run the search below.

   ```json
   {"city":"Mumbai","listingType":"commercial","propertyTypes":["office-space"],"minArea":1000,"maxItems":25}
   ```

3. Separate monthly rentals (`transactionType: rent`) from total sale prices (`sale`) before ranking. Check each `areas` entry for `kind`, `value` and `unit`. Convert units before checking size and compare carpet area only with carpet area.

## Run the search

Use Bash with curl, jq and an exported `APIFY_TOKEN`. Run in a fresh working directory for each input. The [Actor](https://apify.com/maximedupre/99acres-india-real-estate?fpr=qn4m5w) runs asynchronously. Keep the run ID for [API troubleshooting](https://apify.com/maximedupre/99acres-india-real-estate/api?fpr=qn4m5w) so an interrupted poll can resume without another paid start.

```bash
set -euo pipefail
: "${APIFY_TOKEN:?Set APIFY_TOKEN}"
api=https://api.apify.com/v2
auth=(-H "Authorization: Bearer $APIFY_TOKEN")
runId=$(curl -fsS "${auth[@]}" -H 'Content-Type: application/json' \
  -X POST "$api/acts/maximedupre~99acres-india-real-estate/runs" \
  --data-binary @input.json | jq -er '.data.id')
echo "Run $runId" >&2
while true; do
  run=$(curl -fsS "${auth[@]}" "$api/actor-runs/$runId")
  status=$(jq -er '.data.status' <<<"$run")
  case "$status" in
    SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break ;;
    *) sleep 5 ;;
  esac
done
echo "$status" >&2
dataset=$(jq -er '.data.defaultDatasetId' <<<"$run")
curl -fsS "${auth[@]}" "$api/datasets/$dataset/items?format=json" -o items.json
jq 'length' items.json
```

Use `items.json` only after a successful download. For any status other than `SUCCEEDED`, report the run ID and status and flag any rows as partial. Include each shortlisted row's `title`, `locality` when available, and `url`.

## Gotchas

- A partially resolved locality list silently narrows coverage in the dataset. Check run warnings for skipped names before comparing neighbourhoods. If none resolve, correct the spelling before retrying.
- Missing prices and features are unknown. Keep unverified matches separate from those meeting every requested constraint.
