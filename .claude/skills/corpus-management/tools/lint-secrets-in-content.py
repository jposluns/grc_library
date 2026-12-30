#!/usr/bin/env python3
"""Detect accidentally-committed secrets in library content.

An openly-published (CC BY-SA 4.0) library leaking real credentials would be a serious
failure. This linter scans every tracked file for high-confidence secret
patterns, whatever its ending or folder, and every line of it, inside a
fenced code block or not. An adopter's ``extra_exempt_dirs`` overlay is read
too: a credential is never committed, in any directory. Only the files named
in EXEMPT_FILES are left out. The pattern families currently implemented
(SECRET_PATTERNS):

  - AWS access key IDs (AKIA / AGPA / AIDA / AROA / AIPA / ANPA / ANVA /
    ASIA prefix + 16 chars).
  - GitHub tokens: classic personal (ghp_), OAuth (gho_), user-to-server
    (ghu_), server-to-server (ghs_), and refresh (ghr_).
  - GitLab personal access tokens (glpat- prefix).
  - Slack tokens (xoxb / xoxa / xoxp / xoxr / xoxs).
  - Stripe live keys (sk_live_ and rk_live_ restricted variants).
  - SendGrid API keys (SG.<22>.<43> pattern).
  - Google API keys (AIza prefix + 35 chars).
  - Private-key PEM headers (RSA, DSA, EC, OPENSSH, PGP).
  - JWT-shaped strings with plausibly long header / payload / signature.

The regex set is informed by ClawGuard's published sanitizer-engine
patterns (recorded in [`governance/register-ai-security-tooling-landscape.md`](register-ai-security-tooling-landscape.md))
and the detect-secrets project's default rules. No entropy-based check
is implemented; every pattern requires a structural prefix to avoid
prose-text false positives.

The linter is deliberately conservative: each pattern requires enough
structural detail to avoid false positives on library prose discussing
secret formats. The dev-security standards and the AI security standard
discuss secrets at length; they exempt themselves only where they
contain documentation-format examples.

Scope of a run without paths: every file in the git index, plus the untracked
files the shared walk lists (SCAN_SUFFIXES endings, ``tests/tmp`` included).
Without an index of its own (a downloaded copy) it reads every file outside
``.git`` and says so. A path given by name is read whatever its ending.

The working copy of a tracked file is read, and so is the content the index holds
for it when that is not the same: a file that is deleted, locked, marked
skip-worktree or changed since it was staged is checked as it would be committed,
and shown as "(staged content)". The index a commit hook is given is read besides the
repository's own. A submodule is named in a NOTE line: this index does not list its
files, so the check is to be run in it.

Usage:
    python3 .claude/skills/corpus-management/tools/lint-secrets-in-content.py
    python3 .claude/skills/corpus-management/tools/lint-secrets-in-content.py path1 path2 ...

Exit codes:
    0   no findings
    1   one or more suspected secret patterns present
    2   a listed file was gone when read (removed mid-scan), cannot be read, is not
        UTF-8 text, or is larger than the engine's MAX_BYTES (100 MiB, which bounds the
        time one file can take); the scan is incomplete, so it names the file and
        refuses to pass after reporting any findings in the files it read. A binary
        file (an ending outside SCAN_SUFFIXES, and a NUL byte or a known header such as
        that of a PDF) is read as bytes and as UTF-16 instead
"""

from __future__ import annotations

import argparse
import errno
import sys
from pathlib import Path

import aiqt_bootstrap  # noqa: E402,F401  # single shim: AIQT pack .claude/aiqt/tools/ (aiqt_corpus via sys.modules, not sys.path)
from lint_common import guard_explicit_paths_cwd, REPO_ROOT, IndexFile, index_files, is_exempt_file, iter_targets, refuse_unread, refuse_vanished, scan_listed, staged_versions, walk_files_pruned  # noqa: E402  # grc-config/store, stays local

PACK_TOOLS = Path(__file__).resolve().parent.parent / "src" / "tools"

DEFAULT_PATHS = [str(REPO_ROOT)]

# The endings the walk of untracked files lists, and the ones that must be text: a
# tracked file is read whatever its ending, but only another ending may be binary.
SCAN_SUFFIXES = {".md", ".py", ".yaml", ".yml", ".json", ".toml", ".txt"}

# Files exempt because they document secret formats by design.
EXEMPT_FILES = {
    "lint-secrets-in-content.py",
    # Linter regression tests deliberately embed pattern-shaped strings
    # in fixture content. The test file is itself the canonical place
    # those patterns appear as test inputs.
    "test_linters.py",
    # The gate-mutation probe's variant library deliberately embeds
    # pattern-shaped payloads (an AWS documentation-format example key,
    # dash characters) as the defect strings the probe seeds into a
    # disposable repo copy to test each gate's detection width. Same
    # rationale as test_linters.py: the fixture is the canonical place
    # those patterns appear as probe inputs.
    "gate-mutation-variants.json",
    # The pack-owned engine (gate_lint_secrets_in_content.py) now holds the
    # SECRET_PATTERNS, so it documents the secret formats by design exactly as
    # this wrapper did before the transfer; exempt it for the same reason.
    "gate_lint_secrets_in_content.py",
}


def _engine():
    """Import the pack-owned engine, ensuring its .claude/skills/corpus-management/src/tools/ dir is importable."""
    pack_tools = str(PACK_TOOLS)
    if pack_tools not in sys.path:
        sys.path.insert(0, pack_tools)
    import gate_lint_secrets_in_content  # the pack-owned engine (source of record)
    return gate_lint_secrets_in_content


def scan(path: Path) -> list[tuple[int, str, str]]:
    """Thin shim delegating to the pack engine's pure check.

    Kept in the wrapper as a module-global because the scan-scope regression
    test patches ``mod.scan`` and runs ``main``; the SECRET_PATTERNS and the
    check live in the pack engine (gate_lint_secrets_in_content.py).
    """
    return _engine().scan(path, binary_ok=path.suffix not in SCAN_SUFFIXES)


def select_targets(paths: list[str]) -> tuple[list[Path], list[IndexFile]]:
    """The files under ``paths`` to read (the shared walk, then every tracked file), and
    the index entries whose staged content is to be read where it differs.

    The adopter overlay and the default exempt directories do not narrow the tracked
    files; only EXEMPT_FILES does.
    """
    targets = iter_targets(
        paths,
        suffixes=SCAN_SUFFIXES,
        exclude_default_roots=False,  # Preserve source-tree safety coverage.
        exempt_files=EXEMPT_FILES,
        adopter_exempt=False,  # An overlay exemption never covers a credential.
    )
    roots = [Path(p).resolve() for p in paths]
    named = [r for r in roots if r.is_file()]
    indexed = index_files(REPO_ROOT)
    if indexed is None:
        print("NOTE: no git index of this tree to list; reading every file outside .git.",
              file=sys.stderr)
        indexed = []
        listed = [f for r in roots if r.is_dir() for f in walk_files_pruned(r, r / ".git")]
    else:
        listed = [entry.path for entry in indexed]
    seen = set(targets)
    for f in named + listed:
        if f in seen or not any(f.is_relative_to(r) for r in roots):
            continue
        if f.is_file() and not is_exempt_file(f, EXEMPT_FILES):
            targets.append(f)
            seen.add(f)
    staged = [entry for entry in indexed if any(entry.path.is_relative_to(r) for r in roots)
              and not is_exempt_file(entry.path, EXEMPT_FILES)]
    return targets, staged


def scan_staged(entry: IndexFile, data: bytes | None) -> list[tuple[int, str, str]]:
    """The findings in ``data``, the content the index holds for ``entry``."""
    if data is None:
        raise OSError(errno.EIO, "git cannot give the content the index holds")
    return _engine().scan_bytes(data, binary_ok=entry.path.suffix not in SCAN_SUFFIXES)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Detect accidentally-committed secrets in library content."
    )
    parser.add_argument("paths", nargs="*", default=None)
    args = parser.parse_args(argv[1:])
    # Explicit paths are refused when missing or outside this tree, else normalized.
    args.paths = guard_explicit_paths_cwd(args.paths, repo_root=REPO_ROOT) if args.paths else DEFAULT_PATHS
    targets, staged = select_targets(args.paths)
    grouped: dict[Path, list[tuple[int, str, str]]] = {}
    vanished: list[Path] = []
    unread: list[tuple[Path, str]] = []
    for t in targets:
        # The default walk lists tests/tmp, whose fixtures a concurrent run can remove mid-scan.
        findings = scan_listed(lambda: scan(t), t, vanished, unread)
        if findings:
            grouped[t] = findings
    for entry in staged:
        if entry.mode == "160000":
            print(f"NOTE: {entry.path.relative_to(REPO_ROOT)}: a submodule; this index does "
                  f"not list its files, so run the check in it.", file=sys.stderr)
    files = [entry for entry in staged if entry.mode != "160000"]
    for entry, data in staged_versions(files, _engine().MAX_BYTES, repo_root=REPO_ROOT):
        shown = entry.path.with_name(entry.path.name + " (staged content)")
        findings = scan_listed(lambda: scan_staged(entry, data), shown, vanished, unread)
        targets.append(shown)
        if findings:
            grouped[shown] = findings
    if unread:
        refuse_unread(unread)
    if not grouped:
        if vanished:
            return refuse_vanished(vanished)
        if unread:
            return 2
        print(f"OK: no suspected secret patterns (scanned {len(targets)} files).")
        return 0
    total = 0
    for path, findings in sorted(grouped.items()):
        try:
            rel = path.relative_to(REPO_ROOT)
        except ValueError:
            rel = path
        print(f"=== {rel} ===")
        for lineno, label, redacted in findings:
            print(f"  L{lineno} [secret-pattern] {label}: {redacted}")
        total += len(findings)
    print(f"\nFAIL: {total} suspected secret(s) across {len(grouped)} file(s).")
    print(
        "Possible accidentally-committed secrets detected. Investigate each "
        "finding: if a real secret was committed, rotate it immediately and "
        "purge from git history. If the match is documentation prose, change "
        "the example value to one that does not match the secret pattern."
    )
    # The findings in the files read are reported first; a vanished file still refuses the pass.
    if vanished:
        return refuse_vanished(vanished)
    return 2 if unread else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
