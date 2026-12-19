# Output fields

Active Stories and Highlight Stories share the same dataset row shape. Optional fields appear only when Instagram provides them.

## Core fields

| Field | Type | Description |
| --- | --- | --- |
| `storyId` | string | Stable ID for the Story. |
| `shortcode` | string, optional | Instagram shortcode when available. |
| `postedAt` | string | Posting timestamp in ISO 8601 date-time format. |
| `expiresAt` | string, optional | Story expiry timestamp in ISO 8601 date-time format. |
| `hasAudio` | boolean, optional | Whether the Story has audio. |
| `isPaidPartnership` | boolean, optional | Whether Instagram marks the Story as a paid partnership. |

## Owner and Highlight

| Field | Type | Description |
| --- | --- | --- |
| `owner.username` | string | Username of the Story owner. |
| `owner.accountId` | string | Stable account ID of the Story owner. |
| `owner.displayName` | string, optional | Display name of the Story owner. |
| `owner.profileImageUrl` | string, optional | Profile image URL of the Story owner. |
| `owner.isVerified` | boolean, optional | Whether the owner account is verified. |
| `highlight.id` | string | Highlight ID. Present only on Highlight Story rows. |
| `highlight.title` | string, optional | Highlight title. Present only on Highlight Story rows. |

## Media

| Field | Type | Description |
| --- | --- | --- |
| `media.type` | string | Either `image` or `video`. |
| `media.url` | string | Main source-hosted media URL. |
| `media.urlExpiresAt` | string, optional | Expiry timestamp for `media.url`. |
| `media.width` | integer, optional | Main media width in pixels. |
| `media.height` | integer, optional | Main media height in pixels. |
| `media.durationSeconds` | number, optional | Video length in seconds. |
| `media.variants` | array, optional | Additional media variants (`url`, `urlExpiresAt`, `width`, `height`). |

## Links, mentions, hashtags, music, stickers, and sponsors

| Field | Type | Description |
| --- | --- | --- |
| `links` | array, optional | Attached links (`url`). |
| `mentions` | array, optional | Mentioned accounts (`username`, `displayName`, `profileImageUrl`, `position.{x,y}`). |
| `hashtags` | array, optional | Hashtag stickers (`name` without `#`, `position.{x,y}`). |
| `music` | object, optional | Story audio (`title`, `artist`). |
| `stickers` | array, optional | Sticker elements (`type`, `position.{x,y}`). |
| `sharedMedia` | array, optional | Shared media items (`id`, `type`, `position.{x,y}`). |
| `sponsorTags` | array, optional | Paid partnership sponsors (`username`, `accountId`, `displayName`). |
