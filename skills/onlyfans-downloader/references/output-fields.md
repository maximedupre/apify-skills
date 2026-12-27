# Output fields

Read this when you need a row field that SKILL.md does not name. Fields that a row type does not use are `null` (or `[]` for arrays).

| Field | Row types | Meaning |
| --- | --- | --- |
| `resultType` | all | `media`, `textPost`, or `lockedPost`. |
| `target` | all | The submitted target that led to this row. |
| `profileUsername` | all | The creator's OnlyFans username. |
| `profileDisplayName` | all | The creator's display name, or `null`. |
| `profileId` | all | The creator's source ID, or `null`. |
| `profileUrl` | all | The creator's profile URL. |
| `profileAvatarUrl` | all | The creator's avatar URL, or `null`. |
| `profileVerified` | all | `true` when OnlyFans marks the creator as verified, or `null`. |
| `postId` | all | The post's source ID. Can be `null` on a `media` row. |
| `postUrl` | all | The post's OnlyFans URL. Can be `null` on a `media` row. |
| `postPosition` | all | The post’s position in the selected order for this target, starting at 1. Media from the same post share the position. Omitted for a direct post target. |
| `postText` | all | The post text in the chosen `textFormat`, or `null`. Often `null` on a `lockedPost` row. |
| `publishedAt` | all | The post's date-time, or `null`. |
| `likesCount` | all | The post's like count, or `null`. |
| `linkedUserIds` | all | Source IDs of users linked in the post. |
| `mentionedUserIds` | all | Source IDs of users mentioned in the post. |
| `isPinned` | all | `true` when the creator pinned the post. Left out when OnlyFans does not show it. |
| `mediaId` | `media` | The media item's source ID. |
| `mediaType` | `media` | `photo`, `video`, `audio`, or `unknown`. |
| `mediaUrl` | `media` | The source-hosted media file URL. |
| `mediaUrlExpiresAt` | `media` | When `mediaUrl` expires. Left out when it has no expiry. |
| `thumbnailUrl` | `media` | The thumbnail URL, or `null`. |
| `thumbnailUrlExpiresAt` | `media` | When `thumbnailUrl` expires. Left out when it has no expiry. |
| `durationSeconds` | `media` | Media length in seconds, or `null`. |
| `width`, `height` | `media` | Media size in pixels, or `null`. |
| `mediaVariants` | `media` | Distinct additional versions of the same media, excluding the main media URL and thumbnail URL: `url`, `height`, and `urlExpiresAt`. `[]` when there are none. |
| `lockedMedia` | `lockedPost` | Locked media in the post: `mediaType` (`photo`, `video`, `audio`, or `unknown`) and `count`. `[]` when OnlyFans does not show them. |

Example `lockedPost` row (shortened):

```json
{
  "resultType": "lockedPost",
  "profileUsername": "lifeover40",
  "postId": "442261506",
  "postUrl": "https://onlyfans.com/442261506/lifeover40",
  "publishedAt": "2022-11-02T15:41:48+00:00",
  "likesCount": 69,
  "isPinned": false,
  "mediaUrl": null,
  "lockedMedia": [{ "mediaType": "audio", "count": 1 }]
}
```
