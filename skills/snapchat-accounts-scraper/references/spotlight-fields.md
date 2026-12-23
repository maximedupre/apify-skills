# Spotlight fields

Fields of a public profile row that hold Spotlight data.

## `spotlightContent[]`

- Identity: `id`, `mediaType` (`video` or `image`), `mediaUrl`, `previewUrl`, `postedAt`
- Text: `caption`, `title`, `hashtags[]`, `topicKeywords[]`, `aiSummary` (Snapchat's summary of a video post)
- Counts: `viewCount`, `likeCount`, `shareCount`, `recommendationCount`, `commentCount`
- Media: `durationSeconds`, `width`, `height`, `soundName`
- Attachments: `place` (`name`, `category`, `url`), `lens` (`name`, `url`)
- `creator`: `username`, `displayName`, `profileUrl`, `profileImageUrl`
- `comments[]`: `id`, `text`, `postedAt`, `likeCount`, `replyCount`, `author.displayName`

## `videoTranscripts[]`

Spoken words, only for posts where Snapchat provides them: `contentId` (matches `spotlightContent[].id`) and `text`.
