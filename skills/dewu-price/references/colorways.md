# Add the other colorways

The `colorways` list has only an ID, color, and image for each colorway, so the full data needs a second run.

1. Keep the first rows and write an input with only the IDs that you do not have yet. `colorways` can include a product that you already fetched:

   ```bash
   cp items.json first-items.json
   jq '{findBy: "dewuProduct",
     dewuProducts: (([.[].colorways[]?.productId] | unique) - map(.productId))}' first-items.json > input.json
   jq '.dewuProducts | length' input.json
   ```

2. If the count is 0, stop here: `items.json` is already complete. Otherwise tell the user how many more products will be billed.
3. Run the Actor with this `input.json`, as "Run the Actor" in `SKILL.md` describes.
4. Merge both runs, because the second run replaced `items.json`:

   ```bash
   jq -s 'add | unique_by(.productId)' first-items.json items.json > all-items.json
   mv all-items.json items.json
   ```
