---
name: webpage-text-extractor
description: "Extracts clean text, article text, or Markdown from public webpage URLs with the Apify Actor Webpage Text Extractor, plus title, author, date, headings, and links. Use when the user wants to read or scrape the content of a list of web pages for an LLM, pull news or blog article text, build a RAG knowledge base from docs or help center pages, or audit page headings and links, including pages that need JavaScript to show their text."
---

# Webpage Text Extractor

Runs the Apify Actor [Webpage Text Extractor](https://apify.com/maximedupre/webpage-text-extractor?fpr=qn4m5w). It loads each submitted URL in a browser and saves one dataset item per readable page. It reads only the URLs you give it: it does not search, crawl, click, scroll, log in, or read PDFs.

You need `APIFY_TOKEN` in the environment. Each run is paid (a start charge plus a charge per saved page), so put all URLs in one run. For cost questions, read the [pricing tab](https://apify.com/maximedupre/webpage-text-extractor/pricing?fpr=qn4m5w).

## Run protocol

1. Write the input to `input.json`, using the example of the use case below.
2. Start the run:

   ```bash
   curl -sS -X POST "https://api.apify.com/v2/acts/maximedupre~webpage-text-extractor/runs" \
     -H "Authorization: Bearer $APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d @input.json
   ```

   Keep `data.id` (the run ID) and `data.defaultDatasetId` from the response. An `error` object instead means the run did not start; fix what its message names.
3. Poll until `data.status` is `SUCCEEDED`, `FAILED`, `ABORTED`, or `TIMED-OUT`. `waitForFinish` holds each request for up to 60 seconds.

   ```bash
   curl -sS "https://api.apify.com/v2/actor-runs/<runId>?waitForFinish=60" \
     -H "Authorization: Bearer $APIFY_TOKEN"
   ```

4. Fetch the items into a file, because page text is large:

   ```bash
   curl -sS "https://api.apify.com/v2/datasets/<defaultDatasetId>/items?format=json" \
     -H "Authorization: Bearer $APIFY_TOKEN" -o items.json
   ```

   Fetch them after `FAILED`, `ABORTED`, or `TIMED-OUT` too: pages saved before the run stopped are kept.
5. Check the items as in [Check the results](#check-the-results) before you use the text.

## Input

| Field | Meaning |
| --- | --- |
| `startUrls` | Required. Array of `{"url": "...", "country": "US"}`. `url` is a full `http://` or `https://` URL. `country` is an optional two-letter code for the country to open the page from; if it is unavailable, the page opens with no country. |
| `extractionMode` | `cleanText` (default), `articleText`, or `markdown`. |
| `maxTextLength` | Characters of text per page, 1 to 50000 (default 50000). Longer text is cut at a word boundary. |
| `maxPages` | Stop after this many saved pages. `0` or omitted saves all. |

Full definitions and country codes: [input schema tab](https://apify.com/maximedupre/webpage-text-extractor/input-schema?fpr=qn4m5w). Other API calls: [API tab](https://apify.com/maximedupre/webpage-text-extractor/api?fpr=qn4m5w).

## Output

Each item has `requestedUrl`, `finalUrl`, and `text`. When the page gives them, it also has `title`, `canonicalUrl`, `metaDescription`, `author`, `publishedAt` (in the page's own format), and `language`. `headings` items are `{position, level, text}` and `links` items are `{position, url, text}`, where `text` is absent for a link with no anchor text. In `markdown` mode the Markdown is in `text`.

## Use cases

### Read webpages as LLM context

For answering questions about, summarizing, or comparing specific pages.

1. Use `markdown` when headings, lists, or link URLs matter, else `cleanText`. Lower `maxTextLength` when a short excerpt of each page is enough.

   ```json
   {
     "startUrls": [{ "url": "https://www.mozilla.org/en-US/about/manifesto/" }],
     "extractionMode": "markdown",
     "maxTextLength": 20000
   }
   ```

2. Run the [Run protocol](#run-protocol).
3. Answer from `text`, and cite `finalUrl` for each claim.

### Extract news and blog article text

For article bodies with author and publication date.

1. Use `articleText`:

   ```json
   {
     "startUrls": [{ "url": "https://blog.rust-lang.org/2024/11/28/Rust-1.83.0/" }],
     "extractionMode": "articleText"
   }
   ```

2. Run the [Run protocol](#run-protocol).
3. Compare each `text` with its `title`. The article comes alone only when the page marks its article body in its code. Otherwise remove the [surrounding text](#check-the-results) before you quote it.

### Build a RAG knowledge base from docs or help pages

For turning a known list of documentation, help center, or knowledge base URLs into indexable documents.

1. Collect the page URLs first, for example from the site's sitemap. Submit them all with `markdown`, so you can chunk on headings:

   ```json
   {
     "startUrls": [
       { "url": "https://docs.apify.com/actors" },
       { "url": "https://docs.apify.com/storage/dataset" }
     ],
     "extractionMode": "markdown",
     "maxPages": 0
   }
   ```

2. Run the [Run protocol](#run-protocol).
3. Make one document per item: `text` as the body, `finalUrl` as the source ID, `title` and `language` as metadata.
4. Remove [surrounding text](#check-the-results), which often repeats across documents, before chunking.
5. Report the submitted URLs that have no item and any page cut at the length limit.

### Audit page headings and links

For content, SEO structure, and internal linking reviews.

1. Submit the pages. `headings` and `links` cover the whole cleaned page in every mode, so a small `maxTextLength` keeps the items light:

   ```json
   {
     "startUrls": [
       { "url": "https://www.iana.org/domains/reserved" },
       { "url": "https://www.iana.org/help/example-domains" }
     ],
     "maxTextLength": 500
   }
   ```

2. Run the [Run protocol](#run-protocol).
3. Read `headings` in `position` order to find a missing or repeated level 1 and skipped levels. Both lists leave out menus, footers, side panels, hidden parts, page banners, and headers outside the main content, as the page's code marks them. So open the page before you report a heading as missing or a level as skipped.
4. Split `links` into internal and external by comparing the host of each `url` with the host of `finalUrl`.
5. State in your report which parts the lists leave out (step 3), so they are not a full link inventory.

## Check the results

- **Missing pages.** Items have no status field. A page that is missing, blocked, empty, or too slow gets no item, and the run can still be `SUCCEEDED`. Compare your URLs with each `requestedUrl`. The run log, `GET https://api.apify.com/v2/logs/<runId>` with the same header, names the URLs it could not read, without their query string, fragment, or credentials, so rely on the `requestedUrl` comparison to tell similar URLs apart.
- **Merged pages.** URLs that end at the same `finalUrl` give one item, so a missing `requestedUrl` can also mean a duplicate.
- **Redirects.** `text` comes from `finalUrl`. If a site sent the article URL to its home page or another page, treat the requested page as not extracted.
- **Wrong or partial text.** A page's markup can mislead extraction, leaving a teaser, a related item, or a part of the article. When `text` is very short or does not match `title`, do not use it as the page content. Trying another `extractionMode` can help.
- **Surrounding text.** Menus, consent notices, related stories, and footer lines that the page's code does not mark as such can stay in `text`.
- **Relative URLs.** Link and image URLs inside Markdown `text` are as the page wrote them, so they can be relative. Resolve them against `finalUrl` before you quote or index them; `links[].url` is already absolute.
- **Order.** Items are not in input order. Match them by `requestedUrl`.
- **Cut text.** No flag marks a cut. A `text` close to `maxTextLength` is probably cut.
- **Fewer pages than expected.** `maxPages` or the account's spending limit for the run can stop it early.
