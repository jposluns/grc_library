#!/usr/bin/env python3
"""Broken-internal-link audit (grc gate 3): pack-owned engine (source of record).

Detect an internal markdown link whose target does not resolve to an existing path
inside the repository. External targets (http/https/mailto/tel/ftp, or a pure
``#`` fragment) are not checked; a trailing ``#anchor`` is stripped before
resolution; a link inside a fenced code block is illustrative content and is
skipped (the shared fence-aware scan toggles on each fence line).

Engine/wrapper split: this engine carries the PURE check
(``LINK_RE``, ``EXTERNAL``, ``resolve_link``, ``check_file``) and a ``run`` that
groups + reports; the project wrapper (``.claude/skills/corpus-management/tools/lint-links.py``) supplies the grc
scan scope (the default roots, the markdown selector) and the repository root, so
this engine holds no scan-scope or project-path policy and is repository-root-free
(``repo_root`` is a parameter, never a module global).

Exit codes (the wrapper returns these): 0 clean; 1 one or more broken links.
"""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

try:
    from aiqt_corpus import is_fence_line
except ImportError as exc:  # fail loud: broken setup, never silently worked around
    raise ImportError(
        "the aiqt_corpus module is unavailable: run through the project wrapper "
        "(python3 .claude/skills/corpus-management/tools/lint-links.py), which bootstraps the vendored copy, or put "
        "the AIQT pack's tools/ on sys.path (AIQT_PACK_ROOT)."
    ) from exc

# Match a markdown link target: ``](target)`` where target has no whitespace.
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
# The other shapes: ``<target>``, which may hold spaces, or ``target``, then an
# optional title in double quotes, single quotes or brackets.
_TITLE = r"""(?:\s+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\)))?\s*"""
_TITLED_LINK_RE = re.compile(r"\]\(\s*(?:<([^<>]*)>|([^)\s]+))" + _TITLE + r"\)")
# A reference definition, ``[label]: target "title"``, alone on its line and
# optionally in a blockquote. ``[^1]: text`` is a footnote, not a definition.
_REF_DEF_RE = re.compile(
    r"^[ \t]*(?:>[ \t]*)*\[(?!\^)[^\]]+\]:\s*(?:<([^<>]*)>|(\S+))" + _TITLE + r"$")
# A plain definition target that names a path: it opens with /, ./ or ../, ends
# with a slash or has a file extension. "[TODO]: pending" is prose, no broken link.
_PATH_SHAPE_RE = re.compile(r"\.{0,2}/|.*/(?:#|$)|[^#?]*\.[A-Za-z]\w*(?:[#?]|$)")
# The markers that open a list item, a block quote mark before them included.
_LIST_ITEM_RE = re.compile(r"[ >]*(?:(?:[-*+]|\d{1,9}[.)]) +)+")
# A code span closed on its own line: a sample in one is not a link.
_CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
# Targets that are not internal file references (left unchecked).
EXTERNAL = re.compile(r"^(https?:|mailto:|tel:|ftp:|#)")


def resolve_link(source: Path, target: str) -> Path:
    """Resolve ``target`` relative to the directory containing ``source``."""
    # Strip fragment (#anchor) from the end of the target.
    target_no_anchor = target.split("#", 1)[0]
    if not target_no_anchor:
        return source  # pure-anchor link
    return (source.parent / target_no_anchor).resolve()


def _indents(text: str) -> list[int]:
    """The columns before the text of a line and before each of its block quote
    marks. The first column after a mark belongs to the mark."""
    gaps = re.match(r"[ >]*", text).group().split(">")
    return [max(0, len(gap) - (n > 0)) for n, gap in enumerate(gaps)]


def _link_targets(line: str, in_indented_code: bool = False) -> list[str]:
    """Every link target on ``line``. ``](target)`` and ``](<target>)`` without a
    space are read everywhere, a sample in a code span included; a target with a
    space or a title, and a reference definition, only outside code spans, and the
    definition not in an indented code block either."""
    targets = [re.sub(r"^<(.*)>$", r"\1", m.group(1)) for m in LINK_RE.finditer(line)]
    shown = _CODE_SPAN_RE.sub("`", line)
    definition = None if in_indented_code else _REF_DEF_RE.match(shown)
    if definition and definition.group(2) and not _PATH_SHAPE_RE.match(definition.group(2)):
        definition = None
    for m in [*([definition] if definition else []), *_TITLED_LINK_RE.finditer(shown)]:
        target = m.group(2) if m.group(1) is None else m.group(1)
        if target not in targets:
            targets.append(target)
    return targets


def check_file(path: Path, *, repo_root: Path) -> list[tuple[int, str, str]]:
    """Return ``(lineno, target, reason)`` for each broken internal link in ``path``.

    Four columns of indent make a code block, counted from the text of the last
    list item. The item stays open until a line without indent follows a blank one;
    in doubt a definition is read, not skipped."""
    findings: list[tuple[int, str, str]] = []
    in_code = False
    item = 0  # the column where the text of the open list item starts; 0: none is open
    after_blank = True
    with path.open("r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.rstrip("\n")
            if is_fence_line(line):
                in_code = not in_code
                continue
            if in_code:
                continue
            text = line.expandtabs(4) + " "
            indents = _indents(text)
            in_indented_code = max(indents) > item + 3
            marker = None if in_indented_code else _LIST_ITEM_RE.match(text)
            if marker:
                _, mark, rest = marker.group().rpartition(">")
                item = len(rest) - bool(mark and rest[0] == " ")
            elif after_blank and not max(indents) and text.strip(" >"):
                item = 0
            after_blank = not text.strip(" >")
            for target in _link_targets(line, in_indented_code):
                if EXTERNAL.match(target):
                    continue
                resolved = resolve_link(path, target)
                # The resolved path must exist and be inside repo_root.
                try:
                    resolved.relative_to(repo_root)
                except ValueError:
                    findings.append((lineno, target, "resolves outside repo"))
                    continue
                if not resolved.exists():
                    findings.append((lineno, target, "target does not exist"))
    return findings


def run(files: list[Path], *, repo_root: Path) -> int:
    grouped: dict[str, list[tuple[int, str, str]]] = defaultdict(list)
    total = 0
    for f in files:
        for finding in check_file(f, repo_root=repo_root):
            grouped[f.relative_to(repo_root).as_posix()].append(finding)
            total += 1

    if not grouped:
        print("OK: no broken links.")
        return 0

    for relpath in sorted(grouped):
        print(f"=== {relpath} ===")
        for lineno, target, reason in grouped[relpath]:
            print(f"  L{lineno} -> {target}  ({reason})")

    print(f"\nFAIL: {total} broken link(s) across {len(grouped)} file(s).")
    return 1
