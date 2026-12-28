# Security policy

## Reporting a vulnerability

Please report it **privately**, not in a public issue.

Go to the **Security** tab of this repository, choose **Report a vulnerability**, and fill in the form. Only you and the maintainer can see the report.

Can't use the form, for example because you have no GitHub account? Write to hello@ludalunizz.com instead, with "Security" in the subject.

Please include:

- what happens and why you think it is a security problem,
- the steps to reproduce it,
- the slashSEO version (the commit or release) and your system.

You will get an acknowledgement as soon as I see the report. For a verified problem I aim to have a fix released within about 90 days, and I will tell you if it will take longer. If you want to be credited in the release notes, say so.

## Supported versions

Only the latest release gets security fixes.

## What is in scope

- The instructions in `skill/seo/SKILL.md`: what they tell the agent to fetch (only the audited site, plus a check that an outside link exists when a finding needs it, with page caps and robots.txt respected), run (`curl`, `extract.py`, a PDF renderer and, for pages that are empty without JavaScript, a headless Chromium or Chrome with its sandbox on; all already there, nothing is installed without asking) and write (only `./seo-audits/`). Only when you ask it to apply fixes does it also edit the site's source, on a branch or with a backup, and serve it on 127.0.0.1; it does not commit, push or deploy unless you ask.
- `skill/seo/extract.py`: it parses pages from the audited site. A page that makes it crash, hang, read or write other files, or put terminal escape codes in its output is in scope.
- The report template: anything in it that could run code or load remote content when opened or rendered.

## What is not a vulnerability by itself

- The agent reads text from the audited site. A hostile page can try prompt injection; the skill treats fetched pages as data, but the final guard is the agent's own permission system.
- The audit sends requests to the site you name, from your machine. Audit only sites you are allowed to crawl.
- Scores and findings are an AI's judgment of fetched HTML, not measurements.

## Disclosure

Please give me the time above before you publish details. When a fix is released I will publish a GitHub security advisory that names the affected versions.
