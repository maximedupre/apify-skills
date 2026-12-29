# Catalog fields

Select columns according to the catalog's purpose. All fields below are optional; preserve absent values as unavailable and false booleans as false.

| Purpose | Fields | Interpretation |
| --- | --- | --- |
| Identity and description | `title`, `displayName`, `bio` | Public profile text. |
| Contact and links | `email`, `websiteUrl`, `externalLinks[].url` | Keep each value tied to its source username. Email is extracted from the public bio, not verified contact information. |
| Images | `profileImageUrl`, `heroImageUrl` | Image URLs, not downloaded image files. |
| Classification | `location`, `category`, `subcategory`, `badge` | Category is an integer code; preserve an exposed zero. |
| Activity indicators | `hasStory`, `hasSpotlight`, `hasCuratedHighlights` | Public availability flags, not the content itself. |
| Profile dates | `profileCreatedAt`, `profileUpdatedAt` | Source-owned profile timestamps. |
