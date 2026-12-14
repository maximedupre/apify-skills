# Output row fields

Each dataset item is one public video, reel, or photo. All fields: [output and dataset schema](https://apify.com/maximedupre/facebook-media-downloader/api?fpr=qn4m5w).

- `facebookId`, `mediaType` (`video`, `reel`, `photo`), `sourceUrl`, `title`, `caption`, `authorName`, `authorUrl`, `publishedAt`, `thumbnailUrl`.
- `downloadUrl`, `quality`, `format`, `durationSeconds`, `expiresAt`: the main file and when its link may stop working.
- `downloadLinks[]`: every video and audio variant of the same item, with `url`, `quality`, `format`, `mimeType`, `codec`, `width`, `height`, `bitrate`, `durationSeconds`, `expiresAt`.
- `manifestUrl`: copy of the DASH manifest (MPD) in the run's key-value store, or null.
- `engagement`: `reactionCount`, `reactionCounts` (`like`, `love`, `care`, `haha`, `wow`, `sad`, `angry`), `commentCount`, `viewCount`, `playCount`, and `shareCount`. `shareCount` is a string as Facebook shows it, such as `2.4K`, so parse it before you do math.
- `topComments[]` (only with `includeTopComments`): `rank`, `text`, `authorName`, `likeCount`. It is missing when Facebook did not give the comments.

Any count or detail can be null when Facebook does not show it publicly. Treat null as unknown, not as zero.
