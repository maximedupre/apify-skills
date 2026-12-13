# Output fields

Each dataset item is one public video or Reel. Fields that Facebook does not give are left out of the item, so read every field as optional. For the full list, open the [Output tab](https://apify.com/maximedupre/facebook-page-video-downloader?fpr=qn4m5w#output) or the dataset schema in the [API tab](https://apify.com/maximedupre/facebook-page-video-downloader/api?fpr=qn4m5w).

| Field | What it holds |
| --- | --- |
| `target` | The Page or link you submitted that led to this item. |
| `page.id`, `page.delegatePageId` | Numeric Page profile ID and delegate Page ID. |
| `page.name`, `page.handle`, `page.url` | Page name, handle or slug, and home link. |
| `page.category`, `page.about`, `page.followerCount`, `page.talkingAboutCount` | Page details. |
| `page.email`, `page.website`, `page.publicLinks[]`, `page.createdDate`, `page.pictureUrl`, `page.runsAds` | Public Page contact and profile details. |
| `videoId`, `videoUrl` | Stable video ID and the Facebook watch link. |
| `mediaType` | `video` or `reel`. |
| `listingTab`, `rank` | Page tab (`videos` or `reels`) and position on it, starting at 1. Page items only. |
| `title`, `description`, `transcript` | Text of the video. `transcript` comes from captions, for videos up to about two minutes. |
| `publishedAt`, `durationSeconds` | ISO 8601 publish time and length. |
| `playCount`, `playCountRounded`, `postPlayCount` | Play counts. `playCountRounded` is `true` when Facebook rounded `playCount`. |
| `reactionCount`, `reactions.{like,love,care,haha,wow,sad,angry}`, `shareCount`, `commentCount` | Engagement counts. |
| `comments[]` | `id`, `legacyId`, `url`, `rank`, `text`, `publishedAt`, `authorId`, `authorName`, `reactionCount`, `replyCount`. Only with `includeComments`. |
| `author` | `id`, `delegatePageId`, `name`, `ownerPageId` of the poster. |
| `media.sdUrl`, `media.hdUrl`, `media.audioFileUrl`, `media.playableUrl` | Direct MP4 and M4A links, each with an `...ExpiresAt` time. |
| `media.thumbnailUrl`, `media.width`, `media.height` | Thumbnail and frame size. |
| `media.fileSizeBytes`, `media.quality`, `media.format` | Checked file details, set when `downloadFormat` is not `none`. |
