# Launch text and dates

- Quote `launchDescription` for the selected launch and `description` for the product. The Actor decodes HTML entities once in both fields and keeps punctuation from each source. For example, launch text can say `Open your .env.example & edit it.` even when the product text differs. Use the field as plain text and leave any literal entity text that remains after decoding intact.
- Group leaderboard rows by `launchDate`, the scheduled launch day. Use `createdDate` for the publication date Product Hunt supplies. If it is empty, leave it unknown. `updatedDate` reports a separate source value and may carry a time zone offset. It can precede the launch day. Preserve the source dates and use the offset when comparing update timestamps.
