# Search inputs

Applies when `findDealsBy` is `search`.

## Country and cities

- `country`: `US` (default), `CA`, `GB`, `IE`, `FR`, `DE`, `IT`, `ES`, `NL`, `BE`, `AU`, `PL`, or `AT`. `AT` returns German deals, marked `DE`.
- `cities`: names of cities in that country, such as `["Toronto", "Ottawa"]`. Each city has its own list. If a name is ambiguous, add the state or region, such as `Springfield, IL`.
- Without `cities`, the results are the deals of Groupon's default city for the country, not a national list. To cover a country, name the cities.

## Category

`category` is a Groupon category or subcategory slug, such as `beauty-and-spas` or `massage` in the US. Each country has its own slugs in its site's language. Copy the slug from the end of a category link on that country's Groupon site, such as `https://www.groupon.com/local/chicago/massage`. Do not translate or guess one: an unknown slug gives no deals. When you lack the slug, use `searchQuery` with words in the site's language.

## Language

`language` (`en`, `fr`, `nl`) changes text only in Belgium (French by default, or `nl`) and Canada (English by default, or `fr`).

A Canada search with `"language": "fr"`, or without `cities`, reads groupon.ca, which has far fewer deals and covers only part of the country. For the most Canadian deals, name cities and leave `language` out.

## Example

```json
{
  "findDealsBy": "search",
  "country": "BE",
  "cities": ["Antwerpen"],
  "searchQuery": "pizza",
  "language": "nl",
  "maxItems": 20
}
```
