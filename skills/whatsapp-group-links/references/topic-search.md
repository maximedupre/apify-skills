# Topic search options

- Use `topicMatching: "related"` to search for related phrases and `searchCoverage: "broad"` to look for more public posts on the selected network.
- Set `publishedOnOrAfter` only for Reddit topic searches. Use `YYYY-MM-DD` for an inclusive UTC date. Rows with an unknown post date are skipped when the filter is set. Use `source.publishedAt` when available to cite the post date.
- Check the language rules in the [input schema](https://apify.com/maximedupre/whatsapp-group-links/input-schema?fpr=qn4m5w) before setting `categoryLanguage`. Leave it blank for YouTube because any nonblank value ends the run without results.
