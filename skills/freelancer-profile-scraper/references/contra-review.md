# Contra review options

Use these options with `marketplace` set to `contra` or `contraLinks`.

| Collection | Enable with | Per-profile limit | Default limit when enabled |
| --- | --- | --- | --- |
| Portfolio projects | `includePortfolioProjects: true` | `maxPortfolioProjects` | 4 |
| Public positive testimonials | `includeTestimonials: true` | `maxTestimonials` | 2 |

Both switches default to false. Limits are nonnegative integers; 0 means all available items. With a switch off, its limit is ignored. Use small positive limits to bound optional charges and the amount of material to review.

Projects appear inside `portfolioProjects` and testimonials inside `testimonials` on each profile row. Optional project details include title, URL, image URL, description, and rank. Optional testimonial details include text, author information, and rank; retain only what the row actually supplies.

`portfolioCount` and `testimonialCount` describe source totals. They can appear with collection disabled and do not count collected or charged items. Count the nested arrays to determine how many items were delivered; fewer than the requested maximum can be available.
