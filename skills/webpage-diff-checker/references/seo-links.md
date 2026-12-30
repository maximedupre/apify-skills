# SEO and link interpretation

`metadataChanges` contains objects with `kind`, `name`, and optional `before` and `after` strings. A missing `before` means an addition; a missing `after` means a removal. Handle absent keys rather than assuming empty strings.

| `kind` | What to review |
| --- | --- |
| `title`, `description` | Search-facing page title and description changes. |
| `canonical`, `hreflang`, `robots` | Canonical targets, language alternates, and indexing directives. |
| `openGraph` | Social preview metadata. |
| `jsonLd`, `microdata`, `rdfa` | Semantic data changes; the values are strings and can contain serialized structures. |

`linkChanges` contains `addedInternal`, `removedInternal`, `addedExternal`, and `removedExternal` URL arrays. Internal means the same origin as the final page URL. Link fragments are removed, and repeated links are deduplicated. A removed link is evidence of a changed page link set, not proof that its target is broken.

A useful report groups changes by `requestedUrl`, includes `finalUrl` for redirects, then lists metadata before/after values and link additions/removals. An illustrative change object is:

```json
{"kind": "description", "name": "description", "before": "Earlier description", "after": "Revised description"}
```

Baseline rows have no prior comparison. Empty metadata or link arrays on a baseline are not evidence that the page lacks metadata or links. Later empty arrays mean no differences were detected for those groups in that successful comparison.
