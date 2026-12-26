# Discovery filters

These fields apply only to `target: "discover"`. Consult the [input schema](https://apify.com/maximedupre/linkedin-events/input-schema?fpr=qn4m5w) when selecting fields. Empty filter arrays impose no restriction. Within a filter array, any entry can match; different filters must all pass. Missing required details leave an event out, so narrow filters can produce an empty dataset.

| Field | Matching behavior |
| --- | --- |
| `topics` | Case-insensitive word or phrase match in title, description, or post hashtags. |
| `organizers` | Case-insensitive exact match of the published organizer name, for a company or person. |
| `industries` | Case-insensitive exact match of an organizer industry; include alternative industry names if needed. This is the organizer's industry. |
| `cities` | Case-insensitive exact match of the event's stated city. |
| `locations` | Region or two-letter country code such as `US` or `GB`, or words in the address or venue details. Use `cities` for cities. |
| `years` | Array of four-digit strings, matched against the event's UTC start year. |
| `eventTiming` | `any`, `upcoming`, `past`, `this_week`, `this_month`, or `next_three_months`. Only `any` includes unknown schedules. |
| `eventFormat` | `any`, `virtual`, `in_person`, or `hybrid`. A value other than `any` requires `includeExtraDetails: true`; format comes from the external event website and may be unavailable. |

Timing uses UTC: `this_week` spans today through the next seven calendar days (exclusive end), `this_month` ends at the next month's first day, and `next_three_months` ends three calendar months from today. Events that have already ended are excluded from these ranges; ongoing events can match.

Use this example when researching upcoming online webinars:

```json
{
  "target": "discover",
  "searchQueries": ["webinar"],
  "eventTiming": "upcoming",
  "eventFormat": "virtual",
  "includeExtraDetails": true,
  "maxItemsPerQuery": 5,
  "maxItems": 5
}
```

`maxItemsPerQuery` bounds each phrase's matches; `maxItems` still bounds the whole run. If a valid search yields no events, inspect warnings and remove restrictive filters before broadening phrases. This example illustrates filtering and does not guarantee matching events.
