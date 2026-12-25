# Output Shapes and Profile Filters

Reference for `instagram-engagement-scraper` dataset row fields and profile filter inputs. For the full input schema, see the [Input schema](https://apify.com/maximedupre/instagram-engagement-scraper/input-schema?fpr=qn4m5w).

## Contents

- [Profile Filters](#profile-filters)
- [Profile Row (`recordType: "profile"`)](#profile-row-recordtype-profile)
- [Post or Reel Row (`recordType: "post"` or `"reel"`)](#post-or-reel-row-recordtype-post-or-reel)
- [Comment Row (`recordType: "comment"`)](#comment-row-recordtype-comment)
- [Liker Row (`recordType: "liker"`)](#liker-row-recordtype-liker)

## Profile Filters

These inputs apply only when `resultType` is `"profiles"`:

- `profileSource`: `"direct"` (default), `"followers"`, or `"following"`.
- `sampleDepth`: integer >= `1` (default `12`). Recent feed posts and Reels sampled per profile.
- `minFollowers`, `maxFollowers`: integer >= `0`.
- `minEngagementRate`: decimal string such as `"2.5"` for 2.5%.
- `accountTypes`: array of `"personal"`, `"business"`, `"creator"`.
- `businessCategories`: array of category strings, such as `["Digital creator", "Clothing (Brand)"]`.
- `verifiedStatus`: `"any"` (default), `"verified"`, or `"unverified"`.
- `maxDaysSinceLastPost`: integer >= `0`.
- `contactInfoFilter`: `"any"` (default), `"has_email"`, `"has_external_url"`, or `"has_any_contact"`.
- `profileKeywords`: array of keywords matched against username, full name, or biography.
- `excludePinnedPosts`: boolean (default `false`).

## Profile Row (`recordType: "profile"`)

- Identity: `id`, `username`, `profileUrl`, `fullName`, `biography`, `profilePictureUrl`, `isVerified`, `accountType`, `businessCategory` (optional).
- Counts: `followersCount`, `followingCount`, `postsCount`.
- Contact: `externalUrl` (optional), `bioLinks[]` (`title`, `url`), `publicEmail` (optional).
- Discovery provenance (when `profileSource` is `"followers"` or `"following"`): `seedUsername`, `relationshipType` (`"follower"` or `"following"`).
- Sample and engagement:
  - `contentMix`: `feedPostsSampled`, `reelsSampled`.
  - `engagement`: `engagementRate`, `averageLikes`, `medianLikes`, `averageComments`, `medianReelViews` (optional), `viewsToFollowersRatio` (optional).
  - `feedEngagement`: `per1000Followers` (optional).
  - `reelsEngagement`: `per1000Followers` (optional), `per1000Views` (optional).
  - `activityRecency`: `daysSinceLastPost`, `daysSinceLastReel`, `recentReelsCount`.

## Post or Reel Row (`recordType: "post"` or `"reel"`)

- Media: `id`, `shortcode`, `url`, `mediaType` (`"image"`, `"video"`, `"carousel"`, or `"reel"`), `caption`, `hashtags[]`, `publishedAt` (ISO 8601 UTC), `isPinned`.
- Metrics: `likesCount`, `commentsCount`, `playCount` (optional), `videoDurationSeconds` (optional), `hasAudio` (optional).
- Owner: `owner.id`, `owner.username`, `owner.fullName`, `owner.profileUrl`, `owner.isVerified`.

## Comment Row (`recordType: "comment"`)

- Comment: `id`, `postShortcode`, `postUrl`, `text`, `publishedAt` (ISO 8601 UTC), `likesCount`, `repliesCount`.
- Author: `author.id`, `author.username`, `author.fullName`, `author.profileUrl`, `author.isVerified`.
- Replies (when `includeReplies` is `true`): `replies[]` with `id`, `text`, `publishedAt`, `likesCount`, and `author` (`id`, `username`, `fullName`, `profileUrl`, `isVerified`).

## Liker Row (`recordType: "liker"`)

- Liker: `id`, `postShortcode`, `postUrl`, `username`, `fullName`, `profileUrl`, `profilePictureUrl`, `isVerified`, `isPrivate`.
