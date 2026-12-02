# Engagement and comments

- Use `engagement.likes` for the post's total likes when present. Treat missing counts or breakdowns as unavailable.
- Keep `engagement.reactions[].type` as VK supplies it and pair it with `engagement.reactions[].count`. VK can label the same reaction `Like` or `Me gusta`, including on Russian-language posts. Group by reaction across languages only when you can establish a mapping and retain the original labels. The Actor input has no language selector.
- Read saved discussion text from `comments[]` and replies from `comments[].replies[]`. Use each entry's `sourceUrl` when citing it. `commentsPerPost` caps comments and replies together per post. Set it to `0` to save all available comments and replies. Each saved comment or reply is charged separately. Use `engagement.comments` for the overall comment count when VK provides it.
