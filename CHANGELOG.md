# Changelog

## 0.1.5 (2026-12-27)

- `extract.py`: unclosed `<p>`, `<li>`, `<td>` and similar tags close themselves, so a page with thousands of them no longer stalls the parser (20,000 unclosed `<li id>`: 14 s before, 0.1 s now).
- `extract.py`: a page that is not UTF-8 is read as windows-1252 and flagged on the `lang` line; control characters are stripped from every output line.
- `extract.py`: hidden headings and hidden image alt text are left out. Duplicate `<title>`, description and robots tags are counted (`[2 title tags]`), every robots and googlebot value is shown, and an empty canonical shows `(empty)`.
- `extract.py`: dates like `22 Dec 2026` and `Dec. 22, 2026` and `<time datetime>` values are found; microdata types are listed next to JSON-LD; link text is cut at 80 characters.
- `SKILL.md`: URLs taken from the audited site are untrusted. curl fetches only http(s), also on redirects, with time, size and redirect limits, and page text quoted in the report is HTML-escaped. robots.txt is read per `User-agent: *` group; sitemap index files and `.gz` sitemaps are followed.
- `SKILL.md`: AI search and answer bots (OAI-SearchBot, PerplexityBot, Claude-SearchBot, ...) are checked apart from training bots (GPTBot, CCBot, Google-Extended, ...); blocking training bots is a policy choice. A robots.txt/sitemap check, a relaxed H1 rule, Speakable described as a beta for English news publishers, and a fourth status, `Not verified`.
- Docs: the README has the clone step, SECURITY.md says only the latest release gets fixes, and CONTRIBUTING drops stale conventions.

## 0.1.4 (2026-12-25)

- `extract.py`: a link's `aria-label` counts as its anchor text, so icon-only links no longer show as `(no text)`.
- `extract.py`: a link's `aria-labelledby` is followed too; the text of the elements it names wins over `aria-label`, as for screen readers.

## 0.1.3 (2026-12-25)

- `extract.py`: JSON-LD types are read through lists and nested `@graph`; an item with several types shows as `Organization+LocalBusiness`; JSON-LD that parses but is not an object shows `?` instead of `PARSE ERROR`.
- `extract.py`: a `googlebot` meta tag is shown next to `robots`, so a Google-only `noindex` is seen.
- `extract.py`: the alt text of an image inside a link counts as the link's anchor text.
- `SKILL.md`: curl keeps the response headers (`FILE.headers`) for the `X-Robots-Tag` check; the chromium fallback renders without the browser header and footer.

## 0.1.2 (2026-12-24)

- README: a demo GIF at the top that scrolls through a real `/seo` report (`docs/demo.gif`). The skill is unchanged.

## 0.1.1 (2026-12-23)

- The GPL licence file is now `LICENSE-GPL-3.0` (was `LICENSE-GPL`), the same name as in slashCopyright. Same text, still MIT OR GPL-3.0-only.

## 0.1.0 (2026-12-23)

- First version: `/seo` skill with Quick (7 pages) and Full (25 pages) crawl caps, SEO/GEO/AEO checks, dark HTML + PDF report.
- Pages are fetched with `curl` and summarised by `extract.py` (standard library), so head tags and JSON-LD are read as served.
- Report template: a width on every header cell (mkpdf drew equal columns).
- Dual-licensed: MIT OR GPL-3.0-only.
