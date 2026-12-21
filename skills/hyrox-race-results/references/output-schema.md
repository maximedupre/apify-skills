# HYROX Race Results Output Schema

Each dataset item represents one published participant or team result from the official HYROX timing portal. Fields that the portal does not publish for a given row are omitted rather than filled with placeholders.

## Required fields (always present)

| Field | Type | Description |
|---|---|---|
| `season` | string | Official HYROX season label (for example `24/25`, `25/26`, `26/27`), not a calendar year. |
| `eventName` | string | Exact event name shown by the timing portal (for example `2025 Valencia`). |
| `division` | string | Division label as published by the portal (for example `HYROX - Sunday`, `HYROX PRO DOUBLES - Saturday`, `HYROX - Overall`, `HYROX YOUNGSTARS 8-9 YRS`). |
| `entryName` | string | Published participant or team name. |
| `resultStatus` | string | One of `finished`, `didNotFinish`, `disqualified`, or `noResult`. |

## Optional fields (present when published)

| Field | Type | Description |
|---|---|---|
| `raceDate` | string (`YYYY-MM-DD`) | Race date, populated only when the division label includes a date (such as `HYROX - Sat, 23 May`). |
| `raceCode` | string | Portal code for one race (one division on one day, or one Overall list), taken from the result link. |
| `gender` | string | `Men`, `Women`, or `Mixed`. Populated only when the portal lists the entry under exactly one gender filter. |
| `ageGroup` | string | Published age-group category (for example `30-34`). |
| `nationality` | string | Published nationality or country code (for example `GBR`). |
| `bib` | string | Published bib number or label. |
| `resultId` | string | Portal code for one participant or team result within a single race. |
| `disqualificationReason` | string | Published reason for disqualification. |
| `overallRank` | integer (>= 1) | Published overall rank for a ranked finisher. |
| `ageGroupRank` | integer (>= 1) | Published rank within the age group. |
| `finishTime` | string | Published finish time in source format (for example `01:12:34`). |
| `runningTotalTime` | string | Published total running time in source format. |
| `transitionTime` | string | Published Roxzone Time in source format (not the sum of station splits). |
| `penalties` | string | Published penalty labels and values, keeping any station or run name shown by HYROX. |
| `stationSplits` | array (max 8) | Ordered objects: `{ stationNumber (1-8), stationName?, splitTime }`. |
| `runningLegSplits` | array (max 8) | Ordered objects: `{ legNumber (1-8), splitTime }`. |
| `sourceResultUrl` | string (URI) | Official timing portal page for this result. |

## Matching rows across runs

The HYROX portal has no whole-event code; one event spans many `raceCode` values, and shared substrings like `LR3MS4JI` are not event codes. Use `eventName` to group by event.

To deduplicate or match the same result across overlapping runs, use the composite key `(season, raceCode, resultId)`:
- `resultId` is unique only within one race, not across races or seasons.
- Combined standings (such as `Overall`) have their own `raceCode` and often append a suffix to `resultId` (for example `_AMS`), so the same athlete has distinct keys in a single-day list and an `Overall` list.
