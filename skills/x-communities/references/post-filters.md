# Post filters

These apply to `resultType: "posts"`, in both feed and keyword search. A post must pass every filter you set. Omit a field to skip it.

| Field | Keeps posts |
| --- | --- |
| `postDateFrom`, `postDateTo` | published inside this range, `YYYY-MM-DD`, UTC, both ends included |
| `postLanguages` | in any of these X language codes, such as `["en"]` |
| `postMedia` | `all` (default), `images`, `videos`, `gifs`, `anyMedia`, `links`, or `noMedia` (no photo, video, or GIF; links allowed) |
| `minPostLikes`, `minPostViews`, `minPostReplies`, `minPostReposts` | with at least this count |
| `postAuthorVerification` | by authors who are `any` (default), `verified`, `unverified`, or `blue` (blue mark only) |

## Speed

For a recent window, use `latest` order with `postDateFrom`: the run stops once posts get older than that date. With `top` order it cannot stop early.

## Example: popular English posts of one month

```json
{
  "resultType": "posts",
  "communityList": ["1493446837214187523"],
  "postFeed": "latest",
  "postDateFrom": "2026-11-01",
  "postDateTo": "2026-11-30",
  "postLanguages": ["en"],
  "minPostLikes": 20,
  "maxItems": 100
}
```
