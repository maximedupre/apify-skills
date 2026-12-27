# Page scan limits

- Add `country` to a page object only if the page should open from a specific country. Use a two-letter code such as `GB` for the United Kingdom. If that country is unavailable, the Actor can open the page without a country and log a notice. This choice controls page access, not where the published content comes from.
- The Actor checks clickable invites and full invite URLs shown as text on the loaded page and in visible HTTP or HTTPS frames, up to nine levels deep. A frame's title or text can appear in the result. If a link needs a click or scroll, open the public URL where the invite is visible on load and submit that URL if available.
