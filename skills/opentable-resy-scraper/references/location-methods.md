# Location methods for restaurant research

Choose one method per run. Use the [input schema](https://apify.com/maximedupre/opentable-resy-scraper/input-schema?fpr=qn4m5w) for additional filters and ranges.

| Need | Method and item field | Platforms |
| --- | --- | --- |
| Nearby venues around a point | `coordinates`, `locations` | Both |
| An area with city context | `area`, `areas` | OpenTable |
| Near a street address | `address`, `addresses` | OpenTable |
| Resolve restaurant names in cities | `nameCity`, `restaurantNames` | OpenTable, clear matches only |
| Browse an explicit Resy city | `cityPages`, `cityPages` | Resy |

## Construct and verify the search

1. Select the matching input shape below and set the requested locations. Each string in a list is a single complete location, including any commas:

   ```json
   {"targetType":"coordinates","locations":[{"latitude":42.9634,"longitude":-85.6681}],"radiusKm":5,"platform":"both","maxItems":10}
   ```

   ```json
   {"targetType":"area","areas":["West Village, New York, NY"],"platform":"opentable","maxItems":10}
   ```

   ```json
   {"targetType":"address","addresses":["20 W 34th St, New York, NY"],"platform":"opentable","radiusKm":2,"maxItems":10}
   ```

   ```json
   {"targetType":"nameCity","restaurantNames":[{"name":"Le B","city":"New York"}],"platform":"opentable","maxItems":1}
   ```

   ```json
   {"targetType":"cityPages","cityPages":[{"url":"https://resy.com/cities/ny"}],"platform":"resy","resyCityScope":"city","maxItems":10}
   ```

2. For `cityPages`, use complete Resy city page URLs. To read URLs from a list file, replace an entry with `{"requestsFromUrl":"https://example.com/resy-city-pages.txt"}`, using an actual readable HTTP or HTTPS list file. An unreadable list file produces a warning while other entries continue.
3. Add `query` or `cuisine` for location searches and city pages when relevant. Resy cuisine labels must match that city's cuisine filter. Use `radiusKm` for city, area, address, or coordinate searches when a distance boundary matters. `resyCityScope: "nearby"` broadens Resy city search and city page scope to nearby cities.
4. Follow the main skill's run protocol. Review matched-location messages and warnings alongside venue addresses and coordinates. An unclear city match should be resolved through a more explicit location or known venue URL, rather than assuming a returned search label proves venue location.
