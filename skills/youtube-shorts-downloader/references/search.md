# Search channels or hashtags

Replace the keyword input with one of these inputs. Use full channel URLs with or without the Shorts tab path.

```json
{"findBy":"channels","channelUrls":[{"url":"https://www.youtube.com/@ZachKing/shorts"}],"maxItems":3}
```

Use one hashtag per entry without spaces or slashes.

```json
{"findBy":"hashtags","hashtags":["#sourdough"],"maxItems":3}
```

Repeated keywords, equivalent channel tab paths and hashtags with or without the leading hash share their respective search limits. A Short can count toward several searches but appear only once. Attribute it to the first search recorded in `discoveryInput.keyword`, `discoveryInput.channelUrl` or `discoveryInput.hashtag`. A missing row for a later search cannot establish that the Short was absent from that search.

Treat `rank` as the position among distinct Shorts for that search before filtering, starting at 1. Preserve gaps when reporting search order.
