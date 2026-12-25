# Output fields reference

Every dataset item has `rowType` (`"comment"` or `"postCommentCount"`) and `reelUrl`. Optional fields are omitted when Instagram does not provide them.

## Comment row (`rowType: "comment"`)

Returned when `resultType` is `"comments"`.

| Field | Type | Notes |
| --- | --- | --- |
| `rowType` | string | `"comment"` |
| `commentId` | string | Stable Instagram comment ID |
| `commentUrl` | string | Direct URL to the comment |
| `text` | string | Top-level comment text |
| `createdAt` | string | ISO 8601 UTC timestamp |
| `reelUrl` | string | Post or Reel URL |
| `likeCount` | integer | Comment like count |
| `replyCount` | integer | Replies under this comment (`0` if none; included even when `includeReplies` is `false`) |
| `reportedCommentCount` | integer | Total comments Instagram reports for the post or Reel |
| `isPinned` | boolean | `true` when marked pinned; omitted otherwise |
| `isEdited` | boolean | Current edited flag (not edit history) |
| `status.isCovered` | boolean | Whether Instagram marks the comment as covered |
| `media[]` | array | Attached media (`type`, `url`, `urlExpiresAt`) |
| `commenter` | object | `username`, `accountId`, `displayName`, `isVerified`, `isPrivate`, `profileImageUrl`, `profileImageUrlExpiresAt`, `biography`, `externalUrls[]`, `followerCount`, `followingCount`, `accountType` (`personal`, `business`, `creator`) |
| `reel` | object | `id`, `createdAt`, `caption`, `captionIsEdited`, `likeCount`, `repostCount`, `owner` (`username`, `accountId`, `displayName`) |
| `replies[]` | array | Present only when `includeReplies` is `true`; items have `commentId`, `text`, `createdAt`, `likeCount`, `isEdited`, `commenter` (same profile fields as top-level `commenter`) |
| `likers[]` | array | Present only when `includeCommentLikers` is `true`; items have `username`, `accountId`, `displayName`, `profileImageUrl`, `profileImageUrlExpiresAt`, `isVerified`, `isPrivate` |

## Post comment count row (`rowType: "postCommentCount"`)

Returned when `resultType` is `"postCommentCounts"`.

| Field | Type | Notes |
| --- | --- | --- |
| `rowType` | string | `"postCommentCount"` |
| `reelUrl` | string | Post or Reel URL |
| `reportedCommentCount` | integer | Total comments Instagram reports for the post or Reel |
| `reel` | object | Same `reel` context object as in comment rows |
