# Comment sampling

Set `includeComments` to `true` for public comments. Set `includeReplies` to `true` as well for direct replies. The Actor stops before looking up videos if replies are on and comments are off.

Use positive `maxCommentsPerVideo` and `maxRepliesPerComment` values to cap the sample. Zero requests all available comments or direct replies for the corresponding enabled option. Saved comments and replies have separate charges.

Read comment text from `comments[].text` and reply text from `comments[].replies[].text`. Count the returned entries to measure the sample size. `commentCount` is YouTube's reported count for the video and can differ from the sample size.
