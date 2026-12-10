---
name: github-scraper
description: "Collects public GitHub data with the GitHub Scraper Apify Actor: repository search with stars, topics, and READMEs, trending repositories, user and organization profiles, recent stargazers, and contributor commit emails. Use when an agent needs GitHub repository lists or metrics, trending repos, developer profiles for sourcing or outreach, who starred a repo, or contributor emails."
---

# GitHub Scraper

Runs the [GitHub Scraper](https://apify.com/maximedupre/github-scraper?fpr=qn4m5w) Actor (`maximedupre~github-scraper`) through the Apify API with plain curl. It reads public GitHub data, so no GitHub token is needed. Every field is listed on the [input schema tab](https://apify.com/maximedupre/github-scraper/input-schema?fpr=qn4m5w).

## Before any run

- `APIFY_TOKEN` must be set in the environment. If it is missing, tell the user to create one in [Apify Console integrations](https://console.apify.com/settings/integrations?fpr=qn4m5w) and stop.
- The run is paid per saved row. Always set `maxItems` to the number of rows the user needs, because an empty or `0` value saves every available result. For prices, see the [pricing tab](https://apify.com/maximedupre/github-scraper/pricing?fpr=qn4m5w).

## Run protocol

Each use case below gives an input. Run it with these steps. More API options are on the [API tab](https://apify.com/maximedupre/github-scraper/api?fpr=qn4m5w).

1. Write the input JSON to `input.json`, then start the run:
   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~github-scraper/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
     -d @input.json > run.json
   RUN_ID=$(jq -r .data.id run.json); DATASET_ID=$(jq -r .data.defaultDatasetId run.json)
   ```
2. Poll every 10 seconds until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`:
   ```bash
   while :; do
     STATUS=$(curl -sS "https://api.apify.com/v2/actor-runs/$RUN_ID" -H "Authorization: Bearer $APIFY_TOKEN" | jq -r .data.status)
     case "$STATUS" in SUCCEEDED|FAILED|ABORTED|TIMED-OUT) break;; esac
     sleep 10
   done; echo "$STATUS"
   ```
3. Fetch the rows, also after a non-`SUCCEEDED` status, because rows saved before the stop are kept:
   ```bash
   curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" > items.json
   ```
4. Done when `items.json` is a JSON array. An empty array means no match: report that and suggest a wider query instead of retrying the same input.

To read a field that is not named in a use case, open [references/output-fields.md](references/output-fields.md).

## Use cases

### 1. Find repositories by keyword, language, topic, or stars

For "find popular Rust CLI tools" or "list LLM agent frameworks".

1. Set `resultType: "repositories"` and `repositorySource: "search"`.
2. Put keywords in `repositoryQueries`. Any GitHub search qualifier works, such as `pushed:>2026-01-01` to keep active projects.
3. Narrow with `language`, `topics` (all must match), and `minStars`.
4. Use `repositorySort: "stars"` for "most popular" questions.
5. Run, then present `fullName`, `stars`, `description`, `url`, sorted as the user asked.

```json
{"resultType": "repositories", "repositorySource": "search", "repositoryQueries": ["web scraping"], "language": "Python", "minStars": 500, "repositorySort": "stars", "maxItems": 50}
```

### 2. See what is trending on GitHub

For "what is trending in TypeScript this week".

1. Set `repositorySource: "trending"` and `trendingPeriod` to `daily`, `weekly`, or `monthly`.
2. Optional: `language` (programming language), `spokenLanguage` (a code such as `en`).
3. Run, then present rows by `rank` with `starsInPeriod` (stars gained in the period) and `stars`.

```json
{"resultType": "repositories", "repositorySource": "trending", "trendingPeriod": "weekly", "language": "TypeScript", "maxItems": 25}
```

### 3. Get details of repositories you already know

For comparing libraries, checking if projects are maintained, or reading their READMEs.

1. Set `repositorySource: "list"` and put the names in `repositoryNames` as `owner/name` or links.
2. Run. Compare `stars`, `forks`, `openIssues`, `pushedAt`, `isArchived`, and `license`. The `readme` field holds the full README text.

A name that does not exist is skipped, so compare the returned `fullName` values with the list and tell the user which are missing.

```json
{"resultType": "repositories", "repositorySource": "list", "repositoryNames": ["apify/crawlee", "https://github.com/scrapy/scrapy"]}
```

### 4. Find developers or organizations

For sourcing candidates ("Go developers in Berlin") or getting profiles of known accounts.

1. Set `resultType: "users"`.
2. To search: `userSource: "search"`, qualifiers in `userQueries` (such as `location:Berlin`, `followers:>500`), optional `language` and `userSort` (`followers`, `repositories`, `joined`).
3. For known accounts: `userSource: "list"` with `usernames` (logins or profile links).
4. Add `includeSponsoring: true` only when the user asks who the accounts sponsor; it costs extra per sponsored account, capped by `maxSponsoredAccounts` (default 30).
5. Run, then present `login`, `name`, `location`, `company`, `followers`, `email`, `hireable`, and `url`.

```json
{"resultType": "users", "userSource": "search", "userQueries": ["location:Berlin followers:>200"], "language": "Go", "userSort": "followers", "maxItems": 100}
```

### 5. See who recently starred a repository

For finding users interested in a project or a competitor.

1. Set `resultType: "users"`, `userSource: "stargazers"`, and the repositories in `repositoryNames`.
2. Run. Each row is a full profile; `starredRepository` tells which repository led to it.

This returns users who starred in about the last 90 days from GitHub public activity, not all stargazers, and it can include a user who later removed the star. Tell the user this when the count is lower than the star count.

```json
{"resultType": "users", "userSource": "stargazers", "repositoryNames": ["apify/crawlee"], "maxItems": 200}
```

### 6. Get contributor names and commit emails

For contacting the people who build a project or every project of an organization.

1. Set `resultType: "contributors"`.
2. For given repositories: `contributorSource: "repositories"` with `repositoryNames`. For all repositories of accounts: `contributorSource: "accounts"` with `usernames`.
3. Run, then present `name`, `email`, `login`, and `repository`.

Contributor rows cost more than other rows (see the pricing tab), and `accounts` can cover many repositories, so keep `maxItems` tight.

```json
{"resultType": "contributors", "contributorSource": "repositories", "repositoryNames": ["apify/crawlee"], "maxItems": 100}
```

## Gotchas

- Only fields for the chosen `resultType` and source are used; others are ignored without an error. Check that you set the source field (`repositorySource`, `userSource`, or `contributorSource`) that matches the use case.
- GitHub search gives at most 1,000 results per query. With `repositorySort: "stars"` or `"forks"` the Actor splits the search to get more; with other sorts, add more queries instead.
- A repository found by several queries is saved once, so the row count can be lower than the sum of the queries.
- Commit emails are often GitHub `noreply` addresses (`...@users.noreply.github.com`) that cannot receive mail; filter them out for outreach.
- A user `email` is only the public profile email; many profiles have none.
