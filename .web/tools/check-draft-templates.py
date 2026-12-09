#!/usr/bin/env python3
"""Check the draft About, Adopt, Details and Licence page templates.

Reads .web/templates-draft/ beside this tools directory, prints one line per
check, and exits 1 when any check fails. The refusal rules mirror the draft
refusal guard in .web/build.py (refuse_draft_page): no en or em dash, literal
or entity-encoded; no style element, inline script, style attribute or on*
attribute; and no "what this is" framing. Standard library only.
"""

import re
import sys
from html import unescape
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates-draft"
PAGES = ("about.html", "adopt.html", "details.html", "license-draft.html")

EN_DASH = chr(0x2013)
EM_DASH = chr(0x2014)

REFUSALS = (
    ("an en dash", re.compile(EN_DASH)),
    ("an em dash", re.compile(EM_DASH)),
    ("an inline style element", re.compile(r"<style\b", re.I)),
    ("an inline script element", re.compile(r"<script\b(?![^>]*\bsrc=)", re.I)),
    ("a style attribute", re.compile(r"\sstyle\s*=", re.I)),
    ("an on* event attribute", re.compile(r"\son[a-z]+\s*=", re.I)),
    ('"what this is" framing', re.compile(r"what this is", re.I)),
)

CALLOUT = (
    "Jeff Posluns and the project teams prefer to publish openly. Under their "
    "policy, a project focused on tooling, skills, plugins or capabilities "
    "licenses its own work under the Apache License 2.0 by default. A project "
    "focused on written content licenses its own written content under "
    "Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0) and its own "
    "tooling under the Apache License 2.0, again by default. For a particular "
    "project, file or release, check its licence files and notices and the "
    "project's licence page where there is one; this policy does not itself "
    "grant any permission. The exceptions are separately stated terms, "
    "public-domain dedications, and rights the licences do not grant, such as "
    "names and marks. A later licensing change does not revoke permissions "
    "already granted under the Apache License 2.0 or CC BY-SA 4.0, and those "
    "grants keep their conditions; other terms govern themselves."
)

DETAILS_LINKS = (
    "{{BASE}}/documents/",
    "{{BASE}}/decide/",
    "{{BASE}}/crosswalk/",
    "{{BASE}}/standards/",
    "{{BASE}}/search/",
)

TOKEN = re.compile(r"\{\{[A-Z0-9_]+\}\}")
H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
OLD_LINK = re.compile(r"""href\s*=\s*["'][^"']*/(?:browse|install)/""", re.I)

results = []


def check(name, ok, detail=""):
    results.append(ok)
    line = f"{'PASS' if ok else 'FAIL'} {name}"
    if detail and not ok:
        line += f": {detail}"
    print(line)


def read(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def main():
    texts = {}
    for page in PAGES:
        path = TEMPLATES / page
        exists = path.is_file()
        check(f"{page} exists", exists, str(path))
        if exists:
            texts[page] = read(page)

    for page, html in texts.items():
        hits = [what for what, pattern in REFUSALS if pattern.search(html)]
        decoded = unescape(html)
        if EN_DASH in decoded and "an en dash" not in hits:
            hits.append("an encoded en dash")
        if EM_DASH in decoded and "an em dash" not in hits:
            hits.append("an encoded em dash")
        check(f"{page} refusal guard", not hits, ", ".join(hits))
        h1s = H1.findall(html)
        check(f"{page} has one h1", len(h1s) == 1, f"found {len(h1s)}")
        old = OLD_LINK.findall(html)
        check(f"{page} has no /browse/ or /install/ link", not old,
              ", ".join(old))

    if "about.html" in texts:
        html = texts["about.html"]
        browse_tokens = set(TOKEN.findall(read("browse.html")))
        about_tokens = set(TOKEN.findall(html))
        missing = sorted(browse_tokens - about_tokens)
        check("about.html keeps every browse.html token", not missing,
              "missing " + ", ".join(missing))
        check("about.html links Contributors",
              'href="{{BASE}}/contributors/"' in html)

    if "adopt.html" in texts:
        html = texts["adopt.html"]
        h1s = H1.findall(html)
        check("adopt.html h1 is exactly Adopt the library",
              h1s == ["Adopt the library"], repr(h1s))
        for word in ("zip", "download", "next", "chat"):
            found = word in html.lower()
            check(f'adopt.html has no "{word}"', not found)

    if "details.html" in texts:
        html = texts["details.html"]
        for link in DETAILS_LINKS:
            check(f"details.html links {link}", f'href="{link}"' in html)

    if "license-draft.html" in texts:
        html = texts["license-draft.html"]
        block = f'<div class="callout"><p>{CALLOUT}</p></div>'
        check("license-draft.html holds the callout byte for byte",
              block.encode("utf-8") in html.encode("utf-8"))
        for name in ("Creative Commons Attribution-ShareAlike 4.0",
                     "CC BY-SA 4.0", "Apache License 2.0"):
            check(f"license-draft.html names {name}", name in html)

    failed = results.count(False)
    print(f"{len(results)} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
