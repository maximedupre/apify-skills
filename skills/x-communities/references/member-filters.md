# Member filters

These apply to `resultType: "members"`, with both the member list and name search. A member must pass every filter you set. Omit a field to skip it.

| Field | Keeps members |
| --- | --- |
| `minMemberFollowers`, `maxMemberFollowers` | with a follower count in this range |
| `minMemberFollowing`, `maxMemberFollowing` | with a following count in this range |
| `minMemberPosts`, `maxMemberPosts` | with a post count in this range |
| `minMemberAccountAgeDays` | whose account is at least this many days old |
| `memberVerification` | who are `any` (default), `verified`, or `unverified` |
| `memberVerificationType` | with exactly this X verification type label |
| `memberHasWebsite`, `memberHasLocation`, `memberHasEmail` | who publish one (`true`) |
| `memberLocation` | whose published location contains this text, ignoring case |
| `memberUsernameText` | whose username contains this text, ignoring case |
| `memberBioWords` | whose bio contains **all** of these words or phrases, ignoring case |
| `memberEmailDomains` | with a published email in any of these domains or their subdomains |
| `memberBusinessEmail` | with a published email outside free webmail domains (`true`) |

## Matching tips

- Email filters often leave few rows, because few members publish an address.
- For "any of these words" in bios, run without `memberBioWords` and match the `description` field yourself.

## Example: founders with a website

```json
{
  "resultType": "members",
  "communityList": ["1471580197908586507"],
  "memberBioWords": ["founder"],
  "memberHasWebsite": true,
  "minMemberFollowers": 500,
  "maxItems": 100
}
```
