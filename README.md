# slashSEO

A Claude Code skill (`/seo`) that audits a website on three axes and writes a dark A4 report as HTML and PDF, with a ready-to-paste fix for every issue. Ask, and it applies the fixes to your source and serves them on localhost for you to review:

- **SEO**: classic search (titles, descriptions, headings, canonical, alt text, structured data).
- **GEO**: getting cited by AI search (who is behind the site, citable facts, entity schema, AI crawler access).
- **AEO**: featured snippets and voice answers (question headings, direct answers, FAQ/HowTo schema).

<p align="center">
  <img src="docs/demo.gif" width="860" alt="A /seo audit report scrolling: scores, fix-first list, pages audited, and the SEO, GEO and AEO checks">
</p>

## How it differs from other audit skills

- **Capped crawl.** Quick = start page + up to 6 pages, Full = up to 25. More only when you give a number (max 100). At most 4 fetches at once, robots.txt disallows respected.
- **Reads the real HTML.** Pages are fetched with `curl` and summarised by `extract.py` (Python standard library), so the title, meta tags, canonical and JSON-LD are read as served, not from a web tool's summary. A page that is empty without JavaScript is also rendered in a Chromium or Chrome you already have, if there is one.
- **No installs.** It never runs `npm install` or anything else on its own. The PDF comes from `mkpdf` (the author's renderer) if present, else an HTML-to-PDF tool you already have (weasyprint, chromium headless); with none, you get the HTML.
- **Fixes, not just findings.** Every row in "Fix first" has a numbered block with the finished text or markup. Say "fix it" or "fix F1 F3" and it edits the site's source on a branch (or with a backup), checks the result, and gives you localhost links. It never commits, pushes or deploys on its own, and facts it cannot know are marked `[NEEDS: ...]` instead of made up.
- **Narrow trigger.** It runs on `/seo` or an explicit audit request, not on every URL in a chat.
- **Plain output.** Reports go to `./seo-audits/<domain>-<date>.html` and `.pdf`, with no branding. The fetched pages stay next to them in `<domain>-<date>-pages/`. A second audit on the same day gets `-2` in its names, so nothing is overwritten.

## Install

Needs `curl` and `python3` (both usually there already). Copy or symlink `skill/seo` into a skills folder, for example:

```bash
git clone https://github.com/LudaLunizz/slashSEO && cd slashSEO
mkdir -p ~/.claude/skills && ln -s "$PWD/skill/seo" ~/.claude/skills/seo
```

Then ask: `/seo example.com` or "do a quick SEO audit of example.com". From the folder with the site's source, follow up with "fix it".

## Files

```
skill/seo/SKILL.md              the instructions
skill/seo/report-template.html  the report layout
skill/seo/extract.py            summarises saved pages (python3 extract.py --selftest)
```

## What's new in 0.1.5

Fixes from a code review. `extract.py` no longer stalls on pages full of unclosed tags, reads non-UTF-8 pages, leaves hidden headings out and shows duplicate title, description and robots tags. The skill treats URLs from the audited site as untrusted (curl fetches only http and https, with limits), checks AI search bots apart from AI training bots, and marks checks it could not do as `Not verified`.

Older releases: [GitHub releases](https://github.com/LudaLunizz/slashSEO/releases).

## License

Copyright © 2026 LudaLunizz.

slashSEO is dual-licensed: use it under the MIT License ([LICENSE-MIT](LICENSE-MIT)) or the GNU General Public License v3.0 only ([LICENSE-GPL-3.0](LICENSE-GPL-3.0)), whichever you prefer (SPDX: `MIT OR GPL-3.0-only`). It comes with no warranty.

Contact: hello@ludalunizz.com.
