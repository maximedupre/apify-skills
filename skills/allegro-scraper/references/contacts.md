# Published seller contacts

Enable only requested contact types. Each switch can add charges. Merge the relevant fields into the seller profile input.

| Switch | Limit per row | Output |
| --- | --- | --- |
| `includeSellerEmails` | `maxSellerEmails` | `emails`, `emailSources` |
| `includeSellerPhones` | `maxSellerPhones` | `phoneNumbers` |
| `includeSellerWebsites` | `maxSellerWebsites` | `websites` |

For example, add `{"includeSellerEmails":true,"maxSellerEmails":1,"maxSellerWebsitePages":2}` for one email per seller. If a Polish seller lists no email on Allegro, the website search counts the homepage as the first page. Keep source links with the addresses.

Each contact limit defaults to three. Zero requests all values found within the search limits. A limit alone leaves collection off.
