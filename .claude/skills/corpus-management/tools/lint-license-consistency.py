#!/usr/bin/env python3
"""Enforce the licence of every file: documents by their field, all files by the map.

The library's own documents are under CC BY-SA 4.0 and its own tools are under
Apache-2.0. Which file is which stands in one place, ``LICENSES/licence-map.toml``.

This linter makes two checks.

1. Every document declares its license in the canonical metadata block, as

       **License:** CC BY-SA 4.0

   and the wording must be exact. Variants like "CC BY-SA", "CC-BY-SA-4.0",
   "Creative Commons Attribution-ShareAlike", or "BY-SA 4.0" are drift, not
   synonyms (SPDX-style ``CC-BY-SA-4.0`` is reserved for machine-readable
   manifests such as ``CITATION.cff``, where it is canonical instead). A document
   that declares Apache-2.0 fails too.
2. Every tracked file has exactly one licence in the map. A file that no entry
   names fails, and so do an own document or web page under Apache-2.0, an own
   tool file under CC BY-SA 4.0 without a stated reason, a License field or an
   SPDX line that differs from the map, a document with a metadata block and no
   License field, an own text file that is not UTF-8, an entry for one exact
   file that is not tracked, a tracked symbolic link, and a licence text that is
   not the official one. A folder entry (``/**`` or ``/*.EXT``) that names no
   file is no finding, because a folder may be empty for a time.

The first check skips ``NOTICE.md`` files (EXEMPT_FILES); the second reads the
library's own ones. With explicit paths, both checks read only those paths, and
the second only the tracked files among them.

Usage:
    python3 .claude/skills/corpus-management/tools/lint-license-consistency.py
    python3 .claude/skills/corpus-management/tools/lint-license-consistency.py path1 path2 ...

Exit codes:
    0   no findings
    1   one or more findings
    2   the licence map is missing, unreadable or not in its exact form, git
        cannot list the tracked files, or one of them cannot be read
"""


from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import aiqt_bootstrap  # noqa: E402,F401  # single shim: AIQT pack .claude/aiqt/tools/ (aiqt_corpus via sys.modules, not sys.path)
from lint_common import (  # noqa: E402  # grc-config/store, stays local
    guard_explicit_paths_cwd, REPO_ROOT, iter_markdown_targets, require_own_git_dir)

PACK_TOOLS = Path(__file__).resolve().parent.parent / "src" / "tools"

DEFAULT_PATHS = [str(REPO_ROOT)]
MAP_REL = "LICENSES/licence-map.toml"

# Files the first check skips, by name: a NOTICE.md can qualify the licence scope,
# and a copied NOTICE.md carries its own project's licence. The second check
# reads the library's own NOTICE.md.
EXEMPT_FILES = {
    "NOTICE.md",
}


def _engine():
    """Import the pack-owned engine, ensuring its .claude/skills/corpus-management/src/tools/ dir is importable."""
    pack_tools = str(PACK_TOOLS)
    if pack_tools not in sys.path:
        sys.path.insert(0, pack_tools)
    import gate_lint_license_consistency  # the pack-owned engine (source of record)
    return gate_lint_license_consistency


def scan(path: Path) -> list[tuple[int, str]]:
    """Thin shim delegating to the pack engine's pure check.

    Kept in the wrapper as a module-global because the scan-scope regression
    test patches ``mod.scan`` and runs ``main``; the canonical string and the
    check live in the pack engine (gate_lint_license_consistency.py).
    """
    return _engine().scan(path)


def load_map(root: Path) -> dict:
    """The validated licence map of ``root``; LicenceMapError when it cannot be used."""
    engine = _engine()
    path = root / MAP_REL
    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
        raise engine.LicenceMapError("missing, or not a regular file")
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise engine.LicenceMapError(f"cannot be read: {exc}") from None
    return engine.parse_map(text)


def tracked_files(root: Path) -> list[str]:
    """Repository-relative paths git tracks under ``root``; OSError when git cannot say."""
    refusal = require_own_git_dir(root)
    if refusal:
        raise OSError(refusal)
    proc = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=False)
    if proc.returncode != 0:
        raise OSError(f"git ls-files exited {proc.returncode}: "
                      f"{proc.stderr.decode('utf-8', errors='replace').strip()}")
    names = proc.stdout.decode("utf-8", errors="surrogateescape").split("\0")
    listed = sorted({name for name in names if name})
    if not listed:
        raise OSError("git ls-files lists no tracked file, so nothing can be checked")
    return listed


def check_map(root: Path, paths: list[str] | None) -> tuple[dict[str, list[tuple[int, str]]], int]:
    """The licence-map findings of ``root``, by path, and the number of files checked.

    ``paths`` limits the check to those absolute paths and what lies below them;
    the findings about the map itself are then left out.
    """
    engine = _engine()
    licence_map = load_map(root)
    tracked = tracked_files(root)
    findings: dict[str, list[tuple[int, str]]] = {}
    if paths is None:
        chosen = tracked
        own = [(1, msg) for msg in engine.map_findings(tracked, licence_map)]
        for name, digest in engine.TEXT_SHA256.items():
            text = root / licence_map["licences"][name]["text"]
            if not text.is_file() or hashlib.sha256(text.read_bytes()).hexdigest() != digest:
                own.append((1, f"the text of {name} is not the official licence text"))
        if own:
            findings[MAP_REL] = own
    else:
        limits = [Path(p) for p in paths]
        chosen = [rel for rel in tracked
                  if any((root / rel) == limit or limit in (root / rel).parents for limit in limits)]
    for rel in chosen:
        found = [(1, msg) for msg in engine.file_findings(rel, licence_map)]
        path = root / rel
        if path.is_symlink():
            found.append((1, "a symbolic link: the licence of what it leads to is not stated"))
        elif path.is_file():
            text = engine.decode_text(rel, path.read_bytes())
            # Only a Markdown file is also read when it is copied: the terms file decides for the rest.
            area = engine.area_of(rel, licence_map)
            if text is None and (path.suffix.lower() == ".md" or area is None or area["origin"] == "own"):
                found.append((1, "not UTF-8, so its licence statement cannot be read"))
            found.extend(engine.text_findings(rel, text or "", licence_map))
        if found:
            findings.setdefault(rel, []).extend(found)
    return findings, len(chosen)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Enforce the licence of every file, from its License field and the licence map."
    )
    parser.add_argument("paths", nargs="*", default=None)
    args = parser.parse_args(argv[1:])
    # Explicit paths are refused when missing or outside this tree, else normalized.
    explicit = guard_explicit_paths_cwd(args.paths, repo_root=REPO_ROOT) if args.paths else None
    engine = _engine()
    canonical = engine.CANONICAL_LICENSE
    targets = iter_markdown_targets(explicit or DEFAULT_PATHS, exempt_files=EXEMPT_FILES)
    grouped: dict[str, list[tuple[int, str]]] = {}
    for t in targets:
        findings = scan(t)
        if findings:
            rel = t.relative_to(REPO_ROOT) if t.is_relative_to(REPO_ROOT) else t
            grouped[rel.as_posix()] = list(findings)
    try:
        mapped, checked = check_map(REPO_ROOT, explicit)
    except engine.LicenceMapError as exc:
        print(f"ERROR: {MAP_REL}: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: the tracked files cannot be checked: {exc}", file=sys.stderr)
        return 2
    for rel, findings in mapped.items():
        grouped.setdefault(rel, []).extend(findings)
    if not grouped:
        print(f"OK: all License fields are exactly {canonical!r} (scanned {len(targets)} files), and "
              f"{checked} tracked file(s) have the licence {MAP_REL} gives them.")
        return 0
    total = 0
    for rel, findings in sorted(grouped.items()):
        print(f"=== {rel} ===")
        for lineno, msg in sorted(set(findings)):
            print(f"  L{lineno} [license-consistency] {msg}")
            total += 1
    print(f"\nFAIL: {total} license-consistency finding(s) across {len(grouped)} file(s).")
    print(f"A document's License field must be exactly {canonical!r}, and {MAP_REL} must give every "
          f"tracked file its licence.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
