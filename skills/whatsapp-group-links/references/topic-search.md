# Topic search options

- Use `topicMatching: "related"` to search for related phrases and `searchCoverage: "broad"` to look for more public posts on the selected network.
- Set `publishedOnOrAfter` only for Reddit topic searches. Use `YYYY-MM-DD` for an inclusive UTC date. Rows with an unknown post date are skipped when the filter is set. Use `source.publishedAt` when available to cite the post date.
- For a topic language preference, choose the field for the selected network and link scope below. Use its choices from the [input schema](https://apify.com/maximedupre/whatsapp-group-links/input-schema?fpr=qn4m5w). An empty field or `All languages` applies no language filter. A preference can still return posts in other languages.

| Selected network | Topic language field |
| --- | --- |
| Facebook | `facebookLanguage` |
| X, Instagram, LinkedIn, Pinterest | `socialLanguage` |
| TikTok | `tiktokLanguage` |
| Reddit | `redditGroupLanguage` for groups, `redditChannelLanguage` for Channels |
| Telegram | `telegramGroupLanguage` for groups, `telegramChannelLanguage` for Channels |

With `linkScope: "both"`, Reddit and Telegram use both of their language fields independently. YouTube has no topic language option. `categoryLanguage` applies to category browsing.
