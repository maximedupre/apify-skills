---
name: naver-blog
description: "Collects public Naver Blog posts and blogger profiles with an Apify Actor: full text, counts, comments, tagged places, subscribers and visitors. Use when researching Korean blog reviews or opinions by keyword, monitoring a keyword for new posts, vetting Korean bloggers or influencers, archiving a blog, or reading comments on blog.naver.com posts."
---

# Naver Blog Scraper

Runs the [Naver Blog Scraper](https://apify.com/maximedupre/naver-blog?fpr=qn4m5w) Actor, which reads public Naver Blog content without a Naver login or API key. It needs the `APIFY_TOKEN` environment variable. Runs cost money on the user's Apify account.

## Run the Actor

Every use case uses these steps with its own `input.json`.

1. Write `input.json`. Always set `maxItems`: a run without it, or with `0`, saves every available row.
2. Start the run. `maxTotalChargeUsd` caps what the run can charge; set it to the user's budget. A run that reaches the cap stops with fewer rows.

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~naver-blog/runs?maxTotalChargeUsd=1" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     --data @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId`.
3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the rows. Do this for every terminal status, because a run that stopped early keeps the rows it saved.

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. Check for problems before reporting. `SUCCEEDED` does not prove the rows are complete: an invalid input also succeeds, with zero rows and the reason in `data.statusMessage`. Missing blogs, unreadable posts, and partial details are reported only in the run log.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>/log" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

All input fields are on the [input schema tab](https://apify.com/maximedupre/naver-blog/input-schema?fpr=qn4m5w), and other ways to call the Actor are on the [API tab](https://apify.com/maximedupre/naver-blog/api?fpr=qn4m5w).

Choose the use case:

- Opinions or reviews about a topic: [Research a topic](#research-a-topic)
- Only posts not collected before: [Monitor a keyword](#monitor-a-keyword)
- Which bloggers to work with: [Vet bloggers](#vet-bloggers)
- One blog's posts: [Collect a blog's archive](#collect-a-blogs-archive)
- Known post links and reader reactions: [Read chosen posts and comments](#read-chosen-posts-and-comments)

## Research a topic

For market, product, restaurant, or travel research from what bloggers write.

1. Turn the topic into Korean keywords, since Naver Blog content is mostly Korean. Put a phrase in double quotes to search for that exact phrase.
2. Run with:

   ```json
   {
     "resultType": "posts",
     "findPostsBy": "keywords",
     "keywords": ["서울 맛집"],
     "searchOrder": "relevance",
     "startDate": "2026-01-01",
     "maxItems": 30
   }
   ```

   `searchOrder` is `relevance`, `newest`, or `both`. Dates are optional.
3. Analyze `text`, `likeCount`, `commentCount`, `hashtags`, and `places` (name, address, coordinates). Cite each finding with the post `url`.
4. Separate paid content before summarizing opinions. `affiliateDisclosure` and `selfPaidClaim` hold only Naver's own affiliate and receipt-verified banners. A post with neither can still be sponsored, so also read `text` for sponsorship wording such as `협찬` or `원고료`.

`maxItems` is the total across all keywords, filled in keyword order. To give each keyword its own share, start one run per keyword.

## Monitor a keyword

For checking a keyword again and again and getting only unseen posts.

1. Run with:

   ```json
   {
     "resultType": "posts",
     "findPostsBy": "keywords",
     "keywords": ["제주 카페"],
     "searchOrder": "newest",
     "newPostsOnly": true,
     "startDate": "2026-12-01",
     "maxItems": 50
   }
   ```

   Set `startDate` shortly before the last complete check (step 3), so the run does not page through old posts. For the first check, set it to the oldest date the user cares about.
2. Report the returned rows as new, including rows from a run that did not succeed, since a later run does not return them again.
3. Decide whether the check is complete. It is complete only when all of these hold:
   - `data.status` is `SUCCEEDED` and `data.statusMessage` reports no input problem.
   - The run returned fewer rows than `maxItems`.
   - The log has no `spending limit` stop, no `Could not read` warning, and no `results are incomplete` warning.

   An incomplete check leaves unseen posts behind, mostly older ones, and moving `startDate` forward skips them for good. Run again with the same `startDate` until a check is complete, raising `maxItems` or `maxTotalChargeUsd` within the user's budget when a limit stopped it. If the same warning keeps coming back, keep `startDate` and tell the user.
4. For repeated checks, the user can put this input on an Apify schedule. The schedule keeps a fixed `startDate`, so move it forward only after checking that the latest run was complete. Set `maxItems` above the number of new posts expected between two runs.

The "seen" memory belongs to the Apify account, not to one keyword or schedule. Every keyword run adds its saved posts to it, even with `newPostsOnly` off, so a research run or a second monitor hides those posts from this one.

## Vet bloggers

For comparing bloggers before a partnership.

1. Without blog IDs, first run [Research a topic](#research-a-topic) and take the distinct `blogId` values from the rows.
2. Get one profile per blog. `blogs` takes blog IDs or blog addresses.

   ```json
   {
     "resultType": "profiles",
     "blogs": ["naverofficial", "https://blog.naver.com/secleezy"],
     "maxItems": 2
   }
   ```

3. Compare `subscriberCount`, `totalVisitorCount`, `todayVisitorCount`, `postCount`, `topic`, `isPowerBlog`, and `categories`. `todayVisitorCount` covers only the current day so far, so do not treat it as a daily average.
4. To check recent activity or sponsorship habits, run [Collect a blog's archive](#collect-a-blogs-archive) for the shortlist.

`includeAuthorProfiles: true` adds `authorProfile` to each post in one run, but charges a profile for every post, also when posts share an author. The two-step flow above charges each blog once.

## Collect a blog's archive

For studying what a blogger or brand publishes. Posts are collected newest first, so `maxItems` keeps the latest ones.

1. Run with:

   ```json
   {
     "resultType": "posts",
     "findPostsBy": "blogs",
     "blogs": ["naverofficial"],
     "startDate": "2026-01-01",
     "maxItems": 50
   }
   ```

2. For one category, add `categoryNumber` (for example `116`) and list only one blog, because each blog numbers its categories itself. Get the numbers from a profile row's `categories`, or from `categoryNo=` in a category link. Child categories are included.
3. With several blogs, `maxItems` fills in blog order. Start one run per blog to give each a share.

## Read chosen posts and comments

For specific post links, or for how readers react to posts.

1. Run with:

   ```json
   {
     "resultType": "posts",
     "findPostsBy": "links",
     "postUrls": [{ "url": "https://blog.naver.com/secleezy/224526434863" }],
     "includeComments": true,
     "maxCommentsPerPost": 100,
     "maxItems": 1
   }
   ```

   Use full `blog.naver.com` post links. Short `naver.me` links are not supported, so open them first and pass the final address. `startDate` and `endDate` do not filter links.
2. Read `comments[]` and `comments[].replies[]`. `maxCommentsPerPost` counts both, oldest first, defaults to `20`, and `0` gets all. A comment total below `commentCount` means the limit or unavailable comments left some out.

`includeComments` also works with keyword and blog runs.

## Gotchas

- A field is left out when the post or blog does not have it or Naver did not give it. Treat a missing count as unknown, not zero.
- Rows are saved as they finish, so sort by `publishedAt`, `relevanceRank`, or `newestRank` when order matters.
- `publishedAt` of posts is in Korea time (`+09:00`), and `startDate` and `endDate` (`YYYY-MM-DD`) filter by that date.
- `keyword`, `relevanceRank`, `newestRank`, and `preview` depend on how the post was found: keyword and ranks come only from keyword searches.
- A post matching several keywords is saved once, with one `keyword`.
- Relevance order stops at about 1,000 results per keyword. Use `newest` to go further back.
- Video `fileUrl` links expire at `fileUrlExpiresAt`, so download soon or keep `pageUrl`.
- Private posts are not available.
- Charges are per run start, per saved post, per profile, and per post that gets comments. Check the [pricing tab](https://apify.com/maximedupre/naver-blog/pricing?fpr=qn4m5w) before a large run.
