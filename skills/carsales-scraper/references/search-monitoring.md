# Search monitoring

Monitoring applies to search URLs and `findBy: "searches"`, rather than direct detail URLs or listing numbers. It retains observations in the named Apify key-value store `carsales-scraper-monitoring`, record `HISTORY`. Keep that store available between runs; a new account or cleared history starts a new baseline.

The first successful observation establishes history. Later rows include retained observations and price changes within the selected window, plus supported search departures. Current listings can be returned even when unchanged; select report entries using `firstObservedAt`, nonempty `priceChanges`, or `searchDeparture` rather than treating every returned row as a new event.

Choose `monitorWindow` according to the report:

| Value | Meaning |
| --- | --- |
| `previousRun` | Since the previous successful observation of the same search |
| `today` | Since midnight in Australia/Sydney, including daylight saving |
| `24h`, `6h`, `3h` | Rolling observation window |

Keep the search URL or query and vehicle filters identical between observations because they define the search scope. Run monitoring sequentially so concurrent runs do not overwrite shared history.

Interpret these output fields:

- `monitoring.firstObservedAt`: when this Actor first observed the listing in the search; it is not the Carsales publication date.
- `monitoring.observations`: retained observation timestamps and prices when supplied. History starts with this Actor's observations, not the ad's original history.
- `monitoring.priceChanges`: changes in the selected window, with previous/current prices and observation times. A comparable change needs numeric amounts with the same currency and price basis.
- `monitoring.searchDeparture`: last-seen and comparison timestamps with the listing's last saved details. Departure means it left this search; it does not prove a sale or deletion.

A failed, capped, or source-cut-off search cannot establish a departure. The workflow's example cap keeps the initial run small but limits coverage. For departure reporting, use a sufficiently narrow search and a listing cap that permits complete collection; omit `maxListings` or use `0` only after considering cost. Treat log warnings and run limits as coverage evidence when presenting monitoring results.
