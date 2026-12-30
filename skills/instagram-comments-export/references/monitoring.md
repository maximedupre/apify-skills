# Comparing comment observations

Each saved comment and nested reply has `monitoring` fields. The Actor keeps earlier successful readings by comment `id` in the named key-value store `instagram-comments-export-history`. Separate runs of this Actor share that baseline within the same Apify account; it is not scoped to one dataset or input.

| Field | Meaning |
| --- | --- |
| `observedAt` | UTC time of the current successful reading. |
| `previousObservedAt` | Time of the previous successful reading, omitted on first observation. |
| `events` | `new`, `textChanged`, `likesChanged`, or `repliesChanged`; an empty array means no tracked change was found. |
| `previousText` | Earlier text when text changed, if it existed. |
| `previousLikeCount` | Earlier like count when likes changed. |
| `previousReplyCount` | Earlier reply count when both readings had a count and it changed. |

A limited run samples comments rather than watching every comment. A missing comment can reflect ranking, limits, filters, or source availability; it does not prove deletion. Likewise, an absent reply count does not establish zero replies. Compare the returned observations and report those sampling limits with the changes.

For text edits on older comments, include those comments in the next collection: a recent `postedAfter` filter can exclude them because it filters the original posting date.
