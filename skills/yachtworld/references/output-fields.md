# YachtWorld output fields

Each dataset item is one boat listing. Fields that a listing does not show are left out of that item, so check that a field exists before you use it.

- Identity: `listingId` (use it to match the same boat across runs), `listingUrl`, `title`, `imageUrl`, `searchPosition` (search modes only).
- Price: `askingPrice` (number), `currency` (for example `USD`, `EUR`), `priceDrop.amount`, `priceDrop.currency`, `taxIncluded`.
- Boat: `boatType` (`power` or `sail`), `condition` (`new` or `used`), `manufacturer`, `model`, `year`, `boatClass`, `length.value` with `length.unit` (`ft` or `m`), `capacity`.
- Engines: `engines[]` with `position`, `make`, `model`, `year`, `type`, `fuelType`, `driveType`, `power.value`/`power.unit`, `hours`; also `totalPower` and `engineHours`.
- Flags: `featured`, `hasVideo`, `newArrival`, `inStock`, `salePending`.
- Seller: `location`, `sellerName`, `broker.name`, `broker.phone`, `broker.location`, `description`.
- Monitoring runs only: `monitoring.observedAt` and `monitoring.events[]`, with values `newListing`, `priceChanged`, `salePendingChanged`. One item can have more than one event.

The full field list with descriptions is on the [output tab of the Store page](https://apify.com/maximedupre/yachtworld?fpr=qn4m5w).
