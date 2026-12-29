# Growth and history

Profile rows can hold the fields below. Each is present only when Social Blade shows it, and coverage differs by platform and creator. Some Instagram profiles start with only the current day.

| Field | Content |
| --- | --- |
| `history.daily`, `history.weekly`, `history.monthly` | Dated values: `date`, plus `audience`, `views`, `uploads`, `media`, `likes`, `following`, `talkingAbout`, or `engagementRate` |
| `growth.deltas` | Change over a named `period`: `audienceDelta`, `viewsDelta`, and other `...Delta` fields. Period names differ by platform (for example `30 days`), so read them from the row |
| `growth.series` | Changes per `interval` (`week` or `month`) with a `date` |
| `projections.items` | Future `value` of a `metric` on a `date`, as published by Social Blade |

## Extract

Audience over time, as CSV for a chart:

```bash
jq -r '.[] | .platform as $p | .handle as $h | .history.daily[]? | [$p, $h, .date, .audience, .views] | @csv' items.json
```

Period changes side by side:

```bash
jq '.[] | {platform, handle, deltas: .growth.deltas}' items.json
```

## Report

- State the first and last date actually covered. Histories of different creators can start on different dates, so compare them over the shared date range.
- Label projections as Social Blade forecasts, separate from measured history.
