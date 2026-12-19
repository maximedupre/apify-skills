# Employer options

Each saved email, phone number, social profile or careers link costs extra per job. Use `includeEmployerEmails`, `includeEmployerPhones`, `includeEmployerSocialProfiles` or `includeEmployerCareersLink` for the requested fields.

Use `includeEmployerPaymentTechnologies` for a combined list or `includeEmployerPaymentProcessors` and `includeEmployerCommercePlatforms` for separate lists. Each nonempty list incurs a charge per job even when entries overlap.

Set a positive value limit such as `maxEmployerEmails` to control the number saved per job. Zero allows all values found. Email, phone, social profile and technology options share one limit on employer website pages per job, `maxEmployerPaymentProcessorPages` (default 6). Pages with no results count too. Social profiles published on Handshake come first and use no pages.

A careers link needs no page limit. Each job has at most one, saved only when exactly one careers page matches the employer's website, so many jobs have none. Report a missing link as not found, because the employer can still have a careers page.
