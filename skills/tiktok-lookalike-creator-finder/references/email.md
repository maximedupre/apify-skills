# Public email checks

Use `emailFilter: "public"` for addresses from bios, captions or linked pages. For bio-only requests use `"bio"` and keep addresses whose `locations` include `bio`. The default `"any"` allows creators without email. `requireContact` checks for a bio link.

Read `validFormat` for syntax and `hasMxRecords` for domain mail records. Neither confirms delivery. Label `roleInbox: true` as a possible shared inbox.
