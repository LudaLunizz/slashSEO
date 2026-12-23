# slashSEO

A Claude Code skill (`/seo`) that audits a website on three axes and writes a dark A4 report as HTML and PDF:

- **SEO**: classic search (titles, descriptions, headings, canonical, alt text, structured data).
- **GEO**: getting cited by AI search (who is behind the site, citable facts, entity schema, AI crawler access).
- **AEO**: featured snippets and voice answers (question headings, direct answers, FAQ/HowTo schema).

## How it differs from other audit skills

- **Capped crawl.** Quick = start page + up to 6 pages, Full = up to 25. More only when you give a number (max 100). At most 4 fetches at once, robots.txt disallows respected.
- **No installs.** It never runs `npm install` or anything else on its own. The PDF comes from `mkpdf` if present, else an HTML-to-PDF tool you already have (weasyprint, chromium headless); with none, you get the HTML.
- **Narrow trigger.** It runs on `/seo` or an explicit audit request, not on every URL in a chat.
- **Plain output.** Reports go to `./seo-audits/<domain>-<date>.html` and `.pdf`, with no branding.

## Install

Copy or symlink `skill/seo` into a skills folder, for example:

```bash
ln -s "$PWD/skill/seo" ~/.claude/skills/seo
```

Then ask: `/seo example.com` or "do a quick SEO audit of example.com".

## Files

```
skill/seo/SKILL.md              the instructions
skill/seo/report-template.html  the report layout
```

## What's new in 0.1.0

First version.

## License

Copyright © 2026 LudaLunizz.

slashSEO is dual-licensed: use it under the MIT License ([LICENSE-MIT](LICENSE-MIT)) or the GNU General Public License v3.0 only ([LICENSE-GPL](LICENSE-GPL)), whichever you prefer (SPDX: `MIT OR GPL-3.0-only`). It comes with no warranty.
