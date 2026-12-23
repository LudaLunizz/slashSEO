# Changelog

## 0.1.2 (2026-12-24)

- README: a demo GIF at the top that scrolls through a real `/seo` report (`docs/demo.gif`). The skill is unchanged.

## 0.1.1 (2026-12-23)

- The GPL licence file is now `LICENSE-GPL-3.0` (was `LICENSE-GPL`), the same name as in slashCopyright. Same text, still MIT OR GPL-3.0-only.

## 0.1.0 (2026-12-23)

- First version: `/seo` skill with Quick (7 pages) and Full (25 pages) crawl caps, SEO/GEO/AEO checks, dark HTML + PDF report.
- Pages are fetched with `curl` and summarised by `extract.py` (standard library), so head tags and JSON-LD are read as served.
- Report template: a width on every header cell (mkpdf drew equal columns).
- Dual-licensed: MIT OR GPL-3.0-only.
