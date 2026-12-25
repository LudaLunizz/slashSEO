# Changelog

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
