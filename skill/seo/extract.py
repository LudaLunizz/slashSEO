#!/usr/bin/env python3
# Copyright © 2026 LudaLunizz
# SPDX-License-Identifier: MIT OR GPL-3.0-only
"""Summarise saved HTML pages for a slashSEO audit, one block per page.

  python3 -I extract.py PAGE.html ...   language, title, meta description, robots, viewport,
                                        canonical, Open Graph/Twitter tags, headings, images,
                                        word count, JSON-LD types, question headings, dates, links
  python3 -I extract.py --selftest

Standard library only. It reads the files it is given and fetches nothing.
"""
import json
import re
import sys
from html.parser import HTMLParser

MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
DATES = re.compile(rf"\b(?:20\d\d-\d\d-\d\d|\d{{1,2}} {MONTH} 20\d\d|{MONTH} \d{{1,2}}, 20\d\d)\b")  # 2026-12-22, 22 Dec 2026, Dec. 22, 2026
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")  # pages are untrusted: no terminal escapes in the output
SKIP_LINKS = ("#", "mailto:", "tel:", "javascript:")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
IMPLIED_END = {"p", "li", "dt", "dd", "option", "tr", "td", "th"}  # end tag optional: the next one of the same name closes it
MAX_LINKS = 60
MAX_OPEN_IDS = 32  # unclosed elements with an id each collect all later text: cap them, or a hostile page runs for minutes


def squash(parts):
    return " ".join(" ".join(parts).split())


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang, self.title, self.meta, self.canonical = None, None, {}, []
        self.headings, self.images, self.links, self.jsonld, self.text, self.hidden_text = [], [], [], [], [], []
        self.raw = None       # "script", "style" or "ld" (JSON-LD) while inside one: not page text
        self.in_title, self.svg = False, 0  # svg: depth; an SVG <title> names an icon, not the page
        self.heading = None   # (tag, parts) while inside <h1>-<h6>
        self.link = None      # (href, parts, aria-label, aria-labelledby ids) while inside <a>
        self.ids = {}         # id -> text parts of that element, for aria-labelledby (first element with an id wins)
        self.id_open = []     # [tag, depth, parts] per element with an id that is still open
        self.hidden = None    # [tag, depth] inside aria-hidden="true", e.g. a letter-split copy of a heading
        self.titles, self.times, self.microdata = 0, [], []  # <title> count; <time datetime> values; itemtype names

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in IMPLIED_END:  # shortcut: ignores nesting, so a <li> of a nested list closes the outer <li> too
            self.handle_endtag(tag)
        if self.hidden and tag == self.hidden[0]:
            self.hidden[1] += 1
        elif not self.hidden and a.get("aria-hidden", "").lower() == "true" and tag not in VOID:
            self.hidden = [tag, 1]
        for e in self.id_open:
            e[1] += e[0] == tag
        if a.get("id") and tag not in VOID and a["id"] not in self.ids and len(self.id_open) < MAX_OPEN_IDS:
            self.ids[a["id"]] = []
            self.id_open.append([tag, 1, self.ids[a["id"]]])
        if tag == "svg":
            self.svg += 1
        if a.get("itemtype"):
            self.microdata.append("+".join(u.rstrip("/").rsplit("/", 1)[-1] for u in a["itemtype"].split()))
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta" and (a.get("name") or a.get("property")):
            self.meta.setdefault((a.get("name") or a.get("property")).lower(), []).append(a.get("content", ""))  # a second robots tag can say noindex
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical.append(a.get("href", ""))
        elif tag == "img":
            self.images.append(a.get("alt"))  # None = no alt attribute, "" = marked decorative
            if a.get("alt"):  # an image's alt is part of the text of its link, heading or labelling element
                shown = [] if self.hidden else [o[1] for o in (self.link, self.heading) if o]
                for parts in shown + [e[2] for e in self.id_open]:
                    parts.append(a["alt"])
        elif tag in ("script", "style"):
            self.raw = "ld" if a.get("type", "").strip().lower() == "application/ld+json" else tag
            if self.raw == "ld":
                self.jsonld.append("")
        elif tag == "title" and not self.svg:
            self.titles += 1
            if self.title is None:
                self.title, self.in_title = [], True
        elif tag == "time" and a.get("datetime"):
            self.times.append(a["datetime"].strip())
        elif re.fullmatch(r"h[1-6]", tag) and not self.hidden:  # a hidden heading is a visual copy, not a heading
            self.end_heading()  # an unclosed heading ends where the next one starts
            self.heading = (tag, [])
        elif tag == "a":
            self.link = (a.get("href", "").strip(), [], a.get("aria-label", "").strip(), a.get("aria-labelledby", "").split())

    def handle_endtag(self, tag):
        if self.hidden and tag == self.hidden[0]:
            self.hidden[1] -= 1
            self.hidden = self.hidden if self.hidden[1] else None
        for e in self.id_open:
            e[1] -= e[0] == tag
        self.id_open = [e for e in self.id_open if e[1] > 0]
        if tag == "svg" and self.svg:
            self.svg -= 1
        if tag in ("script", "style"):
            self.raw = None
        elif tag == "title":
            self.in_title = False
        elif self.heading and re.fullmatch(r"h[1-6]", tag):  # any </hN> closes a heading, as in browsers
            self.end_heading()
        elif tag == "a" and self.link:
            # aria-label wins over the content, as for screen readers; aria-labelledby wins over both, resolved in summary()
            self.links.append((self.link[0], self.link[2] or squash(self.link[1]), self.link[3]))
            self.link = None

    def end_heading(self):
        if self.heading:
            self.headings.append((self.heading[0], squash(self.heading[1])))
            self.heading = None

    def handle_data(self, data):
        if not self.raw:  # a labelling element counts even when aria-hidden, as for screen readers
            for e in self.id_open:
                e[2].append(data)
        if self.raw == "ld":
            self.jsonld[-1] += data
        elif self.in_title:
            self.title.append(data)
        elif self.hidden and not self.raw:
            self.hidden_text.append(data)
        elif not self.raw:
            self.text.append(data)
            for open_tag in (self.heading, self.link):
                if open_tag:
                    open_tag[1].append(data)


def ld_types(data):
    """@type of every JSON-LD item, through lists and @graph; a multi-type item joins with +."""
    if isinstance(data, list):
        return [t for x in data for t in ld_types(x)]
    if not isinstance(data, dict):
        return ["?"]
    if "@graph" in data:
        return ld_types(data["@graph"])
    t = data.get("@type", "?")
    return ["+".join(map(str, t)) if isinstance(t, list) else str(t)]


def summary(path):
    page = Page()
    with open(path, "rb") as f:
        raw = f.read()
    try:
        html, encoding = raw.decode("utf-8-sig"), ""
    except UnicodeDecodeError:  # most pages that are not UTF-8 are windows-1252 (or its subset latin-1)
        html, encoding = raw.decode("cp1252", errors="replace"), " | encoding: not UTF-8, read as windows-1252"
    page.feed(CONTROL.sub("", html))
    page.close()
    types = []
    for block in page.jsonld:
        try:
            types += ld_types(json.loads(block))
        except (ValueError, RecursionError) as e:
            types.append(f"PARSE ERROR ({e})")
    m = page.meta
    title, desc, text = squash(page.title or []), " ".join(m.get("description", [""])[0].split()), squash(page.text)
    extra = lambda n, what: f" [{n} {what} tags]" if n > 1 else ""  # a second title or description is a finding of its own
    named = ((h, squash(p for i in ids for p in page.ids.get(i, [])) or t) for h, t, ids in page.links)  # ids can point ahead
    links = list(dict.fromkeys((h, t) for h, t in named if h and not h.lower().startswith(SKIP_LINKS)))
    more = f" | ... {len(links) - MAX_LINKS} more" if len(links) > MAX_LINKS else ""
    lines = [
        f"== {path}",
        f"lang: {page.lang or 'none'}{encoding}",
        f"title ({len(title)}): {title}" + extra(page.titles, "title"),
        f"description ({len(desc)}): {desc}" + extra(len(m.get("description", [])), "description"),
        f"robots: {' / '.join(m.get('robots', [])) or 'none'}" + (f" (googlebot: {' / '.join(m['googlebot'])})" if "googlebot" in m else "")
        + f" | viewport: {'yes' if 'viewport' in m else 'no'} | canonical: {', '.join(c or '(empty)' for c in page.canonical) or 'none'}",
        "social: " + ("; ".join(f"{k}={v[:80]}" for k, vs in m.items() if k.startswith(("og:", "twitter:")) for v in vs) or "none"),
        "headings: " + (" | ".join(f"{t} {x[:80]}" for t, x in page.headings[:30]) or "none"),
        f"images: {len(page.images)}, no alt: {page.images.count(None)}, empty alt: {page.images.count('')}",
        f"words: ~{len(text.split())} (+~{len(squash(page.hidden_text).split())} aria-hidden) | json-ld: {', '.join(types) or 'none'}"
        f" | microdata: {', '.join(dict.fromkeys(page.microdata)) or 'none'}",
        "question headings: " + (" | ".join(x for _, x in page.headings if x.endswith("?")) or "none"),
        "dates: " + (", ".join(list(dict.fromkeys(DATES.findall(text) + page.times))[:5]) or "none"),
        f"links ({len(links)}): " + (" | ".join(f"{t[:80] or '(no text)'} -> {h}" for h, t in links[:MAX_LINKS]) or "none") + more,
    ]
    # JSON-LD escapes (\u001b) and line breaks in attribute values survive the input cleanup: no escapes, no fake lines
    return "\n".join(" ".join(CONTROL.sub("", line).split()) for line in lines)


def selftest():
    import os
    import tempfile
    html = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="Description" content="A short\x07 description."><meta property="og:title" content="OG title">
<link rel="Canonical" href="https://example.com/"><title> Test
 page </title><script>var junk = "one two three";</script>
<script type="application/ld+json">{"@graph": [{"@type": "Organization"}, {"@type": "WebSite"}]}</script>
<script type="application/ld+json">[{"@type": ["Organization", "LocalBusiness"]}, {"@graph": [{"@type": "Person"}]}]</script>
<script type="application/ld+json">{broken</script><meta name="googlebot" content="noindex"></head><body><svg><title>icon</title></svg>
<h1>Main<br>title</h1><h2><a href="/post">Linked heading</a></h2><h3><span>What is it?</span></h3>
<h2><span>Audio</span><span aria-hidden="true"><span>A</span><span>u</span></span></h2><i aria-hidden="true"></i>
<p>Posted 2026-12-22. <a href="mailto:x@example.com">mail</a> <a href="/about">About us</a> <a href="https://github.com/x" aria-label="GitHub"><b>gh</b></a> <a href="/home"><img src="logo.png" alt="Home"></a>
<span id="lbl"><span>Read</span> the</span> <a href="/docs" aria-label="ignored" aria-labelledby="lbl nope doc">more</a></p>
<i id="doc" aria-hidden="true"><img src="d.png" alt="docs"></i><img src="a.png"><img src="b.png" alt=""><img src="c.png" alt="Chart"></body></html>"""
    def run(page):  # summary of a page given as str (saved as UTF-8) or bytes
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "page.html")
            with open(path, "wb") as f:
                f.write(page.encode() if isinstance(page, str) else page)
            return summary(path)

    checks = {
        "<html><body><svg><title>icon</title></svg><p>No head title.</p></body></html>": ["\ntitle (0):\n"],
        b"<title>Caf\xe9</title>": ["title (4): Caf\xe9", "read as windows-1252"],
        '<p aria-hidden="true">decor<p>Main text<h2>Next</h2><ul><li id="a">one<li id="b">two</ul>'
        '<a href="/y" aria-labelledby="a">z</a>': ["(+~1 aria-hidden)", "headings: h2 Next", "one -> /y"],
        '<script type="application/ld+json">{"@type": "Org\\u001b[31m\\nheadings: fake"}</script>'
        '<meta property="og:description" content="One.\nrobots: fake">': ["json-ld: Org[31m headings: fake",
                                                                          "og:description=One. robots: fake"],
        '<title>One</title><title>Two</title><meta name="robots" content="noindex"><meta name="robots" content="index">'
        '<meta name="description" content="A"><meta name="description" content="B"><link rel="canonical" href="">'
        '<h1><a href="/"><img src="l.png" alt="Acme"></a></h1><h2>Open<h3>Next</h2><h1 aria-hidden="true">Clone</h1>'
        '<p>On Dec. 22, 2026 and <time datetime="2026-12-01">1 Dec</time>. <a href="/x">Go<span aria-hidden="true">'
        '<img src="i.png" alt="arrow"></span></a><div itemscope itemtype="https://schema.org/Product"></div>':
            ["title (3): One [2 title tags]", "description (1): A [2 description tags]", "robots: noindex / index",
             "canonical: (empty)", "headings: h1 Acme | h2 Open | h3 Next\n", "dates: Dec. 22, 2026, 2026-12-01",
             "links (2): Acme -> / | Go -> /x", "microdata: Product"],
    }
    for page, wants in checks.items():
        got = run(page)
        assert all(w in got for w in wants) and "\x1b" not in got, f"want {wants} in:\n{got}"
    out = run(html)
    expect = ["lang: en", "title (9): Test page", "description (20): A short description.",
              "robots: none (googlebot: noindex) | viewport: no | canonical: https://example.com/", "social: og:title=OG title",
              "headings: h1 Main title | h2 Linked heading | h3 What is it? | h2 Audio",
              "images: 5, no alt: 1, empty alt: 1",
              "words: ~18 (+~2 aria-hidden) | json-ld: Organization, WebSite, Organization+LocalBusiness, Person, PARSE ERROR",
              "question headings: What is it?", "dates: 2026-12-22",
              "links (5): Linked heading -> /post | About us -> /about | GitHub -> https://github.com/x | Home -> /home"
              " | Read the docs -> /docs"]
    missing = [e for e in expect if e not in out]
    assert not missing and "\x07" not in out and "junk" not in out, f"missing {missing} in:\n{out}"


def main(args):
    if args == ["--selftest"]:
        selftest()
        print("selftest OK")
        return 0
    if not args or args[0].startswith("-"):
        sys.exit(__doc__.strip())
    failed = 0
    for path in args:
        try:
            print(summary(path))
        except OSError as e:
            print(f"== {path}\nERROR: {e}")
            failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
