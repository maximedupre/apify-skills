# Saved Cian links

## Individual offer links

Extract the numeric offer IDs from the paths of the supplied offer links. Compare that set with the dataset's `offerId` values and report missing IDs as unreturned. A missing row does not establish that the offer was removed.

## Search links

Use a `/cat.php` result URL. The Actor starts at page 1 regardless of the copied page number. It skips invalid links and rejects the input if no valid links remain. When results are missing, check the run log for skipped links.

## Daily suburban rental search links

For Cian `/cat.php` URLs with `deal_type=rent`, `offer_type=suburban`, and `type=2`, keep the Cian region parameter. The Actor needs it to save offers and uses the first region when several are present.

These links accept indexed district, metro, and street filters, price bounds, sort, currency, and engine version. If the copied link has an unsupported filter, use the [input schema](https://apify.com/maximedupre/cian-real-estate/input-schema?fpr=qn4m5w) to rebuild the search in `search` mode when it can represent the required filters. If a required filter cannot be represented, report the limitation before running a broader search.
