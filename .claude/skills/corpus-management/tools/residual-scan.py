#!/usr/bin/env python3
"""Post-fix residual scan: find every carrier of a corrected token, full lines, no truncation.

When a fix corrects a token (a count, a title, a spelling, a value), the recurring
miss is the SIBLING carrier: the named occurrence is fixed while another carrier of
the same token survives in the same file or a parallel surface. In the earlier
repository the narrow-scan class recurred well past three occurrences (the point at
which a repeated miss becomes tooling): bare-token misses were among them, and four
fix-named-miss-sibling instances fell in a window of two pull requests alone. So the
deterministic scan step is tooling, not a checklist line.

Usage:
    python3 .claude/skills/corpus-management/tools/residual-scan.py TOKEN [TOKEN ...]
    python3 .claude/skills/corpus-management/tools/residual-scan.py --substring TOKEN ...
    python3 .claude/skills/corpus-management/tools/residual-scan.py --regex PATTERN ...
    python3 .claude/skills/corpus-management/tools/residual-scan.py --all TOKEN ...

Behaviour:
  - Scans every text surface in the working tree (markdown, python, shell,
    yaml, cff, toml, txt, json; the .git tree excluded; no git-tracked filter,
    so untracked local files are scanned too, erring toward recall), never an
    enumerated input set: an input-set scan self-corroborates a file-discovery
    omission.
  - Matches on word boundaries by default (the bare-token discipline: a
    phrasing-specific grep misses word-order variants); --substring disables the
    boundary, --regex treats each argument as a raw regular expression, and the
    two flags are mutually exclusive (exit 2 when combined). A token whose edge
    character is not a word character (a leading hyphen, a flag like --all)
    cannot match under the boundary lookarounds; use --substring for those.
  - Prints every hit as path:line-number followed by the FULL line, untruncated.
    A hit is READ IN FULL before it is triaged; never classify a hit from a
    truncated excerpt or from the match alone.
  - Labels each hit LIVE, FROZEN-RECORD (any dated per-run file DIRECTLY under
    a .working activity directory, depth two, any year: frozen-state archives
    quoting findings verbatim; a deeper-nested dated file conservatively
    labels LIVE), or LEDGER (append-only history surfaces: .working/CHANGELOG.md,
    its detailed mirror, DONE.md, the improvement-log register,
    and every per-activity history.md, where PRE-EXISTING entries legitimately
    quote old values; a hit in a line this PR ADDS is still live in substance).
    FROZEN-RECORD hits are suppressed unless --all is given; LEDGER hits are
    always shown because the tool cannot tell an old entry from a new one.
  - Exit code 2 when the default store cannot be used, 1 when any LIVE hit is found, else 0, so the scan chains as a
    completion check: fix, then `python3 .claude/skills/corpus-management/tools/residual-scan.py "old token"`
    must exit 0 (after the LEDGER hits are read and judged historical).

This is an aid, not a numbered audit gate: it has no fixed token vocabulary to
gate on (the tokens are per-fix), so it cannot run unattended in CI. The
authoritative gates still run (the full suite on the local server and in the
nightly sweep, the CI subset in the pull-request job); this tool makes the
bare-token and full-file-grep checks a deterministic step instead of a manual one.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_TOOLS_DIR = str(Path(__file__).resolve().parent)
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)
from lint_common import REPO_ROOT, resolve_working_dir, InaccessiblePath, print_no_store  # noqa: E402

TEXT_SUFFIXES = {".md", ".py", ".sh", ".yml", ".yaml", ".cff", ".toml", ".txt", ".json"}

EXCLUDED_DIRS = {".git", "node_modules", "__pycache__"}

# Historical-surface classification (LEDGER / FROZEN-RECORD / LIVE) lives in
# lint_common so residual-scan and the D9 orphan gate share one source. It is
# re-exported here for consumers that import these names from residual-scan.
from lint_common import (  # noqa: E402
    FROZEN_RECORD_RE,  # re-export: back-compat consumers import these FROM residual-scan
    LEDGER_PATHS,  # re-export: back-compat
    LEDGER_RE,  # re-export: back-compat
    classify,
)


def _extra_working_root() -> Path | None:
    """The resolved `.working/` dir when it lives OUTSIDE the public repo.
    Returns None when `.working/` is in-repo (already covered by the REPO_ROOT
    walk) or absent."""
    wd = resolve_working_dir(repo_root=REPO_ROOT)
    if wd is None:
        return None
    try:
        wd.relative_to(REPO_ROOT)
        return None  # in-repo: the REPO_ROOT walk already covers it
    except ValueError:
        return wd  # operational store or private-sibling fallback: walk it too


def _rel_for(path: Path) -> str:
    """Relpath used for classification. In-repo paths are relative to REPO_ROOT;
    an out-of-repo `.working/` file (operational store or private-sibling) is
    re-rooted to a ``.working/...`` rel so ``classify()`` (which keys on
    ``.working/`` prefixes) still matches."""
    try:
        return path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        wd = resolve_working_dir(repo_root=REPO_ROOT)
        return ".working/" + path.relative_to(wd).as_posix()


def iter_files() -> list[Path]:
    files = []
    roots = [REPO_ROOT]
    extra = _extra_working_root()
    if extra is not None:
        roots.append(extra)
    for root in roots:
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if any(part in EXCLUDED_DIRS for part in path.parts):
                continue
            files.append(path)
    return files


def build_patterns(tokens: list[str], substring: bool, regex: bool) -> list[re.Pattern]:
    patterns = []
    for token in tokens:
        if not token.strip():
            print("residual-scan: empty token rejected", file=sys.stderr)
            raise SystemExit(2)
        if regex:
            try:
                patterns.append(re.compile(token))
            except re.error as exc:
                print(f"residual-scan: invalid regex {token!r}: {exc}", file=sys.stderr)
                raise SystemExit(2)
        elif substring:
            patterns.append(re.compile(re.escape(token)))
        else:
            patterns.append(re.compile(r"(?<!\w)" + re.escape(token) + r"(?!\w)"))
    return patterns


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("tokens", nargs="+", help="corrected token(s) to hunt residuals of")
    parser.add_argument("--substring", action="store_true", help="match anywhere, no word boundary")
    parser.add_argument("--regex", action="store_true", help="treat tokens as raw regular expressions")
    parser.add_argument("--all", action="store_true", help="also show FROZEN-RECORD hits")
    args = parser.parse_args()

    if args.substring and args.regex:
        print("residual-scan: --substring and --regex are mutually exclusive", file=sys.stderr)
        return 2

    patterns = build_patterns(args.tokens, args.substring, args.regex)
    counts = {"LIVE": 0, "LEDGER": 0, "FROZEN-RECORD": 0}
    print_no_store("residual-scan")
    # A store that cannot be read is not scanned, so the scan cannot say "no hit": exit 2, not 1.
    try:
        files = iter_files()
    except InaccessiblePath as exc:
        print(f"residual-scan: cannot look up the private store ({exc})", file=sys.stderr)
        return 2

    for path in files:
        rel = _rel_for(path)  # logical key for classify()
        # Display the PHYSICAL location, not the synthetic .working/ classify-key
        # (the operational store has no working/ subdir; the prefix is a
        # classification device).
        disp = str(path) if rel.startswith(".working/") else rel
        label = classify(rel)
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as exc:
            print(f"WARN unreadable {disp}: {exc}", file=sys.stderr)
            continue
        for lineno, line in enumerate(lines, 1):
            if any(p.search(line) for p in patterns):
                counts[label] += 1
                if label == "FROZEN-RECORD" and not args.all:
                    continue
                print(f"[{label}] {disp}:{lineno}: {line}")

    suppressed = counts["FROZEN-RECORD"] if not args.all else 0
    print(
        f"\nresidual-scan: {counts['LIVE']} LIVE, {counts['LEDGER']} LEDGER, "
        f"{counts['FROZEN-RECORD']} FROZEN-RECORD hit(s)"
        + (f" ({suppressed} suppressed; use --all to show)" if suppressed else "")
    )
    if counts["LIVE"]:
        print("residual-scan: LIVE residual(s) remain; read each full line above before triage.")
        return 1
    print("residual-scan: no LIVE residuals; read any LEDGER hits to confirm they are historical entries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
