# Interpret review topics

Rank entries in `reviewAnalysis.themes` with `kind` equal to `1-2` by `mentionCount`. Each count measures distinct reviews mentioning that topic. A review can cover several topics, so adding counts can overstate the number of complaints.

For each leading `theme`, find entries in `reviews` with matching `topics` and a `rating` of 1 or 2. Check the text for the actual complaint before citing `reviewUrl`. A keyword match alone cannot establish what went wrong.

Report the number of returned reviews alongside `reviewAnalysis.sample.availableReviewCount` and include any `sample.limitation`. Yelp orders the sample by relevance, so it cannot establish a recent trend.
