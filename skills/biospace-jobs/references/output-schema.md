# BioSpace Jobs Output Schema

Each dataset item represents one public BioSpace job listing. Required fields are `jobId`, `title`, `employer`, and `location.text`; all other fields appear only when published on BioSpace.

| Field | Type | Description |
| --- | --- | --- |
| `jobId` | string | Stable public identifier for the job (required). |
| `title` | string | Public job title (required). |
| `employer` | string | Employer name (required). |
| `location` | object | Public location details (required). |
| `location.text` | string | Full public location text (required). |
| `location.city` | string | City name, when available. |
| `location.region` | string | State, province, or region, when available. |
| `location.country` | string | Country name, when available. |
| `location.remoteStatus` | string | Remote, hybrid, or on-site status (for example `TELECOMMUTE`). |
| `employmentType` | string | Employment type, such as `Full time` or contract. |
| `summary` | string | Short public job summary. |
| `description` | string | Full public job description. |
| `jobUrl` | string | Public BioSpace URL for the job. |
| `applicationUrl` | string | Public URL to apply for the job. |
| `employerUrl` | string | Public BioSpace URL for the employer. |
| `logoUrl` | string | Public URL for the employer logo. |
| `postedDate` | string | ISO-8601 posting timestamp, when available. |
| `therapeuticAreas` | array of strings | Therapeutic areas supported by the job content. |
| `modalities` | array of strings | Drug or product modalities supported by the job content. |
| `jobFunctions` | array of strings | Job functions supported by the job content. |
| `salary` | object | Published salary details, when available. |
| `salary.minAmount` | number | Published minimum salary amount. |
| `salary.maxAmount` | number | Published maximum salary amount. |
| `salary.currency` | string | Currency code (for example `USD`). |
| `salary.period` | string | Pay period, such as `year` or `hour`. |
