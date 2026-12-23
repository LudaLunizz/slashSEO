# Contributing

Issues and pull requests are welcome. This file is the setup and the exact
commands; the [README](README.md) says what slashSEO does.

## Setup

| Path | What it is |
|---|---|
| `skill/seo/SKILL.md` | the skill instructions Claude follows |
| `skill/seo/report-template.html` | the dark A4 report layout |
| `skill/seo/extract.py` | summarises saved HTML pages (Python standard library) |

Nothing to build. To try a change, symlink `skill/seo` into a skills folder and run `/seo` on a site you own.

## Before you open a pull request

There is no CI (text and one standard-library script). Check by hand:

```sh
python3 skill/seo/extract.py --selftest
mkpdf skill/seo/report-template.html /tmp/check.pdf   # or: weasyprint skill/seo/report-template.html /tmp/check.pdf
```

The template must render as dark A4 pages, and the `SKILL.md` front matter must keep `name` and `description`.

## Conventions

- **GitHub Actions are pinned to a full commit SHA** with the version in a
  comment; Dependabot proposes updates.

## Issues and pull requests

Open an issue first for anything beyond a typo, saying what you want and why.
Work on a branch named `<issue number>-short-name`, and start the pull request
description with `Closes #<number>`. The maintainer merges with a rebase
(linear history).
