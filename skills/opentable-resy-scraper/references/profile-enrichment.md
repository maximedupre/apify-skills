# OpenTable reviews and photos

1. Add `includeReviews: true` or `includePhotos: true` to the direct-profile input for the requested additions. Set a positive `maxReviews` or `maxPhotos` to cap each addition per restaurant; `0` requests all available items. Leaving a switch off skips its addition regardless of the limit.
2. For example, add these fields to the profile workflow's input to collect up to three reviews and two photo URLs per OpenTable restaurant:

   ```json
   {
     "includeReviews": true,
     "maxReviews": 3,
     "includePhotos": true,
     "maxPhotos": 2
   }
   ```

3. Account for the separate charge per saved review or photo URL using the main skill's pricing link before starting the run.
4. After retrieving results, read reviews from `openTable.reviews` and photo URLs from `media.imageUrls`. These additions are nested in each restaurant row, so their limits do not change the restaurant row limit.
