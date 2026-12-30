# Archive filters

Consult the [input schema](https://apify.com/maximedupre/telegram-media-downloader/input-schema?fpr=qn4m5w) when preparing filter fields.

| Field | Selection rule |
| --- | --- |
| `startDate` | Inclusive start date in real `YYYY-MM-DD` form. |
| `endDate` | Inclusive end date in the same form, on or after `startDate`. |
| `includeKeywords` | Case-insensitive substring match: at least one entry must occur in the post text. Each entry is one non-empty keyword or phrase. Omission or an empty array removes this filter. |
| `excludeKeywords` | Any case-insensitive substring match excludes the post, even when an include keyword matches. Entries must be non-empty. Omission or an empty array removes this filter. |
| `maxFileSizeBytes` | Positive integer; keeps files at or below this byte size. Omission removes the size filter. |

Posts without a known date are excluded when either date bound is set. Keyword filters operate on post text, not on speech, image contents, or file names. Posts with no text cannot satisfy an include keyword.

For example, to collect small photos and videos about gifts during a fixed publication window, use:

```json
{
  "target": "channel",
  "channelUrls": [{"url": "https://t.me/s/telegram"}],
  "mediaTypes": ["photo", "video"],
  "startDate": "2026-01-01",
  "endDate": "2026-06-30",
  "includeKeywords": ["gift"],
  "excludeKeywords": ["giveaway"],
  "maxFileSizeBytes": 10000000,
  "maxPostsPerChannel": 500,
  "maxMediaItems": 25
}
```

Filters narrow the inspected posts; they do not extend the archive scan to reach the requested dates. If the post scan limit ends before the window, report incomplete coverage or increase the limit within the requested budget.
