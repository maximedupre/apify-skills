# Count comparisons

Use the later row's `countComparison.observedAt` as the current observation time. For each metric, subtract `previousCount` from the corresponding current count and use that metric's `previousObservedAt` as the start of its interval.

| Prior observation in `countComparison` | Current count in the video row |
|---|---|
| `views` | `viewCount` |
| `likes` | `likeCount` |
| `comments` | `commentCount` |

A saved video row can exist even if the Actor failed to save its counts for future lookups. Each metric can also have a different prior observation. For each metric, check that its `previousObservedAt` matches the requested baseline and that `observedAt` matches the requested endpoint at the user's requested precision. For example, a Wednesday observation misses a Monday baseline even if both are in the same week. State the actual observation times when available. If either endpoint fails to match, or the observations cannot support a change, mark the requested comparison unavailable and give the reason. Describe valid changes at the precision YouTube supplies.
