# Wattpad Filters, Genres, and Change Tracking

Reference values for `wattpad` story discovery filters and `monitorChanges` runs. For the full input schema, see the [input schema tab](https://apify.com/maximedupre/wattpad/input-schema?fpr=qn4m5w).

## Genres and categories (`genresOrCategories`)

Use these exact strings with `storyMethod: "browseGenreOrCategory"`:

- `Romance`, `Science Fiction`, `Fantasy`, `Humor`, `Paranormal`, `Mystery / Thriller`, `Horror`, `Adventure`, `Historical Fiction`, `Teen Fiction`, `Fanfiction`, `Poetry`, `Short Story`, `General Fiction`, `ChickLit`, `Action`, `Vampire`, `Werewolf`, `Spiritual`, `Non-Fiction`, `Classics`, `Random`

## Language codes (`language`)

Omit `language` or pass `"all"` to search all 57 languages. Common codes:

- `en` (English), `es` (Spanish), `fr` (French), `de` (German), `pt` (Portuguese), `pt_BR` (Portuguese Brazil), `it` (Italian), `pl` (Polish), `id` (Indonesian), `tl` or `fil` (Tagalog), `tr` (Turkish), `ru` (Russian), `ar` (Arabic), `vi` (Vietnamese), `zh` (Chinese), `zh_TW` (Chinese Taiwan), `ja` (Japanese), `ko` (Korean), `hi` (Hindi), `"11"` (Other)

## Story change tracking (`compareFields` and `monitoring`)

When `monitorChanges: true`, `compareFields` accepts either `["all"]` alone or any subset of:

- `title`, `description`, `coverUrl`, `tags`, `categories`, `language`, `completionStatus`, `maturity`, `accessStatus`, `chapters`, `publication`

Read, vote, and comment counts do not trigger metadata edits. Each story row includes a `monitoring` object with `changeType` (`new`, `changed`, `unchanged`, `returning`, or no-longer-matching after a full successful check of the same scope), `firstObservedAt`, `lastObservedAt`, `comparedAt`, and `changes.before` / `changes.after`.
