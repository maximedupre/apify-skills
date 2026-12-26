# Snapshot comparison

1. Keep each run's input, run metadata, dataset, and collection time in a separate directory. Compare identical input scopes and record differences in item limits or run completion before interpreting changes.
2. Join snapshots by `id`. Compare `price` only when both rows have a price and the same known `currency`; compare `status` and financial fields only when present in both rows.
3. Report newly observed IDs separately from IDs absent in the later snapshot. Absence can result from pagination, ranking changes, an item limit, partial collection, or removal from the search. It does not establish a sale or deletion.
4. Treat an explicit `status: "sold"` in a later row as the source's sale status. An open-only browse URL can omit sold listings; use a separate sold Search run when the task needs to look for sold records.
5. Deliver a change table with `id`, listing URL, both collection times, old and new values, and any scope limitations. Label first-seen time as the collection time, since the Actor does not supply a listing creation timestamp.
