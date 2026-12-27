# Monitoring behavior

`monitoring` compares each match with what earlier monitoring runs saved in the same Apify account.

| Value | Returns | Use it for |
| --- | --- | --- |
| `off` (default) | All matches | One-time research |
| `newOnly` | Articles not sent before | Alerts and digests |
| `newAndChanged` | New articles, and sent ones whose title or text differs | Tracking edits |
| `newAndSeen` | All matches, each marked | A full current list with new ones flagged |

Rows from a monitoring run have `monitoringStatus`: `new`, `changed`, or `seen`.

- Memory is shared by all monitoring runs of the account, across keywords and input choices. An article sent for one keyword is not new for another, so two watches on overlapping topics take rows from each other.
- Only saved articles are remembered. New articles cut off by `maxItems` can arrive in a later run.
- `newAndSeen` saves and charges seen articles again.
