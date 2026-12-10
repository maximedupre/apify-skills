# Output fields

Every dataset row has a `type` field: `repository`, `user`, or `contributor`. A field with no value is left out of the row, so check that a field exists before you use it.

## Repository rows (`type: "repository"`)

- Always present: `fullName` (such as `apify/crawlee`), `url`.
- Details: `description`, `stars`, `forks`, `openIssues`, `language`, `topics` (array), `license`, `homepage`, `defaultBranch`, `sizeKb`, `readme` (full README text, can be long).
- Dates (ISO 8601): `createdAt`, `updatedAt`, `pushedAt` (last code push; use it to judge if a project is active).
- Flags: `isFork`, `isArchived`, `isTemplate`.
- `rank`: position in search results or the trending list, from 1. Rows from `repositorySource: "list"` do not have it.
- `starsInPeriod`: stars gained in the trending period. Only trending rows have it.

## User rows (`type: "user"`)

- Always present: `login`, `id` (stays the same when the login changes), `url`, `accountType` (`User` or `Organization`).
- Profile: `name`, `bio`, `company`, `location`, `website`, `email` (public profile email only), `hireable`, `profileReadme`.
- Counts: `followers`, `following`, `publicRepos`, `publicGists`, `contributionsLastYear`.
- Dates: `createdAt` (join date), `updatedAt`.
- Arrays: `socialLinks` (`provider`, `url`), `achievements` (`name`, `tier`), `pinnedRepositories`, `organizations` (`login`, `url`), `sponsoring` (`login`, `url`; only with `includeSponsoring: true`).
- `rank`: position in user search results.
- `starredRepository`: the repository whose stargazers led to this row. Only stargazer rows have it.

## Contributor rows (`type: "contributor"`)

- Always present: `repository` (full name), `email` (commit author email).
- `name`: commit author name.
- `login`, `url`: the linked GitHub account, only when GitHub links the commits to one.

Commit emails can be GitHub `noreply` addresses such as `12345+user@users.noreply.github.com`. They cannot receive mail, so filter them out when you need reachable addresses.
