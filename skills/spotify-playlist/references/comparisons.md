# Comparison behavior

The Actor compares the current complete entry list with its previous saved complete observation for that playlist. A complete read requires tracks to be enabled and the full available list to be read successfully. `maxTracks: 0` removes the requested entry cap, but a charge limit or retrieval failure can still prevent a complete read.

The first complete read establishes a baseline when none exists. Track-disabled and partial reads do not replace the last complete observation. A previous complete observation may already exist; the API input has no field to select a baseline run. Retain datasets and compare them separately when the task requires two specific observations.

The `comparison` object groups entry occurrences:

| Field | Meaning | Position fields |
| --- | --- | --- |
| `added` | Occurrences present only in the current list | `currentPosition` |
| `removed` | Occurrences present only in the previous list | `previousPosition` |
| `moved` | Retained occurrences whose positions differ | Both |
| `unchanged` | Retained occurrences at the same positions | Both |

Each item has `trackId`; positions start at 1. Preserve occurrences rather than deduplicating by track ID. Position shifts caused by another entry's insertion or removal can appear as moves, so these groups describe differences between observations rather than the user's editing actions.

An absent `comparison` means the comparison is unavailable. It can reflect a missing baseline, incomplete collection, or failure to read saved history. Review run warnings before explaining the absence. An object with empty change groups is distinct from an absent object.
