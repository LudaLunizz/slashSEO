# Contributing

Issues and pull requests are welcome. This file is the setup and the exact
commands; the [README](README.md) says what slashSEO does.

## Setup

| Path | What it is |
|---|---|
| `skill/seo/SKILL.md` | the skill instructions Claude follows |
| `skill/seo/report-template.html` | the dark A4 report layout |

Nothing to build. To try a change, symlink `skill/seo` into a skills folder and run `/seo` on a site you own.

## Before you open a pull request

There is no CI yet (no code, only text). Check by hand:

```sh
mkpdf skill/seo/report-template.html /tmp/check.pdf   # or: weasyprint skill/seo/report-template.html /tmp/check.pdf
```

The template must render as dark A4 pages, and the `SKILL.md` front matter must keep `name` and `description`.

## Conventions

- **GitHub Actions are pinned to a full commit SHA** with the version in a
  comment; Dependabot proposes updates.

## Issues and pull requests

Open an issue first for anything beyond a typo, saying what you want and why.
Work on a branch named `<issue number>-short-name`, and start the pull request
description with `Closes #<number>`. Wait for CI to be green; the maintainer
merges with a rebase (linear history).
