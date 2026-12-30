# Content options

Choose these fields using the [input schema](https://apify.com/maximedupre/webpage-diff-checker/input-schema?fpr=qn4m5w).

| Field | Selection and effect |
| --- | --- |
| `comparisonType` | `visibleText` compares visible text; `html` compares HTML and may produce markup in the content differences. |
| `contentScope` | `wholePage`, `mainContent`, or `articleContent`. Main content requires `main` or `[role=main]` markup; article content requires `article`. Confirm the target has that markup before narrowing scope. |
| `excludedPageParts` | Unique entries from `headers`, `navigation`, `sidebars`, `footers`, `popups`, `forms`. Popup removal relies on dialog or popover markup, so unmarked cookie banners may remain. |
| `excludedPatterns` | Valid regex strings to remove matching content before comparison. At most 100 patterns, each 1–500 characters. JSON requires escaped backslashes. Dates and counters remain unless explicitly excluded. |
| `urls[].websiteAccessCountry` | Optional country code from the schema, such as `US` or `GB`. If unavailable, access falls back to no country; language or regional content is not guaranteed. |

For example, after confirming that the target has main-content markup, this input removes common page furniture and a known timestamp pattern:

```json
{
  "urls": [{"url": "https://example.com/", "websiteAccessCountry": "US"}],
  "monitorName": "focused-content",
  "comparisonType": "visibleText",
  "contentScope": "mainContent",
  "excludedPageParts": ["headers", "navigation", "footers"],
  "excludedPatterns": ["Updated at [0-9:-]+"],
  "resultMode": "changedOnly"
}
```

The example URL is a placeholder for a page with the required section. A missing section yields no page row and keeps the previous baseline. Prefer `wholePage` until the target markup is known.

Content scope and regex exclusions affect compared content. Metadata and links still come from the full page after page-part exclusions; narrowing content scope does not isolate those outputs to the selected section.
