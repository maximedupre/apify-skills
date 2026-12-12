# Pay filters

For pay disclosure rates, omit both pay filters. Each excludes jobs with missing pay data.

Use `payPeriods` to select one or more of `hour`, `month` and `year`. Use `compensationFilter` to test the maximum or single published amount in the specified currency and period. If both filters are present, both must match. The Actor does no conversion.

A range of $20–$30 per hour passes a $25 hourly threshold. If the user requires a starting rate of at least $25, keep only rows where `compensation.minAmount` also meets that threshold.
