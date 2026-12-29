# Ranking choices

| `rankingPlatform` | Metric field | Values (first is the default) |
| --- | --- | --- |
| `youtube` (default) | `youtubeRankingMetric` | `subscribers`, `views`, `videos` |
| `tiktok` | `tiktokRankingMetric` | `followers`, `likes`, `following`*, `videos`* |
| `instagram` | `instagramRankingMetric` | `followers`, `posts`, `following`*, `engagement-rate`* |
| `facebook` | `facebookRankingMetric` | `likes`, `talking_about` |
| `twitch` | none | ranks by followers |

\* Returns up to five creators and accepts only `"rankingDirection": "desc"`.

`rankingDirection` is `desc` (highest first, default) or `asc` (lowest first).

YouTube only filters, which can be combined. Other platforms ignore them, so tell the user when they ask for a country or category ranking elsewhere.

| Field | Values |
| --- | --- |
| `rankingCountry` | Two-letter country code, or `global` (default) |
| `rankingCategory` | `all` (default), `games`, `entertainment`, `people`, `animals`, `film`, `music`, `sports`, `tech`, `howto`, `news`, `education`, `comedy`, `nonprofit`, `autos`, `travel` |
| `rankingContentType` | String: `""` (everyone, default), `"false"` (hide made for kids), `"true"` (only made for kids) |

Example of a non-YouTube ranking:

```json
{
  "resultType": "ranking",
  "rankingPlatform": "tiktok",
  "tiktokRankingMetric": "likes",
  "maxItems": 10
}
```
