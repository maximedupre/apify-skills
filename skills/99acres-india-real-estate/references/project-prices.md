# Project prices

A project can match when only part of its price range overlaps the budget. It consumes one row of the shared result limit regardless of how many unit types it contains.

1. For each project, keep its title, URL and `builderName` alongside each matching entry in `unitTypes`.
2. Compare the entry's `minPrice` and `maxPrice` in INR with the requested interval. Exclude disjoint ranges. Label overlapping ranges as fully within budget or partially within budget. Mark incomplete ranges as unverified when a missing endpoint prevents classification.
3. Show the unit type and price range together. For example, with a ₹12 million cap, a ₹10–14 million range is a partial match. Verify individual availability on the project page before claiming a specific home is available.
