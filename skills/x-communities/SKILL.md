---
name: x-communities
description: "Scrapes public X (Twitter) Communities: searches communities by keyword or topic, gets details and rules, collects and searches community posts, and exports members, admins, and moderators with profile filters. Use when the user wants to find X or Twitter communities, check a community, monitor what a community posts, or build an audience or lead list from community members. No X login needed."
---

# X (Twitter) Communities

Runs the [`maximedupre/x-communities`](https://apify.com/maximedupre/x-communities?fpr=qn4m5w) Actor on Apify. It reads public community data only, so it needs no X account or cookies. Private communities are out of reach.

## Run the Actor

Needs `APIFY_TOKEN` in the environment. Each run is paid and returns one kind of row, chosen by `resultType`.

1. Write the input of the matching use case below to `input.json`.
2. Start the run:

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~x-communities/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId`. An `error` response instead means no run started, usually because a value breaks the input schema (wrong type or choice, negative number, bad date format, no `resultType`). Fix what `error.message` names and start again.

3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the rows:

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

5. If rows are missing, read `data.statusMessage` and the log before reporting "nothing found":

   ```bash
   curl -sS "https://api.apify.com/v2/logs/<runId>" -H "Authorization: Bearer $APIFY_TOKEN"
   ```

For costs, see the [pricing tab](https://apify.com/maximedupre/x-communities/pricing?fpr=qn4m5w). For every input field, see the [input schema tab](https://apify.com/maximedupre/x-communities/input-schema?fpr=qn4m5w). For more API options, see the [API tab](https://apify.com/maximedupre/x-communities/api?fpr=qn4m5w).

## Gotchas

- **Always set `maxItems`** unless the user asked for everything; the `topics` lookup, a short fixed catalog, can also do without it. Left out or `0`, the run collects all available results. To cap spend as well, add `?maxTotalChargeUsd=<amount>` to the start URL.
- **`SUCCEEDED` does not prove the input was usable.** Some problems pass the start request but end the run with no rows, such as a missing `keywords`, `topicIds`, `communityList`, or `postKeywords` list, or a minimum above its maximum. `data.statusMessage` says what to fix. An unknown community is only a warning in the log, and so is an unreadable one while others can still be read. If none can be read because reads fail, the run ends `FAILED`: try again later.
- **`maxItems` is one cap for the whole run.** Sources are read in parallel, so one community can fill it. For an even sample of posts or members, also set `maxItemsPerCommunity`. In keyword search that cap applies to each keyword in each community, so one community can give up to the cap times the number of `postKeywords`: size both caps for that.
- **Rows are deduplicated.** A community or post matched by two keywords appears once. A person in two communities has one member row per community.
- **A missing field usually means X showed no value**, and empty lists such as `links` or `rules` are left out too. If the log says `Could not read all details`, some fields were not read, so do not report them as absent. Other `Could not` warnings mean rows are missing.
- **Only saved rows are charged as results**, so rows removed by filters are free. The run start is still charged.
- **Strict filters make a run long**, because it reads many rows to find matches. To stop it, `POST https://api.apify.com/v2/actor-runs/<runId>/abort` with the same `Authorization` header. Rows already saved stay in the dataset.
- A community ID is the number after `/i/communities/` in its link. `communityList` accepts the ID or the full link.

## Find communities on a subject

Use for "which X communities exist about X?". Rows are `type: "community"`.

1. Choose how to find them with `findCommunitiesBy`:

   | Value | Needs | Use when |
   | --- | --- | --- |
   | `keywords` (default) | `keywords` | The user names a subject in their own words. Each entry is a separate search. |
   | `topics` | `topicIds` | The user wants to browse X's list of topics. |
   | `suggested` | nothing | The user wants what X suggests. |

2. For `topics`, first run `{"resultType": "topics"}`. Take the `id` of a topic or of one of its `subtopics`.
3. Run:

   ```json
   {
     "resultType": "communities",
     "findCommunitiesBy": "keywords",
     "keywords": ["indie hackers", "saas"],
     "maxItems": 40
   }
   ```

   By topic: `{"resultType": "communities", "findCommunitiesBy": "topics", "topicIds": ["302"], "maxItems": 20}`

4. Shortlist with `name`, `description`, `memberCount`, `joinPolicy`, `isAdultContent`, and `url`. There is no size filter, so sort and filter the rows yourself.

## Check known communities before joining or posting

Use when the user has community links and asks about rules, size, who runs them, or whether they are still active.

1. Get the details:

   ```json
   {
     "resultType": "communities",
     "findCommunitiesBy": "links",
     "communityList": ["https://x.com/i/communities/1471580197908586507"],
     "maxItems": 1
   }
   ```

   Set `maxItems` to the number of links in `communityList`, so that every one is returned.

2. Read `rules`, `joinPolicy`, `joinQuestion`, `memberCount`, `moderatorCount`, `administrator`, and `creator`.
3. To judge activity, fetch the newest posts and compare each row's `createdAt` with today. For several communities, set `maxItems` to 20 times their number:

   ```json
   {
     "resultType": "posts",
     "communityList": ["1471580197908586507"],
     "postFeed": "latest",
     "maxItemsPerCommunity": 20,
     "maxItems": 20
   }
   ```

## Collect or search community posts

Use to monitor discussions, find what performs, track mentions of a product or phrase, or gather media. Rows are `type: "post"`.

1. Pick one of two ways. They use different order fields.
   - **Feed** (`findPostsBy: "feed"`): `postFeed` is `latest` (default), `top`, or `media`.
   - **Search inside each community** (`findPostsBy: "keywords"`): `postKeywords`, with `postSearchOrder` `latest` (default) or `top`. `postFeed` is ignored here.
2. To narrow by date, engagement, language, content, or author, read [post filters](references/post-filters.md).
3. Run:

   ```json
   {
     "resultType": "posts",
     "findPostsBy": "keywords",
     "communityList": ["1493446837214187523"],
     "postKeywords": ["launch", "pricing"],
     "postSearchOrder": "latest",
     "maxItems": 100
   }
   ```

   Feed version: `{"resultType": "posts", "communityList": ["1493446837214187523"], "postFeed": "top", "maxItems": 50}`

4. Use `text`, `url`, `createdAt`, `author`, `likeCount`, `replyCount`, `repostCount`, `viewCount`, and `media`. Search rows carry the matching `keyword`.

## Build a list of members, admins, or moderators

Use for audience research, lead lists, outreach to community admins, or finding one person in a community. Rows are `type: "member"`, with `communityId` and `role`.

1. Pick the source:
   - Member list (default): `memberRole` is `all` or `moderators` (admins and moderators).
   - Name search: `memberNamePrefix`, the start of a name or username. It returns one batch of matches from X, so it can miss people, and `memberRole` is ignored.
2. To filter by followers, bio, location, verification, website, email, or account age, read [member filters](references/member-filters.md).
3. Run:

   ```json
   {
     "resultType": "members",
     "communityList": ["1493446837214187523"],
     "memberRole": "moderators",
     "maxItemsPerCommunity": 50,
     "maxItems": 50
   }
   ```

   Name search: `{"resultType": "members", "communityList": ["1493446837214187523"], "memberNamePrefix": "alex", "maxItems": 20}`

4. Use `username`, `name`, `description`, `followersCount`, `location`, `website`, `emails`, and `phoneNumbers`. Contacts appear only when the person published them on their profile.
