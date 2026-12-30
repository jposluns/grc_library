"""Shared helpers for the audit-programme linters in ``.claude/skills/corpus-management/tools/``.

This module exposes functions that, in the earlier repository, 11+
linters copied verbatim: the repository root constant, the
default-exempt-directory set, the markdown-target eligibility check,
the directory-walking target iterator, the UTF-8-safe text reader,
and the fenced-code-block-aware line iterator.

The module is deliberately minimal. It does not encapsulate per-linter
exemption lists, per-linter regex patterns, or per-linter scan logic;
each linter retains its own rule set, and the helpers expose hooks for
linters to pass their own exempt-file / exempt-directory sets.

Stdlib-only Python 3.14. No third-party dependencies.

Scope notes:

- ``REPO_ROOT`` is computed from this file's location: this file is
  ``.claude/skills/corpus-management/tools/lint_common.py``, so the repository root is
  ``parents[4]``. Linters that import this constant inherit the same value.
- ``DEFAULT_EXEMPT_DIRS`` mirrors the set that, in the earlier
  repository, 13+ linters defined inline (``.git``, ``node_modules``,
  ``__pycache__``, ``.claude``, ``.working``), the top-level
  ``references`` operational-prose dir, plus the three in-repo
  sibling-repo placeholder directories (``.ref``, ``.scratch``,
  ``.private``, whose stub-only invariant the sibling-repo stub-guard
  gate enforces). Linters that need further exempt directories beyond
  this shared default pass them via the ``exempt_dirs`` argument.
- ``resolve_sibling`` / ``sibling_placeholder_present`` locate a real
  sibling repository (``grc_library_ref``, or the ``scratch`` or
  ``private`` sibling) by short name, returning ``None`` when it is
  absent. Sibling-reaching ADVISORY tools route their default lookup
  through these so a portable clone with no sibling degrades to an
  advisory no-op (exit 0) rather than an error.
- ``iter_markdown_targets`` and ``is_markdown_target`` deliberately
  accept ``Iterable[str]`` for ``exempt_files`` so callers can pass a
  ``set``, ``frozenset``, or ``list`` interchangeably.
- ``iter_non_code_lines`` yields ``(lineno, line)`` skipping any line
  inside a fenced code block (lines bounded by fence lines: ``` ``` ```
  or ``~~~`` after at most three spaces of indent). The fence-start and
  fence-end lines are also skipped.
- ``print_degraded`` prints the ``DEGRADED:`` line of a gate that skips a
  check because the private store is absent, plus a GitHub Actions warning
  annotation when ``GITHUB_ACTIONS`` is ``true``.
- ``print_no_store`` prints the ``NO-STORE:`` line of a tool run with
  ``GRC_STORE=none``, the value that says there is no operational store.
"""

from __future__ import annotations

import datetime
import errno
import hashlib
import itertools
import json
import os
import re
import stat as _stat
import subprocess
import sys
import tempfile
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path, PureWindowsPath
from typing import NamedTuple

# Repository root: four levels above this file
# (``.claude/skills/corpus-management/tools/lint_common.py``).
REPO_ROOT: Path = Path(__file__).resolve().parents[4]

# Default directory parts that every linter skips when walking the
# repository. Frozen so callers cannot mutate the shared default.
# ``.claude`` holds this project's Claude Code AI-assistant config
# (project CLAUDE.md and draggable rule files copied from the
# vendored AIQT pack under .claude/aiqt/); like that pack directory, its
# contents are AI-context artefacts, not governed corpus documents,
# so the corpus linters skip it.
# ``.working`` held maintainer working state (per-run records from /validate and
# other maintainer-invoked activities): frozen-state archives the corpus linters
# skip. It has moved out of this public repository into the operational store,
# with the private sibling's ``.working/`` retained as a transitional fallback;
# the exempt-dir entry is retained so an in-repo ``.working`` (a maintainer
# mid-migration state, or an adopter's own) is still skipped if present.
DEFAULT_EXEMPT_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        "node_modules",
        "__pycache__",
        ".claude",
        ".working",
        # .claude/references/ holds operational REFERENCE prose relocated from the
        # gate-exempt .claude/CLAUDE.md: the per-turn-loaded governance detail read
        # at the PR-close-out boundary. It is operational machinery, not corpus
        # content, so it is exempt like .claude/ (the prose was exempt in its prior
        # home; this preserves that).
        # NOTE: "references" is a GENERIC dir name matched by bare component
        # (is_target checks `part in exempt_dirs`), so a future nested `references/`
        # under a SCANNED tree would be silently exempt. No such collision today (the
        # reference prose now lives in .claude/references/, and skill references/
        # subdirs too, all under already-exempt .claude/). Top-level anchoring is not
        # implemented; a change that adds a nested references/ must weigh this.
        "references",
        # In-repo sibling-repo placeholder slots: OPTIONAL stand-ins for the
        # grc_library_ref sibling and the scratch and private siblings. They are NOT
        # shipped by default (the maintainer runs the real siblings; an adopter opts
        # into an in-repo stub via /adopt), so these are normally absent. Kept exempt
        # so that IF an adopter materializes one (as a README-only stub, which the
        # stub-guard gate lint-sibling-placeholders.py keeps payload-free, or as a
        # functional checkout), the content gates skip it.
        ".ref",
        ".scratch",
        ".private",
    }
)

# Root-relative source trees excluded from corpus content selection.
# Safety callers can retain these trees with exclude_default_roots=False.
DEFAULT_EXEMPT_ROOTS: frozenset[str] = frozenset({".claude/skills/corpus-management/src"})


def is_default_exempt_root(
    path: str | Path, *, repo_root: Path | None = None,
) -> bool:
    """Match descendants of a default exempt root, including missing files.

    Relative paths are repository-relative. Outside paths and nested or
    similarly named directories do not acquire this exemption. None uses
    the current REPO_ROOT; it does not disable the policy.
    """
    root = (REPO_ROOT if repo_root is None else Path(repo_root)).resolve()
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = root / candidate
    try:
        rel = candidate.resolve().relative_to(root)
    except (ValueError, OSError):
        return False
    return any(
        len(rel.parts) > len(parts) and rel.parts[: len(parts)] == parts
        for parts in (Path(entry).parts for entry in DEFAULT_EXEMPT_ROOTS)
    )


# Project-document roots admitted ahead of the ``.claude`` part check, so that
# every gate examines the moved counterpart of every file it examined before the
# move. The move put the project registers, the project specifications and the
# adopter guides under ``.claude/``, which is in ``DEFAULT_EXEMPT_DIRS``; before
# the move the gates examined them as ``.project-governance/``, ``governance/``
# (and the root) and ``docs/``. Only the ``DEFAULT_EXEMPT_DIRS`` components of
# the admitted root prefix itself (that is, ``.claude``) are waived: a caller's
# own extra exempt directory, and every exempt component below the root
# (``__pycache__`` and the like), still applies, and the rest of ``.claude/``
# stays exempt. Repository-relative POSIX paths.
CORPUS_MANAGEMENT_DIR = ".claude/skills/corpus-management"
PROJECT_REGISTERS_DIR = f"{CORPUS_MANAGEMENT_DIR}/registers"
PROJECT_SPECS_DIR = f"{CORPUS_MANAGEMENT_DIR}/specs"
PROJECT_DOCS_DIR = f"{CORPUS_MANAGEMENT_DIR}/docs"
PROJECT_DOCUMENT_DIRS: tuple[str, ...] = (
    PROJECT_REGISTERS_DIR,
    PROJECT_SPECS_DIR,
    PROJECT_DOCS_DIR,
)
# The two maintainer files that ship in ``.working/``. Before the move they sat
# at the repository root as ``CHANGELOG.md`` and ``TODO.md``, and the
# root-walking gates (13 to 18, 20 to 26, 38, 39, 50, 67, 69, 80 and 97)
# examined them. They are admitted by name only: the rest of ``.working/``
# stays exempt as a working store.
SHIPPED_WORKING_FILES: tuple[str, ...] = (
    ".working/CHANGELOG.md",
    ".working/TODO.md",
)
# The tooling and test READMEs, examined as ``tools/README.md`` and
# ``tests/README.md`` before the move, and the shipped ``.working/`` files above.
PROJECT_DOCUMENT_FILES: tuple[str, ...] = (
    f"{CORPUS_MANAGEMENT_DIR}/tools/README.md",
    f"{CORPUS_MANAGEMENT_DIR}/tests/README.md",
    *SHIPPED_WORKING_FILES,
)
# Source trees the safety callers (``exclude_default_roots=False``: the secrets,
# PII, internal-reference and external-link-domain gates) scanned before the move
# as ``tools/``, ``.corpus-management/``, ``tests/``, the data files and the vendored
# AIQT pack. Admitted for those callers only, by the same rule as the
# project-document roots. The secrets gate also reads every tracked file, in any
# folder (:func:`index_files`), so this list does not bound it.
SAFETY_SOURCE_ROOTS: tuple[str, ...] = (
    f"{CORPUS_MANAGEMENT_DIR}/tools",
    f"{CORPUS_MANAGEMENT_DIR}/src",
    f"{CORPUS_MANAGEMENT_DIR}/tests",
    f"{CORPUS_MANAGEMENT_DIR}/data",
    f"{CORPUS_MANAGEMENT_DIR}/adopter-config.json",
    ".claude/aiqt",
)


def repo_relative_parts(
    path: str | Path, *, repo_root: Path | None = None,
) -> tuple[str, ...] | None:
    """``path``'s parts relative to the repository root, or None when outside it.

    Relative paths are repository-relative. The lexical spelling is tried first
    (a symlink keeps its own name), then the resolved one.
    """
    root = (REPO_ROOT if repo_root is None else Path(repo_root)).resolve()
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = root / candidate
    try:
        return Path(os.path.normpath(candidate.absolute())).relative_to(root).parts
    except ValueError:
        pass
    try:
        return candidate.resolve().relative_to(root).parts
    except (ValueError, OSError):
        return None


def admitted_root_length(rel_parts: tuple[str, ...], roots: Iterable[str]) -> int:
    """Number of leading ``rel_parts`` that form an entry of ``roots`` (a directory
    root admits everything below it, a file root itself), else 0."""
    for entry in roots:
        parts = Path(entry).parts
        if len(rel_parts) >= len(parts) and tuple(rel_parts[: len(parts)]) == parts:
            return len(parts)
    return 0


def has_exempt_part(
    rel_parts: tuple[str, ...],
    exempt_dirs: Iterable[str],
    *,
    admitted_roots: Iterable[str] = (),
) -> bool:
    """True when a repository-relative path has a component in ``exempt_dirs``.

    Inside an entry of ``admitted_roots`` the ``DEFAULT_EXEMPT_DIRS`` components of
    that entry's own prefix (``.claude``) are not counted; every other component,
    including the caller's own exempt names and anything below the root, is.
    """
    waived = admitted_root_length(rel_parts, admitted_roots)
    return any(
        part in exempt_dirs and not (index < waived and part in DEFAULT_EXEMPT_DIRS)
        for index, part in enumerate(rel_parts)
    )


def in_exempt_dir(
    path: str | Path,
    exempt_dirs: Iterable[str] = DEFAULT_EXEMPT_DIRS,
    *,
    repo_root: Path | None = None,
    exclude_default_roots: bool = True,
) -> bool:
    """True when ``path`` lies in one of ``exempt_dirs``, by the :func:`is_target` rule.

    The exempt names are tested on the repository-relative path (the path's own
    parts when it lies outside the repository), with the ``.claude`` prefix of the
    project-document roots (``PROJECT_DOCUMENT_DIRS``, ``PROJECT_DOCUMENT_FILES``)
    and, for ``exclude_default_roots=False`` safety callers, of
    ``SAFETY_SOURCE_ROOTS`` not counted. The gates that keep their own
    ``DEFAULT_EXEMPT_DIRS`` part check call this instead, so they see the moved
    registers, specifications and adopter guides as :func:`is_target` does.
    """
    rel_parts = repo_relative_parts(path, repo_root=repo_root)
    if rel_parts is None:
        return any(part in exempt_dirs for part in Path(path).parts)
    admitted: tuple[str, ...] = PROJECT_DOCUMENT_DIRS + PROJECT_DOCUMENT_FILES
    if not exclude_default_roots:
        admitted += SAFETY_SOURCE_ROOTS
    return has_exempt_part(rel_parts, exempt_dirs, admitted_roots=admitted)


# Root-relative test scratch tree: ``tests/tmp`` holds the regression
# suite's transient per-run fixtures (gitignored as ``/tests/tmp/``; created and
# removed while a sweep may be running), never corpus. The skip is OPT-IN
# (``skip_test_scratch`` on :func:`iter_targets`), set only by gates 48, 61, 73
# and 79, which in the earlier repository crashed on a fixture the suite
# deleted mid-walk. Two gates with their own directory walk call the same
# pruned walk directly instead: the stub-document gate
# (``lint-stub-documents.py``), and the orphan-document gate
# (``lint-orphan-documents.py``), for which a link from the scratch tree is not
# an inbound reference either. Every other caller, including the secrets and
# PII gates that keep source-tree coverage, still walks ``tests/tmp``. With the
# opt-in, a directory walk from outside it prunes the tree, so it is never
# entered (:func:`walk_files_pruned`). Root-anchored like the default exempt roots
# (a nested ``tests/tmp`` elsewhere is still walked), and an explicit argument
# naming a file or directory inside it is still scanned, so the suite's own
# fixtures stay reachable. A symlink outside the tree whose target is inside
# it is still listed; gates 48, 61, 73 and 79 refuse it by name if it is gone
# when read (:func:`scan_listed`). The stub-document and orphan-document gates
# refuse a listed file gone when read the same way (:func:`run_listed`).
# The scratch tree stays at the repository root, deliberately NOT under
# CORPUS_MANAGEMENT_DIR. Everything under ``.claude`` is in DEFAULT_EXEMPT_DIRS, so a
# fixture there is exempt even as an explicit argument and the linters under test
# scan 0 files; the strict explicit-path guards refuse a fixture outside the
# repository. The regression suite's FIXTURE_DIR is derived from this constant.
TEST_SCRATCH_ROOT: tuple[str, ...] = ("tests", "tmp")


def test_scratch_dir(repo_root: Path | None = None) -> Path:
    """Resolved :data:`TEST_SCRATCH_ROOT` (``tests/tmp``) under ``repo_root`` (default :data:`REPO_ROOT`)."""
    return (REPO_ROOT if repo_root is None else Path(repo_root)).resolve().joinpath(*TEST_SCRATCH_ROOT)


def walk_files_pruned(top: Path, prune: Path) -> Iterator[Path]:
    """Every non-directory entry under ``top``, never entering ``prune``.

    The same non-directory entries as ``top.rglob("*")`` (directory symlinks are
    not followed), except that ``prune`` is dropped from the walk before it is
    read: nothing under it is listed, and a scratch directory removed mid-walk is
    never opened. A directory that vanishes elsewhere is skipped, as
    :func:`os.walk` ignores ``scandir`` errors by default.
    """
    for dirpath, dirnames, filenames in os.walk(top):
        base = Path(dirpath)
        dirnames[:] = [d for d in dirnames if base / d != prune]
        for name in filenames:
            yield base / name


# Variables that point git at another repository, work tree or index.
_GIT_LOCATION_VARIABLES = frozenset({
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
})


class IndexFile(NamedTuple):
    """One entry of a git index: its path in the work tree, and the object it holds."""

    path: Path
    mode: str
    oid: str
    env: dict[str, str]  # the environment in which git finds that index and its objects


def _git_output(root: Path, env: dict[str, str], *args: str) -> bytes | None:
    """The output of a git command run at ``root``; None when git is missing or refuses."""
    try:
        return subprocess.run(["git", "-C", str(root), *args], env=env, stdin=subprocess.DEVNULL,
                              capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def index_files(repo_root: Path | None = None) -> list[IndexFile] | None:
    """Every entry of the index of ``repo_root``'s own repository, whatever its ending,
    then every entry of the index ``GIT_INDEX_FILE`` names that the first does not hold.

    The own index is read without the inherited variables that name another repository or
    index, so a hook started elsewhere cannot narrow the list. The second is the one a
    hook is given: ``git commit <path>`` builds an index of its own. It is read in the
    inherited environment as it stands. One that cannot be listed ends the run (exit 2).

    None when the root has no index of its own to read: git is missing or refuses, or the
    root is not the top level of a work tree (a downloaded copy, or one unpacked inside
    another repository). The caller must then read all files, not fewer.
    """
    root = (REPO_ROOT if repo_root is None else Path(repo_root)).resolve()
    inherited = dict(os.environ)
    own = {k: v for k, v in inherited.items() if k not in _GIT_LOCATION_VARIABLES}
    prefix = _git_output(root, own, "rev-parse", "--show-prefix")
    if prefix is None or prefix.strip():
        return None
    found: dict[tuple[Path, str], IndexFile] = {}
    for env in (own, inherited) if inherited.get("GIT_INDEX_FILE") else (own,):
        listing = _git_output(root, env, "ls-files", "-s", "-z")
        if listing is None:
            if env is own:
                return None
            print(f"ERROR: {inherited['GIT_INDEX_FILE']}: git cannot list this index, which "
                  f"GIT_INDEX_FILE names; refusing to pass.", file=sys.stderr)
            raise SystemExit(2)
        for record in filter(None, listing.split(b"\0")):
            entry, _, name = record.partition(b"\t")
            mode, oid, _stage = entry.decode("ascii").split()
            path = root / os.fsdecode(name)
            found.setdefault((path, oid), IndexFile(path, mode, oid, env))
    return list(found.values())


def _work_tree_holds(file: IndexFile, limit: int) -> bool:
    """True when the file in the work tree is, byte for byte, the object the index holds."""
    try:
        if not file.path.is_file():
            return False
        with file.path.open("rb") as stream:
            size = os.fstat(stream.fileno()).st_size
            digest = hashlib.new("sha1" if len(file.oid) == 40 else "sha256",
                                 b"blob %d\0" % size, usedforsecurity=False)
            return size <= limit and hashlib.file_digest(
                stream, lambda: digest).hexdigest() == file.oid
    except OSError:
        return False


def staged_versions(
    files: Iterable[IndexFile], limit: int, *, repo_root: Path | None = None,
) -> Iterator[tuple[IndexFile, bytes | None]]:
    """The content the index holds for each of ``files`` that the work tree does not hold.

    That is one rule for a file that is missing, locked, marked skip-worktree or changed
    since it was staged: what would be committed is read from git. At most ``limit`` + 1
    bytes are returned, so a caller can tell a larger one; None means git cannot give it.
    """
    root = (REPO_ROOT if repo_root is None else Path(repo_root)).resolve()
    differing = [f for f in files if not _work_tree_holds(f, limit)]
    for env, group in itertools.groupby(differing, key=lambda f: f.env):
        entries = list(group)
        with tempfile.TemporaryFile() as wanted:
            wanted.write(b"".join(f.oid.encode("ascii") + b"\n" for f in entries))
            wanted.seek(0)
            with subprocess.Popen(["git", "-C", str(root), "cat-file", "--batch"], env=env, stdin=wanted,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as git:
                for file in entries:
                    header = git.stdout.readline().split()
                    if header[1:2] != [b"blob"]:
                        yield file, None
                        continue
                    size = int(header[2])
                    data = git.stdout.read(min(size, limit + 1))
                    yield file, data if len(data) == min(size, limit + 1) else None
                    rest = size + 1 - len(data)  # the unread part, and the newline after it
                    while rest > 0 and (skipped := git.stdout.read(min(rest, 1 << 20))):
                        rest -= len(skipped)


def scan_listed(
    scan, path: Path, vanished: list[Path], unread: list[tuple[Path, str]] | None = None,
) -> list:
    """Run ``scan()`` for the listed file ``path``; record ``path`` if it vanished.

    A file the discovery walk listed can be removed before the gate reads it (a
    concurrent run deleting its scratch). That is neither a finding nor a pass:
    the file is appended to ``vanished`` and ``[]`` returned, so the caller ends
    with :func:`refuse_vanished` (fail closed, naming the file) instead of a
    FileNotFoundError traceback or a silent skip. Any other FileNotFoundError
    (a different file) still raises. A caller that passes ``unread`` gets there, with
    the reason, a file whose ``scan`` raises UnicodeError (it is not text) or another
    OSError (no permission, too large), and ends with :func:`refuse_unread`.
    """
    try:
        return scan()
    except FileNotFoundError as exc:
        if exc.filename is None or Path(exc.filename) != path:
            raise
        vanished.append(path)
        return []
    except (UnicodeError, OSError) as exc:
        if unread is None:
            raise
        unread.append((path, exc.strerror or type(exc).__name__ if isinstance(exc, OSError)
                       else "not UTF-8 text; save it as UTF-8, or remove it from the tree"))
        return []


def run_listed(run, listed: Sequence[Path], vanished: list[Path]):
    """Run ``run()``, which reads the files in ``listed``; record a listed file that vanished.

    The batch form of :func:`scan_listed`, for a gate whose engine reads every
    listed file in one call. The caller passes as ``listed`` the same sequence
    the engine reads, so every listed file ``run()`` opens is in it; it is
    copied once into a set before ``run()`` is called. If a listed file is gone
    when read, that file is appended to ``vanished`` and ``None`` returned, so
    the caller ends with :func:`refuse_vanished` (fail closed, naming the file)
    instead of a FileNotFoundError traceback or a silent skip. The missing
    file matches a listed one by its spelling or, failing that, by its
    resolved path (``Path.resolve()``, not strict, with the listed paths
    resolved once), so a different spelling of a listed file, such as a
    relative one, is still refused. The call stops at the first such file,
    so only that one is named. If the missing spelling or a listed path
    cannot be resolved (``Path.resolve()`` raises OSError or RuntimeError, as
    when the working directory was removed), the missing file is left
    unmatched, and the original FileNotFoundError propagates, chained from the
    resolve error. Any other FileNotFoundError (a file not in ``listed`` under
    any spelling) still raises.
    """
    names = set(map(Path, listed))
    try:
        return run()
    except FileNotFoundError as exc:
        if exc.filename is None:
            raise
        gone = Path(exc.filename)
        if gone not in names:
            # If the missing spelling or a listed path cannot be resolved, the
            # missing file is left unmatched: the original error propagates,
            # chained from the resolve error.
            try:
                matched = gone.resolve() in {p.resolve() for p in names}
            except (OSError, RuntimeError) as resolve_exc:
                raise exc from resolve_exc
            if not matched:
                raise
        vanished.append(gone)
        return None


def refuse_vanished(vanished: Iterable[Path], *, repo_root: Path | None = None) -> int:
    """Name each listed file that was gone when read, on stderr; return exit code 2.

    The scan did not read these files, so the gate cannot pass; it refuses as an
    environment error (2), distinct from findings (1). Rerun when the tree is quiet.
    """
    root = (REPO_ROOT if repo_root is None else Path(repo_root)).resolve()
    for path in vanished:
        try:
            shown = path.resolve().relative_to(root).as_posix()
        except (ValueError, OSError):
            shown = path.as_posix()
        print(f"ERROR: {shown}: listed for scanning but gone when read (removed "
              f"mid-scan); the scan is incomplete, refusing to pass. Rerun when "
              f"nothing is creating or deleting files in the tree.", file=sys.stderr)
    return 2


def refuse_unread(unread: Iterable[tuple[Path, str]], *, repo_root: Path | None = None) -> int:
    """Name each file that could not be read, with the reason, on stderr; return exit code 2.

    What such a file holds is unknown, so a safety gate cannot pass over it.
    """
    root = (REPO_ROOT if repo_root is None else Path(repo_root)).resolve()
    for path, reason in unread:
        try:
            shown = path.relative_to(root).as_posix()
        except ValueError:
            shown = path.as_posix()
        print(f"ERROR: {shown}: could not be checked, refusing to pass ({reason}).", file=sys.stderr)
    return 2


# The executive narrative layer (root ``executive/``) is OUTSIDE the
# corpus document model but INSIDE the repository safety gates. Corpus-MODEL
# gates that walk the repo root exclude it via the root-anchored
# ``is_narrative_root`` helper (NOT by unioning this component set, which would
# over-match a nested directory merely named ``executive``); safety and
# reference-integrity gates deliberately do NOT exclude it. Never fold this into
# ``DEFAULT_EXEMPT_DIRS`` itself: that would silently remove the narrative
# tree from the secrets/PII/link-safety gates too. The authoritative per-gate
# classification is ``.claude/skills/corpus-management/tools/gate-scope-manifest.json`` (regression-checked).
NARRATIVE_DIRS: frozenset[str] = frozenset({"executive"})


def is_narrative_root(path: "str | Path") -> bool:
    """Root-anchored narrative-layer test: True iff ``path`` lies under the
    repository-root ``executive/`` tree. Unlike a bare path-component check, a
    NESTED directory merely named ``executive`` (e.g. ``governance/executive/``)
    is NOT matched, so corpus-model gates keep scanning it. This is the sound
    mechanism for the narrative scan-root split; ``NARRATIVE_DIRS`` names the root
    for reference but must never be unioned into a component-wise exemption."""
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    try:
        rel = candidate.resolve().relative_to(REPO_ROOT.resolve())
    except (ValueError, OSError):
        return False
    return len(rel.parts) >= 1 and rel.parts[0] == "executive"


# --- Historical-surface classification (hoisted from residual-scan.py) ---
# Shared by residual-scan.py and the D9 retired-section-orphan gate so the two
# cannot drift on what counts as a LIVE surface (defence in depth). A hit is
# LEDGER (append-only history) or FROZEN-RECORD (dated per-run archive) or LIVE;
# only LIVE hits are actionable, the others are legitimate historical narration.

# Dated per-run archive: any .working/<activity>/<YYYY-...> file, any year.
FROZEN_RECORD_RE = re.compile(r"^\.working/[^/]+/\d{4}-")

# Per-activity append-only history tables.
LEDGER_RE = re.compile(r"^\.working/[^/]+/history\.md$")

# Top-level append-only ledgers. Logical `.working/` names also
# classify the operational store records resolved outside this checkout.
LEDGER_PATHS = (
    ".working/CHANGELOG.md",
    ".working/changelog-details/CHANGELOG-detailed.md",
    ".working/DONE.md",
    ".working/improvement-log.md",
)


def classify(rel: str) -> str:
    """Classify a repo-relative path as LEDGER / FROZEN-RECORD / LIVE."""
    if LEDGER_RE.match(rel) or rel in LEDGER_PATHS:
        return "LEDGER"
    if FROZEN_RECORD_RE.match(rel):
        return "FROZEN-RECORD"
    return "LIVE"


# Sibling-repo short name -> the real sibling checkout's directory name.
# The three siblings of the public ``grc_library`` repo, kept separate for
# operational-state privatization and adopter-clone portability.
_SIBLING_REPO_DIRS: dict[str, str] = {
    "ref": "grc_library_ref",
    # RETIRED; it no longer has a data reader. Kept because the maintainer's
    # cross-repository reference audit classifies scratch-sibling pointers through
    # resolve_sibling and sibling_placeholder_present, which raise on an unknown name;
    # deleting it breaks that audit on every retired-sibling pointer. Never clone/sync it.
    "scratch": "grc_library_scratch",
    "private": "grc_library_private",
}


class InaccessiblePath(OSError):
    """A path the strict lookups refuse rather than read as absent: one that is, or may be,
    present but cannot be examined (a parent without search permission (EACCES), a symlink loop
    (ELOOP), a non-directory parent (ENOTDIR), an entry that cannot be followed (a dangling link, a
    link into a locked directory), or an entry of the wrong kind), and one behind a missing
    intermediate component (ENOENT), where nothing is present; the message names which."""


def _strict_blame_parent(p: str) -> "InaccessiblePath | None":
    """The :class:`InaccessiblePath` for ``p`` whose message names the first component before its
    last that is not a usable directory when followed (as the kernel follows it on lookup):
    missing, a dangling or looping symlink, not a directory, or not examinable or searchable. Its
    ``filename`` stays ``p``, the path probed, as callers report it. ``None`` when every such
    component is a usable directory."""
    trimmed = p.rstrip(os.sep) or os.sep
    parent = os.path.dirname(trimmed)
    prefix = os.sep if os.path.isabs(trimmed) else ""
    for part in [c for c in parent.split(os.sep) if c]:
        prefix = os.path.join(prefix, part) if prefix else part
        where = f"at {prefix}, a path component of {p}"
        try:
            st = os.stat(prefix)
        except FileNotFoundError:
            try:
                os.lstat(prefix)
            except FileNotFoundError:
                return InaccessiblePath(errno.ENOENT, f"missing intermediate component ({where})", p)
            except OSError as exc:
                return InaccessiblePath(exc.errno, f"{exc.strerror} ({where})", p)
            return InaccessiblePath(errno.ENOENT, f"dangling symbolic link ({where})", p)
        except OSError as exc:
            return InaccessiblePath(exc.errno, f"{exc.strerror} ({where})", p)
        if not _stat.S_ISDIR(st.st_mode):
            return InaccessiblePath(errno.ENOTDIR, f"present but not a directory ({where})", p)
        if not os.access(prefix, os.X_OK):
            return InaccessiblePath(errno.EACCES, f"directory not searchable ({where})", p)
    return None


def strict_kind(path) -> "str | None":
    """``"dir"``, ``"file"`` or ``"other"`` for ``path``; ``None`` only when it is genuinely ABSENT.

    ABSENT means exactly this: ``lstat`` of the path reports ENOENT, AND every component before the
    last (its parent directory, followed through symlinks as the kernel follows them on lookup)
    exists, is a directory and is searchable by this account (``os.access(component, os.X_OK)``),
    so only the LAST component is missing. A parent that is missing, a dangling or looping symlink,
    not a directory, not searchable, or cannot be examined is not absence: it raises
    :class:`InaccessiblePath` whose message names that component ("at <component>, a path
    component of <path>"; ``filename`` stays the path probed). A last component
    that is a dangling symlink is present (``lstat`` finds it) and raises too. Any other failure
    raises :class:`InaccessiblePath`. Trailing separators are dropped before the probe, so
    ``"<dir>/link/"`` gets the verdict of ``"<dir>/link"``: the last component is probed as named
    (``lstat``, then ``stat``), not followed first, and the kind reported is that of the entry
    (``"file"`` for ``"<dir>/afile/"``). A caller probing a deeper path whose
    intermediate directories may legitimately be absent probes each level in turn. The probe calls
    ``os.lstat``/``os.stat`` directly, so the verdict is the same on Python 3.11, whose pathlib
    ``exists()``/``is_file()``/``is_dir()`` raise PermissionError on EACCES, and on 3.12+, whose
    versions return False and so read an unreadable path as absent. It does not test read
    permission on a directory's contents, nor search permission on the last component.
    """
    p = os.fspath(path)
    # os.lstat("link/") follows the link, so a dangling last component read as absent
    # with a trailing separator; probe the name without it ("/" stays "/").
    probe = p.rstrip(os.sep) or p
    try:
        os.lstat(probe)
    except FileNotFoundError as exc:
        # Absent only when the LAST component is the one missing.
        blame = _strict_blame_parent(p)
        if blame is not None:
            raise blame from exc
        return None
    except OSError as exc:
        # An intermediate component is named where one is to blame (ENOTDIR, ELOOP, EACCES).
        raise (_strict_blame_parent(p) or InaccessiblePath(exc.errno, exc.strerror, p)) from exc
    except ValueError as exc:  # an embedded NUL byte
        raise InaccessiblePath(errno.EINVAL, str(exc), p) from exc
    try:
        st = os.stat(probe)
    except OSError as exc:
        # lstat found an entry that stat cannot follow: present but unusable, never absent.
        why = "dangling symbolic link" if exc.errno == errno.ENOENT else exc.strerror
        raise InaccessiblePath(exc.errno, why, p) from exc
    if _stat.S_ISDIR(st.st_mode):
        return "dir"
    return "file" if _stat.S_ISREG(st.st_mode) else "other"


def _strict_is_dir(path) -> bool:
    """True for a directory, False when ABSENT; :class:`InaccessiblePath` for anything else."""
    kind = strict_kind(path)
    if kind is None:
        return False
    if kind != "dir":
        raise InaccessiblePath(errno.ENOTDIR, "present but not a directory", os.fspath(path))
    return True


def sibling_placeholder_present(name: str) -> bool:
    """Return True if an in-repo ``.<name>`` placeholder directory is present.

    ``name`` is a short sibling name (``ref`` / ``scratch`` / ``private``). The
    in-repo ``.<name>`` slot is NOT shipped by default (the maintainer runs the
    real siblings; an adopter may create an in-repo stub via ``/adopt``), so this
    is normally False. When True (an adopter opted into the in-repo stub model), a
    ``None`` from :func:`resolve_sibling` is the EXPECTED portable-clone state (an
    advisory tool no-ops), not a broken checkout. Raises ``ValueError`` on an
    unknown name.
    """
    if name not in _SIBLING_REPO_DIRS:
        raise ValueError(
            f"unknown sibling name {name!r}; expected one of "
            f"{sorted(_SIBLING_REPO_DIRS)}"
        )
    return (REPO_ROOT / f".{name}").is_dir()


def resolve_sibling(name: str, *, strict: bool = False) -> Path | None:
    """Locate a real sibling repository by short name, or return ``None``.

    ``name`` is ``ref`` / ``scratch`` / ``private``. Returns the REAL sibling
    checkout directory (``../grc_library_<full-name>`` relative to this repo's
    root) when it exists, else ``None``. The in-repo ``.<name>`` placeholder is
    deliberately NOT treated as a real sibling (it is a stub with no payload);
    use :func:`sibling_placeholder_present` to tell an expected portable-clone
    ``None`` (placeholder present) from a genuinely broken one.

    An advisory tool routes its DEFAULT sibling lookup through this helper and
    no-ops (exits 0) on ``None``; an EXPLICITLY named path (a ``--flag`` or
    environment variable) stays the caller's own concern, since an explicit
    wrong path is surfaced rather than papered over. Raises ``ValueError`` on
    an unknown name.

    ``strict=True`` separates ABSENT from INACCESSIBLE: ``None`` only when no entry exists
    at the sibling path; an entry that cannot be examined, or is not a directory (a file, a dangling
    or looping symlink), raises :class:`InaccessiblePath` so the caller refuses (exit 2) instead of
    taking the absent-sibling no-op. The default is unchanged.
    """
    if name not in _SIBLING_REPO_DIRS:
        raise ValueError(
            f"unknown sibling name {name!r}; expected one of "
            f"{sorted(_SIBLING_REPO_DIRS)}"
        )
    candidate = REPO_ROOT.parent / _SIBLING_REPO_DIRS[name]
    if strict:
        return candidate if _strict_is_dir(candidate) else None
    return candidate if candidate.is_dir() else None


# The maintainer working-state subtree (`.working/`) moved out of the public repo
# into the operational store (`$GRC_STORE`, or `<repo-parent>/private` when that folder
# holds its marker; privacy: it carried account identifiers and operational records
# adopters never need).
# `resolve_working` is the single access point: it prefers that store, then the
# transitional private sibling's `.working/` tree, then the in-repo `.working/` (so
# migration states still work), and returns None when none is present (public CI /
# adopter clone -> the reader no-ops, exactly like an advisory sibling tool).
WORKING_SUBDIR = ".working"


# The operational store. Files live at the store ROOT (NO `.working` subdir), unlike
# the transitional private sibling's `.working/` location. It is PREFERRED over both
# the private sibling's `.working/` and the in-repo `.working/`, so a seeded store wins
# while an absent one falls through untouched (fallback-safe during the migration). Env
# `GRC_STORE` overrides the default `<repo-parent>/private`, which counts as the store only
# when it holds its marker file (`STORE_MARKER`); `GRC_STORE=none` (`NO_STORE`) says there
# is no operational store.
def _store_root(root: "Path") -> "Path":
    """The path the store setting names, whether or not a store is there: ``GRC_STORE``, or
    ``<repo-parent>/private`` when it is unset or empty. ``GRC_STORE=none`` names no path, so it
    raises ``ValueError``: a caller asks :func:`no_store_selected` first."""
    import os
    if no_store_selected():
        raise ValueError(f"GRC_STORE={NO_STORE} says there is no operational store, so it names no path")
    env = os.environ.get("GRC_STORE")
    if env:
        p = Path(env)
        # A relative GRC_STORE is resolved against the repo root (not the process CWD),
        # so the override's meaning does not shift with the caller's working directory.
        return p if p.is_absolute() else (root / p).resolve()
    return root.parent / "private"


# The file that marks `<repo-parent>/private` as the operational store, and the value of
# `GRC_STORE` that says there is no store. The shell scripts and the parallel audit runner,
# which do not import this module for them, repeat the two texts; a regression test holds
# them equal.
STORE_MARKER = ".grc-ops-store.json"
NO_STORE = "none"


def no_store_selected() -> bool:
    """True when ``GRC_STORE`` is exactly ``none`` (:data:`NO_STORE`): there is no operational
    store, whatever sits beside the repository. The raw text is compared, never a path, so
    ``./none`` still names a folder, and so does another letter case (``None``)."""
    return os.environ.get("GRC_STORE") == NO_STORE


def _store_is_marked(store: "Path") -> bool:
    """True when the folder ``store`` holds a valid marker: a regular file named
    :data:`STORE_MARKER` holding a JSON object with a non-empty ``schema`` and ``store_id``.
    False when it holds no entry of that name. Any other marker (one that cannot be examined or
    read, a dangling link, a folder or FIFO, or text that is not that object) raises
    :class:`InaccessiblePath` whose message starts with "its marker"; the entry is probed before
    it is opened, so a FIFO is never opened.

    Limit: the two values are only required to be non-empty, not compared with an expected
    store, so another project's marked store beside this repository is accepted as this one's."""
    marker = os.path.join(store, STORE_MARKER)
    try:
        kind = strict_kind(marker)
    except InaccessiblePath as exc:
        raise InaccessiblePath(exc.errno, f"its marker cannot be examined ({exc.strerror})",
                               marker) from exc
    if kind is None:
        return False
    if kind != "file":
        raise InaccessiblePath(errno.EINVAL, "its marker is not a regular file", marker)
    try:
        with open(marker, encoding="utf-8") as stream:
            held = json.load(stream)
    except OSError as exc:
        raise InaccessiblePath(exc.errno, f"its marker cannot be read ({exc.strerror})",
                               marker) from exc
    except (ValueError, RecursionError) as exc:  # not UTF-8, not JSON, or nested too deeply
        raise InaccessiblePath(errno.EINVAL, f"its marker is not valid JSON ({type(exc).__name__})",
                               marker) from exc
    if not isinstance(held, dict) or not held.get("schema") or not held.get("store_id"):
        raise InaccessiblePath(errno.EINVAL, "its marker is not a JSON object with a non-empty "
                               "schema and store_id", marker)
    return True


def _named_store_present(store: "Path") -> bool:
    """Whether ``store``, the by-name ``<repo-parent>/private``, is the operational store: True
    for a folder with a valid marker (:func:`_store_is_marked`); False when nothing is there, when
    the entry is not a folder (a file, a dangling or looping link) and for a folder with no
    marker. A folder this account cannot enter or list, an entry it cannot examine and a marker it
    cannot use raise :class:`InaccessiblePath`, naming the folder and both remedies."""
    try:
        try:
            kind = strict_kind(store)
        except InaccessiblePath as exc:
            if exc.errno in (errno.ENOENT, errno.ELOOP, errno.ENOTDIR):
                return False
            raise
        if kind != "dir":
            return False
        if not os.access(store, os.R_OK | os.X_OK):
            missing = "readable" if os.access(store, os.X_OK) else "searchable"
            raise InaccessiblePath(errno.EACCES, f"present but not {missing} (this account cannot "
                                   "enter or list it)", os.fspath(store))
        return _store_is_marked(store)
    except InaccessiblePath as exc:
        raise InaccessiblePath(
            exc.errno, f"{exc.strerror}; with GRC_STORE unset, <repo-parent>/private is the store "
            f"only when its marker {STORE_MARKER} can be read; set GRC_STORE to the real store's "
            f"path, or, if you have no store, set GRC_STORE={NO_STORE}",
            os.fspath(store)) from exc


def private_store_roots(root: "Path | None" = None) -> "list[Path]":
    """The recognized PRIVATE maintainer-store roots a private-required file may live under.

    Both the operational store (``$GRC_STORE``, or a marked ``<repo-parent>/private``) and the
    private sibling are private (maintainer-owned, not a public or adopter checkout), so a
    private-required write guarded as "must be under a private store" accepts EITHER. Returns
    only the roots that actually exist, resolved. Order: store first, then the sibling. Used by
    the private-write accountability guards (e.g. a maintainer audit's state update) so they
    accept the store as a valid private location. A by-name store that :func:`_store_dir`
    refuses raises :class:`InaccessiblePath` here too."""
    r = (root or REPO_ROOT).resolve()
    roots = []
    store = _store_dir(r)
    if store is not None:
        roots.append(store.resolve())
    private = r.parent / _SIBLING_REPO_DIRS["private"]
    if private.is_dir():
        roots.append(private.resolve())
    return roots


def _store_dir(root: "Path", *, strict: bool = False) -> "Path | None":
    """The USABLE operational store for ``root``: :func:`_store_root` when it exists AND
    resolves OUTSIDE the public repo. A store that resolves INSIDE the repo (e.g. a relative
    ``GRC_STORE=private`` -> ``<repo>/private``) is REJECTED (returns None), preserving the
    invariant the old hardcoded private-sibling guard held: private maintainer content
    is never written into the public checkout. Callers then fall back to the private sibling /
    in-repo ``.working/`` (reads) or refuse (private writes).

    ``GRC_STORE=none`` (:func:`no_store_selected`) returns None before any path is built. It turns
    off the operational store only: the transitional private sibling is still looked up.

    With ``GRC_STORE`` unset or empty, ``<repo-parent>/private`` is the store only when it holds a
    valid marker file (:func:`_store_is_marked`), so an unrelated folder of that name is neither
    read nor written. The two modes agree there (:func:`_named_store_present`): an absent entry, a
    file or other non-folder, a dangling or looping link and a folder with no marker return None; a
    folder this account cannot enter or list, an entry it cannot examine and a marker it cannot use
    raise :class:`InaccessiblePath`, whose message names the two remedies (``GRC_STORE`` set to the
    real store, or to ``none``). An error from an entry beneath a store that passes (raised by a
    caller such as :func:`resolve_working`) names only that entry.

    With ``GRC_STORE`` naming a path, no marker is needed. ``strict=True`` keeps both fallbacks (an
    ABSENT store and an in-repo store return None) but raises :class:`InaccessiblePath` for a store
    path that cannot be examined, is not a directory, or is a directory this account cannot search
    (``os.access(store, os.X_OK)``; its message is "present but not searchable"). The default reads
    the first two as absent but returns an unsearchable directory as the store: a file lookup in it
    then finds nothing and falls through (Python 3.11 raises PermissionError instead); a directory
    lookup returns it. Both modes also catch the RuntimeError that Python 3.11's ``resolve()``
    raises on a relative ``GRC_STORE`` symlink loop (in the earlier repository, it escaped as a
    traceback, since ``_store_root`` ran outside the ``try``)."""
    if no_store_selected():
        return None
    try:
        env = os.environ.get("GRC_STORE")
        if not env:
            store = _store_root(root)
            present = _named_store_present(store)
        elif strict:
            # Probe the configured store AS GIVEN (a relative GRC_STORE joined to the root, not yet
            # resolved) BEFORE _store_root resolves it, so a relative and an absolute spelling of
            # the same path get the same verdict and no "missing/.." or dangling link is normalized
            # away first. Only a store that is a real directory is resolved.
            given = Path(env) if Path(env).is_absolute() else root / env
            usable = _strict_is_dir(given)
            # An unsearchable store directory refuses here, not later from resolve_working's
            # probe of a file inside it.
            if usable and not os.access(given, os.X_OK):
                raise InaccessiblePath(errno.EACCES, "present but not searchable", os.fspath(given))
            if not usable:
                return None
            store = _store_root(root)
            present = True
        else:
            store = _store_root(root)
            present = store.is_dir()
        if present and not store.resolve().is_relative_to(root.resolve()):
            return store
    except InaccessiblePath:
        raise
    except (OSError, RuntimeError) as exc:
        if strict:
            raise InaccessiblePath(getattr(exc, "errno", None) or errno.ELOOP,
                                   getattr(exc, "strerror", None) or str(exc),
                                   os.environ.get("GRC_STORE") or str(root.parent / "private")) from exc
        return None
    return None


def resolve_working(relpath: str, *, repo_root: Path | None = None, strict: bool = False) -> Path | None:
    """Locate a `.working/`-tree file, preferring the operational store (`$GRC_STORE`, or a marked `<repo-parent>/private`); the private sibling's `.working/` is a transitional fallback.

    `relpath` is POSIX-relative to the `.working/` root (e.g.
    ``"validate-pr/history.md"``). Resolution order:
      1. ``<store>/<relpath>`` where ``<store>`` is ``$GRC_STORE``, or ``<repo-parent>/private``
         when it holds its marker (the operational store, :func:`_store_dir`), if the store dir is
         present AND the file exists there (NO ``.working`` subdir at the store). A by-name store
         that cannot be read, or whose marker cannot, raises :class:`InaccessiblePath` in both
         modes;
      2. the private sibling's ``.working/<relpath>`` (the transitional location), if present there;
      3. ``<repo>/.working/<relpath>`` (the pre-migration in-repo location), if present;
      4. ``None`` when none is available (public CI / adopter clone). A reader that
         routes through this helper then no-ops, the graceful-degradation contract the
         `.working/`-reading gates adopt when their input leaves the public repo.

    ``repo_root`` overrides the repository root used to locate both the private sibling
    (beside ``<repo_root>``) and the in-repo fallback. It defaults to :data:`REPO_ROOT`,
    so an existing caller (the 9 rewired gates) is unchanged. Consumers
    outside ``.claude/skills/corpus-management/tools/`` (a hook that knows its ``CLAUDE_PROJECT_DIR``, a tool with its own
    root) pass their own root rather than relying on this module's constant.

    An EXPLICIT path passed to a tool (a ``--flag``) stays the caller's concern, as with
    :func:`resolve_sibling`; this helper governs only the DEFAULT `.working/` lookup.

    ``strict=True`` raises :class:`InaccessiblePath` where the default falls through: a
    location that cannot be examined (an unsearchable parent, a symlink loop, a non-directory where
    a directory belongs), or a store path (``GRC_STORE``) behind a missing intermediate component.
    An ABSENT location still falls through, so a public or adopter clone still gets None; below a
    usable store or ``.working`` root a missing directory is absent, probed level by level
    (:func:`strict_kind_under`). The default is unchanged.
    """
    root = (repo_root or REPO_ROOT).resolve()
    if strict:
        def present(base: Path, rel: str) -> bool:
            return _strict_present_under(base, rel)
        is_dir = _strict_is_dir
    else:
        def present(base: Path, rel: str) -> bool:
            return (base / rel).exists()

        def is_dir(p: Path) -> bool:
            return p.is_dir()
    store = _store_dir(root, strict=strict)
    if store is not None:
        if present(store, relpath):
            return store / relpath
    private = root.parent / _SIBLING_REPO_DIRS["private"]
    if is_dir(private):
        if present(private, f"{WORKING_SUBDIR}/{relpath}"):
            return private / WORKING_SUBDIR / relpath
    if present(root, f"{WORKING_SUBDIR}/{relpath}"):
        return root / WORKING_SUBDIR / relpath
    return None


def strict_kind_under(base, rel) -> "str | None":
    """:func:`strict_kind` of ``base / rel`` for a directory ``base``, probing each level of the
    relative path ``rel`` in turn. strict_kind reads only a missing LAST component as
    absent, so a missing intermediate directory below ``base`` (an absent ``.working`` or
    subdirectory) is absent here too (``None``), while one that is a dangling or looping link, a
    non-directory or unexaminable raises :class:`InaccessiblePath` naming it."""
    cur = Path(base)
    parts = [c for c in Path(rel).parts if c != "."]
    if not parts:
        return strict_kind(cur)
    for i, part in enumerate(parts):
        cur = cur / part
        kind = strict_kind(cur)
        if kind is None or i == len(parts) - 1:
            return kind
        if kind != "dir":
            raise InaccessiblePath(errno.ENOTDIR, "present but not a directory", os.fspath(cur))
    return None


def _strict_present_under(base: Path, rel: str) -> bool:
    return strict_kind_under(base, rel) is not None


def resolve_working_dir(*, repo_root: Path | None = None, strict: bool = False) -> Path | None:
    """The `.working/` DIRECTORY (store preferred, then private sibling, then in-repo), or None.

    The directory analogue of :func:`resolve_working` for consumers that WALK the
    `.working/` tree (the residual scan, the cross-repo-reference audit) rather than
    open one named file. ``"."`` denotes the `.working/` root itself: pathlib drops a
    trailing ``.``, so the candidate is the directory and ``Path.exists()`` is true for it.
    ``strict`` is passed through to :func:`resolve_working`.
    """
    return resolve_working(".", repo_root=repo_root, strict=strict)


def resolve_working_for_write(relpath: str, *, repo_root: Path | None = None) -> Path:
    """A `.working/`-tree file path to WRITE, choosing a destination even when absent.

    Unlike :func:`resolve_working` (existence-based, ``None`` when neither location holds
    the file), a WRITER needs a destination regardless: the existing resolved file if one
    is present, else alongside the CURRENT `.working/` tree (:func:`resolve_working_dir`:
    the operational store when it exists, else the private sibling's ``.working/``, else the in-repo tree), else
    the private sibling's ``.working/<relpath>`` as the eventual home when no `.working/`
    tree exists anywhere (or the in-repo path when no private sibling repo is present). The
    caller creates the parent directory as needed. Never ``None``. A ``<repo-parent>/private``
    without its marker is not the store, so it is never written to; one that cannot be read, or
    whose marker cannot, raises :class:`InaccessiblePath`.

    RESIDUE (migration): a NEW file lands in the current `.working/` tree that
    resolve_working_dir selects (the operational store, else the private sibling, else
    in-repo), whereas an EXISTING file stays wherever it already lives (existing wins). So
    while a migration INTO the selected tree is incomplete, an existing file still in the
    old tree and a new file in the selected tree split across the two; they unify only once
    every existing file has also been copied into the selected tree. The control is the
    deletion step's check that no file is left in the old tree. A partial copy splits.
    """
    root = (repo_root or REPO_ROOT).resolve()
    existing = resolve_working(relpath, repo_root=root)
    if existing is not None:
        return existing
    # Write alongside the CURRENT `.working/` tree so a NEW file lands where its
    # siblings already live (its relative links to them then resolve). During the
    # in-repo -> private migration that is the in-repo tree until the content move
    # completes, and the private tree after: exactly what resolve_working_dir tracks.
    current = resolve_working_dir(repo_root=root)
    if current is not None:
        return current / relpath
    # No `.working/` tree exists anywhere yet (fresh checkout): prefer the private
    # sibling as the eventual home when that repo is present, else the in-repo path.
    private = root.parent / _SIBLING_REPO_DIRS["private"]
    if private.is_dir():
        return private / WORKING_SUBDIR / relpath
    return root / WORKING_SUBDIR / relpath


def resolve_working_for_write_private(relpath: str, *, repo_root: Path | None = None) -> Path | None:
    """A private-REQUIRED `.working/`-tree write destination for MAINTAINER-only records.

    The writer-contract counterpart to :func:`resolve_working_for_write` for records that
    must NEVER be left in a public / adopter checkout (a worker-prompt log, the
    reference-audit state): the account-identifier and operational content the migration
    exists to keep private. Resolution:
      1. the already-resolved existing file (:func:`resolve_working`), if present; else
      2. the store (``$GRC_STORE``, or a marked ``<repo-parent>/private``) when it exists, else
         the private sibling's ``.working/<relpath>`` when present (both are private); else
      3. ``None``, so the caller REFUSES the write rather than recreating a public
         ``<repo>/.working/`` tree.

    With the public ``.working/`` deleted, a maintainer tool in a clone WITHOUT the private
    sibling would otherwise fall back to the public path and silently recreate the frozen
    public tree. Returning ``None`` makes the caller fail loud instead. Adopter/public
    tools that legitimately keep an in-repo ``.working/`` use
    :func:`resolve_working_for_write` (never-None) rather than this helper. The caller
    creates the parent directory as needed. A ``<repo-parent>/private`` that cannot be read, or
    whose marker cannot, raises :class:`InaccessiblePath`.
    """
    root = (repo_root or REPO_ROOT).resolve()
    existing = resolve_working(relpath, repo_root=root)
    if existing is not None:
        return existing
    # Prefer the operational store (a private maintainer location) for a NEW
    # private-required record, so it unifies with the rest of the operational state.
    # Fall back to the private sibling, else None.
    store = _store_dir(root)
    if store is not None:
        return store / relpath
    private = root.parent / _SIBLING_REPO_DIRS["private"]
    if private.is_dir():
        return private / WORKING_SUBDIR / relpath
    return None


def _workflow_escape(text: str, *, prop: bool = False) -> str:
    """Escape ``text`` for a GitHub Actions workflow command: message data, or a property value
    when ``prop`` (which also escapes ``:`` and ``,``)."""
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return text.replace(":", "%3A").replace(",", "%2C") if prop else text


def print_degraded(gate: str, text: str) -> None:
    """Print the store-degraded notice: ``DEGRADED: <text>`` on stdout, always.

    ``gate`` names the gate (``"gate 43"``, ``"delta gate D14"``). When the environment variable
    ``GITHUB_ACTIONS`` is ``"true"`` it also prints a warning annotation,
    ``::warning title=<gate> degraded::DEGRADED: <text>``, so the skip shows on the run summary
    rather than only inside a collapsed green step. Every gate that skips a check because the
    private store is absent calls this, so the line and the annotation have one implementation.
    """
    line = f"DEGRADED: {text}"
    print(line)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::warning title={_workflow_escape(gate + ' degraded', prop=True)}::"
              f"{_workflow_escape(line)}")


def print_no_store(gate: str) -> None:
    """Print one ``NO-STORE:`` line on stdout when ``GRC_STORE=none`` (:func:`no_store_selected`),
    otherwise nothing. Every reader calls it on its default lookup, so a run told there is no store
    says so; the resolvers do not, since a caller may capture their stdout."""
    if no_store_selected():
        print(f"NO-STORE: GRC_STORE={NO_STORE}, so {gate} reads no operational store.")


# Canonical list of audited-not-exempt directories: the twelve domain
# directories plus the project-governance registers directory
# (``.claude/skills/corpus-management/registers``, formerly the top-level
# ``.project-governance``; separation spec section 7.4). This is the
# single source of truth for the "explicit allow-list" content linters
# (the ones that enumerate scan roots rather than walking the
# repository root and subtracting ``DEFAULT_EXEMPT_DIRS``). Each such
# linter splats ``AUDITED_DOMAIN_DIRS`` into its scan-root list rather
# than hardcoding the directory run inline, so that adding a future
# top-level audited directory propagates to every content linter from
# one place. The directory-scan-scope parity gate
# (``.claude/skills/corpus-management/tools/lint-scan-scope-parity.py``) enforces that no content
# linter hardcodes this run; the governance contract is in
# ``.claude/skills/corpus-management/specs/specification-project-governance-separation.md`` section 7.4.
#
# The former ``docs`` directory is not in this set. Its adopter guides
# moved to ``.claude/skills/corpus-management/docs/`` and its generated
# artefacts to ``governance/`` (``GENERATED_GOVERNANCE_PAGES`` below), which
# stay exempt from the taxonomy and the corpus gates as they were in
# ``docs``. Each linter keeps its own meta-file entries
# (``README.md``, ``NOTICE.md``, the root specifications, etc.) and any
# extra directories alongside the splatted ``AUDITED_DOMAIN_DIRS``.
#
# The ordering matches the historical scan-root ordering across the
# linters (the registers directory, formerly ``.project-governance``,
# after ``governance``), so the
# refactor that introduces the splat is a no-op on the resulting file
# list.
AUDITED_DOMAIN_DIRS: tuple[str, ...] = (
    "ai",
    "architecture",
    "compliance",
    "crypto",
    "dev-security",
    "governance",
    ".claude/skills/corpus-management/registers",
    "operations",
    "privacy",
    "resilience",
    "risk",
    "security",
    "supply-chain",
)


# Corpus-scan roots, for coverage parity with the pre-move tree for every gate
# walker. Before the move two of the project specifications sat in
# ``governance/`` and the third at the root, and the adopter guides in
# ``docs/``, so the allow-list gates that walk ``AUDITED_DOMAIN_DIRS`` saw them;
# after it they sit in ``PROJECT_SPECS_DIR`` and ``PROJECT_DOCS_DIR``, outside every
# audited domain. The corpus document gates splat this tuple in place of
# ``AUDITED_DOMAIN_DIRS``. ``AUDITED_DOMAIN_DIRS`` itself is unchanged (the
# directional-dependency gate, the taxonomy and the adopter exempt floor key on
# it); the scan-scope parity gate pins both lists.
CORPUS_SCAN_DIRS: tuple[str, ...] = (
    *AUDITED_DOMAIN_DIRS,
    PROJECT_SPECS_DIR,
    PROJECT_DOCS_DIR,
)


# Generated pages that live in the corpus ``governance/`` directory but are not
# corpus documents: ``.claude/skills/corpus-management/tools/build-portal.py``
# writes them from the taxonomy. They are exempt from the taxonomy (which must
# not index its own generated pages) and from the corpus document gates, as the
# old ``docs/`` location was. Repository-relative POSIX paths.
GENERATED_GOVERNANCE_PAGES: frozenset[str] = frozenset(
    {
        "governance/portal.md",
        "governance/maturity-scorecard.md",
    }
)


# Default suffix set for markdown-only linters.
MARKDOWN_SUFFIXES: frozenset[str] = frozenset({".md"})


# --- Adopter overlay-exemption config ---
# An adopter forks the corpus and keeps organization-specific values (real names,
# internal system names) in a private-overlay directory the content gates (INCLUDING the
# PII and placeholder scanners) must not scan. The secrets gate reads the overlay all the
# same: a credential is never committed, in any directory. Rather than source-edit
# DEFAULT_EXEMPT_DIRS (a change that conflicts on every upstream pull), the adopter names
# their overlay directory in the committed, non-source ``.claude/skills/corpus-management/adopter-config.json`` at the repo
# root:  {"extra_exempt_dirs": ["my-org-overlay"]}
#
# Matching is TOP-LEVEL-ANCHORED (via ``is_adopter_exempt``, mirroring
# ``is_default_exempt_root``): an accepted name exempts ONLY ``<name>/`` directly under the
# repository root, NEVER a nested directory or file of that name elsewhere. That is what
# makes the HARD FLOOR sufficient: because a match can only be a top-level directory, the
# floor need only reject the SHIPPED top-level directories (derived mechanically below from
# the canonical constants, so it cannot silently drift as the tree grows). A rejected entry
# is SKIPPED with a loud stderr warning (fail-SAFE toward MORE scanning: the gate still
# scans it), never silently applied.
ADOPTER_CONFIG_FILENAME = ".claude/skills/corpus-management/adopter-config.json"
# Shipped top-level directories an adopter exempt entry may NEVER name (exempting one would
# blind a gate over shipped content). Derived from the canonical constants so a NEW shipped
# top-level directory is covered automatically once it joins one of them; the completeness
# test (test_adopter_extra_exempt_dirs_floor) fails if a live top-level dir escapes this set.
PROTECTED_EXEMPT_NAMES: frozenset[str] = (
    frozenset(AUDITED_DOMAIN_DIRS)          # the 12 domains + the registers directory
    | DEFAULT_EXEMPT_DIRS                    # .git, node_modules, references, .ref, ...
    | NARRATIVE_DIRS                         # executive/
    | DEFAULT_EXEMPT_ROOTS                   # .claude/skills/corpus-management/src/
    | frozenset({"tools", "guardrails", "docs", "tests", ".github", ".web", ".baseline", "vendor"})
    | frozenset({"", ".", "/"})             # repo-root markers
)


def _load_adopter_extra_exempt_dirs(repo_root: "Path | None" = None) -> "frozenset[str]":
    """Validated adopter-declared extra exempt directory NAMES from ``.claude/skills/corpus-management/adopter-config.json``.

    Absent or malformed config -> empty set (never an error: the shipped repo carries an
    empty list, and an adopter's typo must not break linting). A protected or malformed
    entry is SKIPPED with a stderr warning (fail-safe toward scanning). Names are matched
    TOP-LEVEL-ANCHORED by ``is_adopter_exempt``, so a bare single component is required.
    """
    root = REPO_ROOT if repo_root is None else Path(repo_root)
    cfg = root / ADOPTER_CONFIG_FILENAME
    if not cfg.exists():
        return frozenset()
    try:
        data = json.loads(cfg.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        print(f"WARNING ({ADOPTER_CONFIG_FILENAME}): unreadable/invalid JSON ({exc}); "
              "no adopter exempt directories applied.", file=sys.stderr)
        return frozenset()
    entries = data.get("extra_exempt_dirs", []) if isinstance(data, dict) else []
    if not isinstance(entries, list):
        print(f"WARNING ({ADOPTER_CONFIG_FILENAME}): 'extra_exempt_dirs' is not a list; "
              "no adopter exempt directories applied.", file=sys.stderr)
        return frozenset()
    accepted: set[str] = set()
    for raw in entries:
        if not isinstance(raw, str):
            print(f"WARNING ({ADOPTER_CONFIG_FILENAME}): non-string exempt entry {raw!r} "
                  "skipped.", file=sys.stderr)
            continue
        name = raw.strip()
        if (not name or "/" in name or "\\" in name or ".." in name
                or Path(name).is_absolute() or name in PROTECTED_EXEMPT_NAMES):
            print(f"WARNING ({ADOPTER_CONFIG_FILENAME}): exempt entry {raw!r} is a "
                  "protected or malformed name (a shipped corpus/tooling directory, an "
                  "absolute or multi-segment path, or empty); SKIPPED, so gates still "
                  "scan it. An adopter exempt entry must be your own top-level overlay "
                  "directory's bare name.", file=sys.stderr)
            continue
        accepted.add(name)
    return frozenset(accepted)


ADOPTER_EXTRA_EXEMPT_DIRS: frozenset[str] = _load_adopter_extra_exempt_dirs()


def is_adopter_exempt(path: "str | Path", *, repo_root: "Path | None" = None) -> bool:
    """True iff ``path`` lies directly under a repo-root adopter-exempt overlay directory.

    TOP-LEVEL-ANCHORED (like ``is_default_exempt_root``): only ``<name>/...`` where ``name``
    is a validated ``.claude/skills/corpus-management/adopter-config.json`` entry AND ``name`` is the FIRST repo-relative
    path component matches. A nested directory or file merely named the same elsewhere is
    NOT matched, so an adopter entry can never blind a gate over shipped nested content.
    Applies independently of ``exclude_default_roots``, so the PII and placeholder gates,
    which retain the default exempt roots, still skip the adopter's overlay, which is the
    point. The secrets gate does not honour it (``adopter_exempt=False``).
    """
    if not ADOPTER_EXTRA_EXEMPT_DIRS:
        return False
    root = (REPO_ROOT if repo_root is None else Path(repo_root)).resolve()
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = root / candidate
    try:
        resolved = candidate.resolve()
        rel = resolved.relative_to(root)
    except (ValueError, OSError):
        return False
    if not (len(rel.parts) >= 1 and rel.parts[0] in ADOPTER_EXTRA_EXEMPT_DIRS):
        return False
    # The config semantic is an overlay DIRECTORY name, so the matched top-level component
    # must be a directory: this stops a top-level FILE whose name collides with an entry
    # (e.g. a shipped README.md) from being exempted, which would blind a gate over shipped
    # content. A path IS exempt when its first component names an adopter overlay directory.
    return (root / rel.parts[0]).is_dir()



def is_target(
    path: Path,
    *,
    suffixes: Iterable[str] = MARKDOWN_SUFFIXES,
    exempt_dirs: Iterable[str] = DEFAULT_EXEMPT_DIRS,
    exempt_files: Iterable[str] = (),
    repo_root: Path | None = None,
    exclude_default_roots: bool = True,
    adopter_exempt: bool = True,
) -> bool:
    """Return True if ``path`` is a file the linter should scan.

    A path is a target when:
      - its suffix is in ``suffixes``;
      - none of its directory parts appears in ``exempt_dirs``, tested on the
        path relative to the repository root (the path's own parts when it lies
        outside), with the ``.claude`` prefix of the project-document roots
        (``PROJECT_DOCUMENT_DIRS``, ``PROJECT_DOCUMENT_FILES``) and, for
        ``exclude_default_roots=False`` safety callers, of ``SAFETY_SOURCE_ROOTS``
        not counted;
      - it is outside the default exempt roots unless explicitly retained;
      - it is outside the adopter's overlay (:func:`is_adopter_exempt`), unless
        ``adopter_exempt`` is False;
      - it matches no ``exempt_files`` entry (:func:`is_exempt_file`).

    The caller passes its own suffix and exempt sets. The defaults are
    the common markdown-linter set: scan only ``.md``
    (``MARKDOWN_SUFFIXES``) and skip the ``DEFAULT_EXEMPT_DIRS`` set (``.git``,
    ``node_modules``, ``__pycache__``, ``.claude``, ``.working``, ``references``,
    ``.ref``, ``.scratch``, ``.private``), with no per-file exemptions.

    Implementation note: if the same exempt sets are checked many times
    (e.g., during a recursive walk), prefer to pass pre-constructed
    ``set`` / ``frozenset`` values so the conversion happens once
    rather than per call. ``iter_targets`` does this internally.
    """
    suffixes_set = suffixes if isinstance(suffixes, (set, frozenset)) else set(suffixes)
    exempt_dirs_set = exempt_dirs if isinstance(exempt_dirs, (set, frozenset)) else set(exempt_dirs)
    exempt_files_set = exempt_files if isinstance(exempt_files, (set, frozenset)) else set(exempt_files)
    if path.suffix not in suffixes_set:
        return False
    # Adopter overlay-exemption: TOP-LEVEL-ANCHORED, independent of
    # exclude_default_roots; only the secrets gate opts out.
    if adopter_exempt and is_adopter_exempt(path, repo_root=repo_root):
        return False
    # Test the exempt directories against the repository-relative
    # path, so a component above the repository root never exempts a file, and
    # admit the moved project documents (and, for safety callers, the moved source
    # trees) ahead of the .claude part check.
    if in_exempt_dir(
        path, exempt_dirs_set, repo_root=repo_root,
        exclude_default_roots=exclude_default_roots,
    ):
        return False
    if exclude_default_roots and is_default_exempt_root(path, repo_root=repo_root):
        return False
    if is_exempt_file(path, exempt_files_set, repo_root=repo_root):
        return False
    return True


def is_exempt_file(
    path: Path,
    exempt_files: Iterable[str],
    *,
    repo_root: Path | None = None,
) -> bool:
    """Return True if ``path`` matches an entry of ``exempt_files``.

    An entry without a ``/`` is a basename and matches a file of that name in
    any directory (``path.name``). An entry with a ``/`` is a
    repository-relative POSIX path and matches only the file at that path
    under ``repo_root`` (``REPO_ROOT`` when None); a path outside the root
    matches no such entry. ``exempt_files`` may be a single-pass iterator.
    """
    # Read the entries once: the basename check would use up an iterator.
    entries = tuple(exempt_files)
    if path.name in entries:
        return True
    qualified = [entry for entry in entries if "/" in entry]
    if not qualified:
        return False
    root = REPO_ROOT if repo_root is None else Path(repo_root)
    try:
        rel = Path(path).resolve().relative_to(root.resolve()).as_posix()
    except (ValueError, OSError):
        return False
    return rel in qualified


def is_markdown_target(
    path: Path,
    *,
    exempt_dirs: Iterable[str] = DEFAULT_EXEMPT_DIRS,
    exempt_files: Iterable[str] = (),
    repo_root: Path | None = None,
    exclude_default_roots: bool = True,
) -> bool:
    """Return True if ``path`` is a markdown file the linter should scan.

    Convenience wrapper around :func:`is_target` with the markdown suffix
    set. Root policy arguments are forwarded unchanged.
    """
    return is_target(
        path,
        suffixes=MARKDOWN_SUFFIXES,
        exempt_dirs=exempt_dirs,
        exempt_files=exempt_files,
        repo_root=repo_root,
        exclude_default_roots=exclude_default_roots,
    )


def iter_targets(
    paths: Iterable[str | Path],
    *,
    suffixes: Iterable[str] = MARKDOWN_SUFFIXES,
    exempt_dirs: Iterable[str] = DEFAULT_EXEMPT_DIRS,
    exempt_files: Iterable[str] = (),
    repo_root: Path | None = None,
    exclude_default_roots: bool = True,
    skip_test_scratch: bool = False,
    adopter_exempt: bool = True,
) -> list[Path]:
    """Return deduplicated, ordered list of targets matching ``suffixes``.

    For each entry in ``paths``:
      - if it is a file and matches :func:`is_target`, include it;
      - if it is a directory, walk it recursively and include every
        file whose suffix is in ``suffixes`` and that passes
        :func:`is_target`; with ``skip_test_scratch`` (default off),
        prune the ``tests/tmp`` scratch tree (:data:`TEST_SCRATCH_ROOT`)
        from the walk, never entering it, unless the directory is inside it.

    Paths are resolved before deduplication. Order across the input is
    preserved. Relative input paths retain their current-working-directory
    interpretation; repo_root controls only the exemption boundary.
    """
    targets: list[Path] = []
    seen: set[Path] = set()
    suffixes_set = set(suffixes)
    exempt_dirs_set = set(exempt_dirs)
    exempt_files_set = set(exempt_files)

    for raw in paths:
        p = Path(raw).resolve()
        if p.is_file():
            if is_target(
                p,
                suffixes=suffixes_set,
                exempt_dirs=exempt_dirs_set,
                exempt_files=exempt_files_set,
                repo_root=repo_root,
                exclude_default_roots=exclude_default_roots,
                adopter_exempt=adopter_exempt,
            ):
                if p not in seen:
                    targets.append(p)
                    seen.add(p)
        elif p.is_dir():
            # Opt-in skip of the tests/tmp scratch (TEST_SCRATCH_ROOT) unless the walk starts inside it;
            # the walk prunes it, so it never lists or enters that tree.
            scratch = test_scratch_dir(repo_root) if skip_test_scratch else None
            if scratch is not None and not p.is_relative_to(scratch):
                walk: Iterable[Path] = walk_files_pruned(p, scratch)
            else:
                walk = p.rglob("*")
            for f in walk:
                if not f.is_file():
                    continue
                if is_target(
                    f,
                    suffixes=suffixes_set,
                    exempt_dirs=exempt_dirs_set,
                    exempt_files=exempt_files_set,
                    repo_root=repo_root,
                    exclude_default_roots=exclude_default_roots,
                    adopter_exempt=adopter_exempt,
                ):
                    if f not in seen:
                        targets.append(f)
                        seen.add(f)
    return targets


def iter_markdown_targets(
    paths: Iterable[str | Path],
    *,
    exempt_dirs: Iterable[str] = DEFAULT_EXEMPT_DIRS,
    exempt_files: Iterable[str] = (),
    repo_root: Path | None = None,
    exclude_default_roots: bool = True,
    skip_test_scratch: bool = False,
) -> list[Path]:
    """Return deduplicated, ordered list of markdown targets under ``paths``.

    Convenience wrapper around :func:`iter_targets` with the markdown
    suffix set. Retained for callers that scan only ``.md``.
    """
    return iter_targets(
        paths,
        suffixes=MARKDOWN_SUFFIXES,
        exempt_dirs=exempt_dirs,
        exempt_files=exempt_files,
        repo_root=repo_root,
        exclude_default_roots=exclude_default_roots,
        skip_test_scratch=skip_test_scratch,
    )


def check_explicit_paths(
    paths: Iterable[str],
    *,
    repo_root: Path | None = None,
    allow_outside: bool = False,
) -> list[str]:
    """Refusal messages for explicit linter arguments that would be mis-targeted or skipped.

    A content linter given explicit paths is a control only if it scans what the caller
    named. :func:`iter_scan_roots_markdown` resolves each entry against ``repo_root``
    (never the current directory) and silently drops an entry that does not exist, so,
    in the earlier repository, three inputs passed without scanning the intended file:

    * a path that does not exist (a typo, or a file in another worktree), which scanned
      nothing and exited 0;
    * a RELATIVE path given while the current directory is not ``repo_root`` itself
      (outside the tree, or a subdirectory of it), which scanned the file at that path
      under ``repo_root``, not the file the caller was looking at;
    * an absolute path outside ``repo_root`` (``allow_outside=False``), which a linter
      whose vocabulary and repo-relative reporting belong to its own tree cannot scan
      soundly (``lint-language`` raised a ValueError traceback). Run the target tree's
      own ``.claude/skills/corpus-management/tools/`` copy instead.

    Returns one message per refused argument; an empty list means none of the three
    shapes above applies, NOT that every argument will be scanned. Residue, stated: an
    existing path can still yield no scan through the linter's own documented
    exemptions or file-type filter (for example ``.claude/skills/corpus-management/src/``, a generated
    ``governance/`` artefact, or a non-``.md`` file), and a DIRECTORY argument's descendants
    are walked without a per-file containment check (no symlinks exist in the corpus).
    Use :func:`guard_explicit_paths` in a wrapper: it refuses and normalizes.
    """
    root = (repo_root if repo_root is not None else REPO_ROOT).resolve()
    cwd = Path.cwd().resolve()
    errors: list[str] = []
    for p in paths:
        if not str(p).strip():
            # An empty entry resolves to the tree root, so the linter would scan the
            # whole tree as an EXPLICIT path, bypassing its default exemptions.
            errors.append(f"{p!r}: an empty path argument is refused (it would resolve to the tree "
                          f"root and scan everything as an explicit path).")
            continue
        given = Path(p)
        if not given.is_absolute() and cwd != root:
            errors.append(
                f"{p}: relative path given from {cwd}, which is not this linter's tree root "
                f"{root}; it would resolve against {root}, not the current directory. Pass an "
                f"absolute path, run from {root}, or run the linter copy in the tree you are "
                f"working in."
            )
            continue
        target = root / given
        resolved = target.resolve()
        if not allow_outside and resolved != root and root not in resolved.parents:
            errors.append(
                f"{p}: outside this linter's tree ({root}); run the .claude/skills/corpus-management/tools/ copy in the "
                f"tree that holds the file."
            )
            continue
        if not target.exists():
            errors.append(f"{p}: does not exist (resolved to {target}); nothing would be scanned.")
    return errors


def positional_args(argv: Iterable[str], known_flags: Iterable[str] = ("--self-test",)) -> list[str]:
    """Positional (path) arguments from a hand-parsed argv, refusing what would be dropped.

    In the earlier repository, several linters filtered argv with ``not a.startswith("-")``,
    which silently discarded an unknown option AND a dash-prefixed filename even after ``--``,
    so ``-- -missing.md`` scanned the defaults and exited 0. Every token after a ``--``
    separator is positional; before it, a dash token must be one of ``known_flags`` or the
    call prints an error and raises ``SystemExit(2)``. Pass the result to the explicit-path
    guard.
    """
    argv = list(argv)
    tail: list[str] = []
    if "--" in argv:
        i = argv.index("--")
        argv, tail = argv[:i], argv[i + 1:]
    known = set(known_flags)
    repeated = sorted({a for a in argv if a in known and argv.count(a) > 1})
    if repeated:
        for a in repeated:
            print(f"ERROR: {a}: given more than once (use -- before a path that looks like an "
                  f"option).", file=sys.stderr)
        raise SystemExit(2)
    unknown = [a for a in argv if a.startswith("-") and a not in known]
    if unknown:
        for a in unknown:
            print(f"ERROR: {a}: unknown option (use -- before a path that begins with '-').",
                  file=sys.stderr)
        raise SystemExit(2)
    return [a for a in argv if not a.startswith("-")] + tail


def strict_flags(argv: Iterable[str], allowed: Iterable[str]) -> set[str]:
    """The flags of a tool that takes flags only, refusing anything else.

    In the earlier repository, several build and check tools tested ``"--check" in argv`` and
    ran their DEFAULT branch for any other input, so a mistyped ``--chck`` silently regenerated
    a committed artefact instead of checking it, and exited 0. Every token must be one of
    ``allowed``, given at most once; an unknown flag, a positional argument, a ``--`` separator,
    or a repeated flag prints an error and raises ``SystemExit(2)`` BEFORE the tool does
    anything. Returns the set of flags given.
    """
    argv = list(argv)
    known = set(allowed)
    errors: list[str] = []
    for a in argv:
        if a not in known:
            kind = "unknown option" if a.startswith("-") else "unexpected argument"
            errors.append(f"{a!r}: {kind} (allowed: {', '.join(sorted(known)) or 'none'}).")
    for a in sorted({a for a in argv if a in known and argv.count(a) > 1}):
        errors.append(f"{a}: given more than once.")
    if errors:
        for msg in errors:
            print(f"ERROR: {msg}", file=sys.stderr)
        raise SystemExit(2)
    return set(argv)


def flag_before_separator(argv: Iterable[str], flag: str) -> bool:
    """True when ``flag`` appears before any ``--`` separator (a token after ``--`` is a path).

    Call it only AFTER :func:`positional_args` has validated the same argv, so a flag test can
    never pre-empt the explicit-path refusal (in the earlier repository, ``-- --self-test
    missing.md`` ran the self-test and skipped the refusal)."""
    argv = list(argv)
    return flag in (argv[:argv.index("--")] if "--" in argv else argv)


def self_test_requested(argv: Iterable[str], paths: Iterable[str]) -> bool:
    """True when ``--self-test`` was given before any ``--``; refuses (exit 2) when paths were also
    given, since a self-test would ignore them and they would escape the explicit-path guard
    (in the earlier repository, ``--self-test -- missing.md`` exited 0)."""
    if not flag_before_separator(argv, "--self-test"):
        return False
    paths = list(paths)
    if paths:
        print(f"ERROR: --self-test takes no paths (given: {' '.join(paths)}); run the self-test "
              f"and the path scan separately.", file=sys.stderr)
        raise SystemExit(2)
    return True


def require_dir(path, flag: str) -> Path:
    """An explicit directory argument, resolved, or a refusal (stderr, SystemExit(2)) when
    it is not an existing directory (in the earlier repository, several --root overrides
    scanned nothing and exited 0).

    The path is checked AS GIVEN before it is resolved: the kernel follows each component in
    turn, so ``missing/../real`` and ``file/../real`` do not exist, but ``resolve()`` normalizes
    them lexically into ``real`` and a root nobody named would be scanned."""
    if not str(path).strip():
        # An empty value (--flag= or --flag "") would resolve to the current directory and pass.
        print(f"ERROR: {flag} needs a directory argument (an empty value is refused).", file=sys.stderr)
        raise SystemExit(2)
    try:
        given = Path(path)
        # Probe the path AS GIVEN (the kernel walks it component by component), then resolve.
        is_dir = given.is_dir()
        p = given.resolve()
    except (OSError, RuntimeError, ValueError) as exc:
        # Python 3.11's is_dir() raises on EACCES where newer versions return False, and its
        # resolve() raises RuntimeError on a symlink loop; ValueError is an embedded NUL byte.
        print(f"ERROR: {flag} {path}: unreadable or unresolvable ({exc}); nothing would be checked.",
              file=sys.stderr)
        raise SystemExit(2)
    if not is_dir:
        print(f"ERROR: {flag} {path}: not a directory as given (checked before any '..' is "
              f"normalized); nothing would be checked.", file=sys.stderr)
        raise SystemExit(2)
    return p


def require_git_worktree_at(root: Path) -> str | None:
    """A refusal message when ``root`` is not inside a git work tree, else None."""
    import subprocess

    try:
        inside = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"],
                                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                check=True).stdout.strip()
    except (subprocess.CalledProcessError, OSError) as exc:
        return f"{root} is not inside a git work tree ({exc}); nothing can be checked."
    if inside != "true":
        return f"{root} is not inside a git work tree (git reports {inside!r}); nothing can be checked."
    return None


def guard_explicit_paths(
    paths: Iterable[str],
    *,
    repo_root: Path | None = None,
    allow_outside: bool = False,
) -> list[str]:
    """Refuse unsound explicit linter arguments (exit 2), else return them normalized.

    Prints each :func:`check_explicit_paths` message to stderr and raises
    ``SystemExit(2)`` when any argument is refused. Otherwise returns each argument
    resolved: repo-relative when it lies inside ``repo_root`` (so a spelling such as
    ``/abs/../abs/tree/file.md`` or ``tools/../README.md`` reaches the scanner in the
    form its repo-relative reporting expects), and absolute when it lies outside
    (only possible with ``allow_outside=True``). Call it only on user-given paths,
    never on a linter's default scan roots.
    """
    root = (repo_root if repo_root is not None else REPO_ROOT).resolve()
    paths = list(paths)
    refused = check_explicit_paths(paths, repo_root=root, allow_outside=allow_outside)
    if refused:
        for msg in refused:
            print(f"ERROR: {msg}", file=sys.stderr)
        raise SystemExit(2)
    out: list[str] = []
    for p in paths:
        resolved = (root / p).resolve()
        if resolved == root or root in resolved.parents:
            rel = resolved.relative_to(root)
            out.append(str(rel) if rel.parts else ".")
        else:
            out.append(str(resolved))
    return out



def guard_explicit_paths_cwd(
    paths: Iterable[str],
    *,
    repo_root: Path | None = None,
    allow_outside: bool = False,
    base: Path | None = None,
) -> list[str]:
    """Explicit-path guard for the :func:`iter_targets` family: refuse or normalize.

    :func:`iter_targets` resolves a relative entry against the CURRENT DIRECTORY (the
    conventional CLI meaning, kept here) and silently drops an entry that is neither a
    file nor a directory, so in the earlier repository a missing explicit path
    scanned nothing and exited 0. This guard resolves each user-given entry against
    ``base`` (default: the current directory; a linter whose documented contract is
    ``--root``-relative passes its live root) and refuses, with messages on stderr and
    ``SystemExit(2)``:

    * an entry that does not exist, since nothing would be scanned;
    * with ``allow_outside=False``, an entry that resolves outside ``repo_root``, since a
      linter whose checks read this tree's registers, glossary, inventory or git history,
      or whose reporting is repo-relative, cannot scan another tree soundly (run the
      ``.claude/skills/corpus-management/tools/`` copy in the tree that holds the file).

    Returns the entries resolved to ABSOLUTE paths (``..`` and ``//`` spellings
    normalized), which the cwd-resolving walkers consume unchanged. Call it only on
    user-given paths, never on a linter's default or computed scan list. Residue, stated:
    an existing entry can still yield no scan through the linter's own exemptions or
    file-type filter, and a directory's descendants are walked without a per-file
    containment check (no symlinks exist in the corpus).
    """
    root = (repo_root if repo_root is not None else REPO_ROOT).resolve()
    anchor = (base if base is not None else Path.cwd()).resolve()
    errors: list[str] = []
    out: list[str] = []
    for p in paths:
        if not str(p).strip():
            # An empty entry resolves to the anchor directory and scans all of it.
            errors.append(f"{p!r}: an empty path argument is refused (it would resolve to "
                          f"{anchor} and scan everything there as an explicit path).")
            continue
        resolved = (anchor / Path(p)).resolve()
        if not allow_outside and resolved != root and root not in resolved.parents:
            errors.append(
                f"{p}: outside this linter's tree ({root}); run the .claude/skills/corpus-management/tools/ copy in the "
                f"tree that holds the file."
            )
        elif not resolved.exists():
            errors.append(f"{p}: does not exist (resolved to {resolved}); nothing would be scanned.")
        else:
            out.append(str(resolved))
    if errors:
        for msg in errors:
            print(f"ERROR: {msg}", file=sys.stderr)
        raise SystemExit(2)
    return out

def iter_scan_roots_markdown(
    paths: Iterable[str],
    *,
    repo_root: Path | None = None,
) -> list[Path]:
    """Sorted, deduplicated ``.md`` files under explicit repo-relative scan roots.

    The allow-list walker shared by the explicit-scan-root content linters:
    they enumerate their scan roots (typically ``AUDITED_DOMAIN_DIRS`` plus
    root meta files) and subtract per-linter exempt files/prefixes at the
    call site, rather than walking the repository root and subtracting
    ``DEFAULT_EXEMPT_DIRS`` the way :func:`iter_markdown_targets` callers
    do. In the earlier repository, a dozen linters carried this loop verbatim.

    Each entry is taken relative to ``repo_root``: a ``.md`` FILE entry is
    included as-is; a DIRECTORY entry contributes every ``.md`` beneath it
    recursively. The default root exemption AND the adopter overlay-exemption are
    subtracted. No other component exemptions are applied, so explicitly listed
    operational roots remain in scope.
    Otherwise, no exempt-directory subtraction happens here
    (an allow-list linter's scan roots ARE its scope) and paths are not
    resolved (matching the historical walkers, so reported paths and
    ordering are unchanged). ``repo_root`` defaults to :data:`REPO_ROOT`;
    a linter whose ``--root`` flag rebinds its module-level root passes
    its own current value explicitly.
    """
    root = repo_root if repo_root is not None else REPO_ROOT
    files: set[Path] = set()
    for p in paths:
        path = root / p
        if path.is_file() and path.suffix == ".md":
            files.add(path)
        elif path.is_dir():
            files.update(path.rglob("*.md"))
    return sorted(
        f for f in files
        if not is_default_exempt_root(f, repo_root=root)
        and not is_adopter_exempt(f, repo_root=root)  # honour the adopter overlay here too
    )


def read_text_safe(path: Path) -> str | None:
    """Read ``path`` as UTF-8 text; return ``None`` on a decode error.

    Linters that scan a heterogeneous file tree should skip files that
    are not valid UTF-8 (binary files mis-named with ``.md``, lock
    files, etc.) rather than aborting the entire run. The contract is:
    successful return is a string; ``None`` signals "skip this file".

    Filesystem errors (FileNotFoundError, PermissionError) are not
    caught: those represent a real environmental problem the caller
    should surface.
    """
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


class MetadataBlock:
    """Parsed document-metadata fields from a file's head window.

    Attributes:
        fields: field name to value, with a single trailing backslash
            (the metadata hard-line-break marker) stripped from the
            value and surrounding whitespace trimmed.
        raw_lines: field name to ``(lineno, raw line)`` for callers
            that need to point a finding at the exact source line.

    A field that appears more than once inside the window keeps its
    FIRST occurrence (matching the first-match semantics of the
    per-linter parsers this helper replaces).
    """

    __slots__ = ("fields", "raw_lines")

    def __init__(self) -> None:
        self.fields: dict[str, str] = {}
        self.raw_lines: dict[str, tuple[int, str]] = {}


# The generic metadata field shape shared by every corpus document:
# ``**Field:** value`` with an optional trailing backslash. This is the
# same pattern lint-metadata.py and build-taxonomy.py use; centralized
# here so parsers stop drifting apart.
METADATA_FIELD_RE = re.compile(r"^\*\*([^*]+):\*\*\s*(.*?)\s*$")

# How many leading lines of a document constitute the metadata head
# window. Matches the long-standing window in the version-bump and
# co-bump gates; a ``**Field:**``-shaped line deeper in the body (for
# example a documented placeholder in a how-to section) is body prose,
# not metadata.
METADATA_HEAD_LINES = 30


def parse_metadata_block(text: str, *, head_lines: int = METADATA_HEAD_LINES) -> MetadataBlock:
    """Parse ``**Field:** value`` metadata lines from a file's head window.

    Scans the first ``head_lines`` lines of ``text`` for the corpus
    metadata-field shape and returns a :class:`MetadataBlock`. Values
    have the optional trailing backslash (hard-line-break marker)
    stripped, so ``**Date:** 2026-07-01\\`` yields ``"2026-07-01"``.

    The parser is deliberately TOLERANT at this layer: it captures
    whatever value text follows the field marker (including trailing
    annotations such as ``**Date:** 2026-07-01 (draft)``). Per-field
    validity is the CALLER's judgement, so a gate can fail loud on a
    present-but-malformed value instead of silently skipping the file
    (the gate-31 silent fail-open this helper was introduced to close);
    use a validator such as :func:`parse_iso_date` on the captured
    value and treat ``None``-on-present-field as a finding.
    """
    block = MetadataBlock()
    for lineno, line in enumerate(text.splitlines()[:head_lines], start=1):
        match = METADATA_FIELD_RE.match(line)
        if not match:
            continue
        field = match.group(1)
        if field in block.fields:
            continue
        value = match.group(2)
        if value.endswith("\\"):
            value = value[:-1].rstrip()
        block.fields[field] = value
        block.raw_lines[field] = (lineno, line)
    return block


def parse_iso_date(value: str) -> datetime.date | None:
    """Return ``value`` as a date if it is EXACTLY ``YYYY-MM-DD``, else ``None``.

    The whole captured value must be the ISO date: a trailing
    annotation (``2026-07-01 (draft)``) returns ``None`` so the caller
    can distinguish a malformed-but-present field (a finding, under
    fail-loud semantics) from an absent one (a legitimate skip).
    """
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        return None


def head_version(text: str | None, *, head_lines: int = METADATA_HEAD_LINES) -> str | None:
    """Return the head-window ``Version`` or ``Library Version`` value, or ``None``.

    The Version-window trio's shared extraction (gate 40 plus the D2
    and D4 delta checks retired their identical private regex for this
    helper). Reads via :func:`parse_metadata_block`, so the corpus
    in-scope rule the trio shares is centralized here:

    - The ``Version`` field wins, then ``Library Version`` (the README's
      CalVer line); ``README Version`` is a DISTINCT field and never
      matches, exactly as the retired private regex behaved.
    - An EMPTY value is treated as absent (``None``), preserving the
      trio's scope rule that only a non-empty version value brings a
      file into scope.
    - Line-initial fields only: the retired regex tolerated leading
      whitespace before ``**Version:**``; this helper narrows to the
      canonical line-initial shape (a documented narrowing;
      no corpus file carries an indented metadata field).
    - Three further edge-case divergences from the retired regex, each
      confirmed corpus-neutral at migration time (zero live instances):
      a no-separator value (``**Version:**1.0``) now parses (the old
      regex required whitespace before the value); precedence between
      ``Version`` and ``Library Version`` is by field name rather than
      by position in the window; and an empty first ``Version`` line no
      longer falls through to a later non-empty ``Version`` line in the
      same window.
    """
    if text is None:
        return None
    fields = parse_metadata_block(text, head_lines=head_lines).fields
    value = fields.get("Version") or fields.get("Library Version")
    return value or None


def add_months(d: datetime.date, months: int) -> datetime.date:
    """Return ``d`` advanced by ``months`` calendar months.

    Handles month-end roll-forward: 31 January + 1 month yields 28/29
    February. Stdlib-only; avoids a dateutil dependency. Hoisted from the
    two freshness linters (citation-verification and tooling-provenance),
    which carried identical copies of this calendar-aware arithmetic.
    """
    total_month_index = d.month - 1 + months
    new_year = d.year + total_month_index // 12
    new_month = total_month_index % 12 + 1
    # Clamp day to last day of the new month.
    if new_month == 12:
        next_month_first = datetime.date(new_year + 1, 1, 1)
    else:
        next_month_first = datetime.date(new_year, new_month + 1, 1)
    last_day_of_new_month = (next_month_first.toordinal() - 1)
    last_day_of_new_month_date = datetime.date.fromordinal(last_day_of_new_month)
    new_day = min(d.day, last_day_of_new_month_date.day)
    return datetime.date(new_year, new_month, new_day)


def dynamic_floor(present: Iterable[int], floor: int) -> int:
    """``max(floor, oldest surviving entry)``, or ``floor`` when none survive.

    The shared kernel of the dynamic windowing floor (the bookkeeping-parity
    Check-6 ``effective_floor``, which Check 1 formerly also used; the
    changelog-mirror-header-parity gate used it too until the new repository
    removed that gate's floor): registers whose aged rows are swept to the
    private archive scope their comparisons to ``max(<fixed inception
    constant>, min(<surviving entries>))``, so a swept-out entry is
    correctly out of scope rather than flagged. Each gate keeps its own
    inception constant and row-extraction; this is only the arithmetic they
    must not drift on.
    """
    entries = list(present)
    return max(floor, min(entries)) if entries else floor


# --- Store-scope PR identity and own-PR declaration ---
# This section holds the shared PR-identity grammar below, the CHANGELOG header readers
# built on it, and the own-PR declaration (own_pr_declaration, declared_own_pr). A
# declaration is the single new singular
# root header whose PR is absent from the merge-base root headers and from origin/main's root
# headers and merge subjects. No other ref is consulted; the caller reads origin/main
# locally, without fetching or API calls. Historical edits, roll-ups, a merged PR's header and
# example headers do not declare an own PR, and ambiguity fails closed (no PR is declared).
#
# ONE shared, case-insensitive PR-identity grammar reads every identity (root and mirror header
# cells and register rows alike) and, from the same matched text, every range, so identity and
# range extraction cannot disagree (in the earlier repository, a lowercase `pr` range was a
# certain identity with no range spans). `\w` is Unicode-aware, so a digit run running into a
# Unicode letter (`123\u00e9`) is no PR number; a hyphen continues an identity only into `#` or
# a digit: `123-REVERTED` is no identity, while `#10-#x` keeps `#10` with an uncertain tail. A
# `-` connector between two numbers is a range.
_STORE_PR_NUM = r"#?\d+(?!\w|\.\d|-(?!#|\d))"
_STORE_PR_LABEL = r"(?:PRs?\s+)?"
_STORE_PR_IDENTITY = (
    _STORE_PR_LABEL + _STORE_PR_NUM
    + r"(?:(?:\s*(?:[,&]|\band\b|-))+\s*" + _STORE_PR_LABEL + _STORE_PR_NUM + r")*"
)
STORE_PR_IDENTITY_RE = re.compile("^" + _STORE_PR_IDENTITY, re.IGNORECASE)
# The same grammar, unanchored, for the over-read (ceiling and protection) side: every identity
# run that opens on `#`.
_STORE_PR_RUN_RE = re.compile(r"(?=#)" + _STORE_PR_IDENTITY, re.IGNORECASE)
# In text the grammar matched, digits are only PR numbers and `-` is only a range connector.
_STORE_PR_PART_RE = re.compile(r"\d+|-")
# The three root and mirror header forms. Their dates and version cells are exact; their `PR`
# labels are case-insensitive like the grammar; the PR cell itself is read by the grammar.
# The legacy form has no closing delimiter, so its cell runs to the end of the line, and any PR
# identity in the tail after the identity makes it ambiguous: a `#N` token, or a run of the
# shared grammar, labelled or bare, in any case, or with its label glued on (`/ PR 123`,
# `pr 123`, `PRs 123`, `/ 123`, `PR123`). A compact or weekly cell is certain only when
# nothing but a `(N PRs)` count follows the identity.
CHANGELOG_HEADER_PRS_RE = re.compile(
    r"^(?:##[ \t]+\d{4}-\d{2}-\d{2},[^\n]*?\b(?i:PRs?)[ \t]+(?P<a>#\d[^\n]*)"
    r"|\*\*\d{4}-\d{2}-\d{2} \| [0-9.]+ \| (?i:PRs?) (?P<b>#\d[^*\n]*)\*\*"
    r"|\*\*Week of \d{4}-\d{2}-\d{2} \((?i:PRs?) (?P<c>#\d[^)\n]*)\)\*\*)"
)
_HEADER_PR_TOKEN_RE = re.compile(r"#(\d+)(?!\d|\.\d)")
# The legacy tail probe: the shared grammar, unanchored, opening after no word character or
# right after a glued `PR` or `PRs` label.
_HEADER_TAIL_IDENTITY_RE = re.compile(
    r"(?:(?<!\w)|(?<=PR)|(?<=PRs))" + _STORE_PR_IDENTITY, re.IGNORECASE
)
_HEADER_PR_COUNT_RE = re.compile(r"\(\d+ PRs?\)", re.IGNORECASE)
CHANGELOG_ENTRY_BOUNDARY_RE = re.compile(
    r"^(?:##[ \t]+\d{4}-\d{2}-\d{2},|\*\*\d{4}-\d{2}-\d{2} \| |\*\*Week of \d{4}-\d{2}-\d{2}\b)"
)
# A line shaped like an entry header that the boundary grammar does not read: a markdown
# heading naming a date or a `#N` token, or a bold lead-in opening on a date, `Week`, `PR` or
# `MILESTONE` (a compact header with other separators, `### 2026-09-30 PR #N`). Body
# subsection headings (`### Added`) name neither and stay body lines.
_HEADER_LIKE_RE = re.compile(
    r"^[ \t]{0,3}(?:#{1,6}\s+[^\n]*?(?:\d{4}-\d{2}-\d{2}|#\d)"
    r"|(?:\*\*|__)[ \t]*(?:\d{4}-\d{2}-\d{2}|Week\b|PRs?\b|MILESTONE\b))",
    re.IGNORECASE,
)
# Fenced-block and HTML-comment delimiters. Nothing is masked by them: they only make the
# surrounding structure uncertain, which disables declaration when the delimiter line is at
# or above the candidate header.
STORE_EXAMPLE_DELIMITERS = (chr(96) * 3, "~~~", "<!--", "-->")


class StorePRs(list):
    """A parsed identity with optional inclusive ranges and uncertainty."""

    def __init__(self, values: Iterable[int], *, certain: bool = True,
                 spans: tuple[tuple[int, int], ...] = ()) -> None:
        super().__init__(values)
        self.certain = certain
        self.spans = spans


def _identity_parts(identity: str) -> tuple[list[int], tuple[tuple[int, int], ...]]:
    """The PR numbers in order, and the inclusive ranges, of text the shared grammar matched."""
    values: list[int] = []
    spans: list[tuple[int, int]] = []
    dash = False
    for part in _STORE_PR_PART_RE.findall(identity):
        if part == "-":
            dash = True
            continue
        number = int(part)
        if dash and values:
            spans.append((min(values[-1], number), max(values[-1], number)))
        values.append(number)
        dash = False
    return values, tuple(spans)


def changelog_entry_boundary(line: str) -> bool:
    """Recognize entry boundaries even when their PR cells cannot be parsed."""
    return bool(CHANGELOG_ENTRY_BOUNDARY_RE.match(line))


def changelog_header_like(line: str) -> bool:
    """A recognized boundary, or a header-shaped line the boundary grammar cannot read."""
    return changelog_entry_boundary(line) or bool(_HEADER_LIKE_RE.match(line))


def store_example_delimiter(line: str) -> bool:
    """True for a line carrying a fence or HTML-comment delimiter anywhere."""
    return any(token in line for token in STORE_EXAMPLE_DELIMITERS)


def _header_identity(line: str) -> tuple[str, StorePRs]:
    """The raw PR cell of a recognized header form, and its identity under the shared grammar."""
    match = CHANGELOG_HEADER_PRS_RE.match(line)
    if not match:
        return "", StorePRs([], certain=False)
    cell = match.group("a") or match.group("b") or match.group("c") or ""
    identity = STORE_PR_IDENTITY_RE.match(cell)
    if identity is None:
        return cell, StorePRs([], certain=False)
    values, spans = _identity_parts(identity.group(0))
    tail = cell[identity.end():]
    if match.group("a") is not None:
        certain = not (_HEADER_PR_TOKEN_RE.search(tail) or _HEADER_TAIL_IDENTITY_RE.search(tail))
    else:
        certain = not _HEADER_PR_COUNT_RE.sub("", tail).strip()
    return cell, StorePRs(values, certain=certain, spans=spans)


def changelog_header_prs(line: str) -> list[int]:
    """Read complete identities; unknown or ambiguous cells remain evaluated.

    Ranges return endpoints here. The own-PR declaration checks each PR against
    the merge-base and origin/main ranges as intervals, interiors included,
    without expanding large ranges.
    """
    _cell, prs = _header_identity(line)
    return list(prs) if prs.certain else []


def _header_over_read(line: str) -> tuple[list[int], tuple[tuple[int, int], ...]]:
    """The ceiling and protection side: every grammar run in the cell, plus every `#N` token.

    Over-reading only raises the ceiling and protects more PRs, so an ambiguous
    or unparsed cell still counts everything it names.
    """
    cell, _prs = _header_identity(line)
    values: list[int] = []
    spans: list[tuple[int, int]] = []
    for run in _STORE_PR_RUN_RE.finditer(cell):
        run_values, run_spans = _identity_parts(run.group(0))
        values.extend(run_values)
        spans.extend(run_spans)
    values.extend(int(n) for n in _HEADER_PR_TOKEN_RE.findall(cell))
    return values, tuple(spans)


def _header_ranges(line: str) -> tuple[tuple[int, int], ...]:
    """Inclusive PR coverage, represented as intervals to avoid expansion."""
    values, spans = _header_over_read(line)
    return tuple((n, n) for n in values) + spans


def _changelog_ranges(text: str) -> tuple[tuple[int, int], ...]:
    return tuple(span for line in text.splitlines() for span in _header_ranges(line))


def _contains_pr(spans: Iterable[tuple[int, int]], pr: int) -> bool:
    return any(lo <= pr <= hi for lo, hi in spans)


def own_pr_declaration(changelog_text: str, base_changelog_text: str,
                       main_changelog_text: str = "",
                       merged_prs: Iterable[tuple[int, int]] = ()) -> tuple[int | None, str]:
    """The declared own PR, or None with the reason no PR is declared.

    The declaration is the single new (against the merge-base) singular root
    header naming a PR absent from the merge-base root headers, from
    origin/main's root headers and from origin/main's merge subjects
    (``merged_prs``), range interiors included. Historical corrections,
    roll-ups and a merged PR's header (a squash-merged or merge-committed
    parent's entry on a branch not yet rebased) therefore never declare. A new
    header-shaped line that does not parse, a second new identity, a combined
    identity, or a fence or comment delimiter at or above the candidate is
    ambiguous and fails closed, so a fenced or commented example header can
    never declare. No other ref is read: an open PR's header carried onto a
    stacked branch that has no own entry yet is indistinguishable offline from
    an own entry and declares.
    """
    base_lines = {line.strip() for line in base_changelog_text.splitlines()
                  if changelog_header_like(line)}
    known = (_changelog_ranges(base_changelog_text) + _changelog_ranges(main_changelog_text)
             + tuple(merged_prs))
    first_delimiter: int | None = None
    candidates: list[tuple[int, list[int]]] = []
    for lineno, line in enumerate(changelog_text.splitlines(), 1):
        if first_delimiter is None and store_example_delimiter(line):
            first_delimiter = lineno
        if not changelog_header_like(line) or line.strip() in base_lines:
            continue
        prs = changelog_header_prs(line) if changelog_entry_boundary(line) else []
        if not prs:
            return None, f"new root header at line {lineno} has no parseable PR identity"
        if all(_contains_pr(known, pr) for pr in prs):
            continue
        candidates.append((lineno, prs))
    if not candidates:
        return None, ("no new root header names a PR absent from the merge-base headers and "
                      "from origin/main's headers and merge subjects")
    if len(candidates) > 1:
        lines = ", ".join(str(lineno) for lineno, _ in candidates)
        return None, (f"new root headers at lines {lines} name PRs absent from the merge-base "
                      "and origin/main, so one own PR cannot be identified")
    lineno, prs = candidates[0]
    if len(set(prs)) != 1:
        return None, f"the new root header at line {lineno} names more than one PR"
    if first_delimiter is not None and first_delimiter <= lineno:
        return None, (f"a fence or comment delimiter at root line {first_delimiter} is at or "
                      f"above the candidate header at line {lineno}")
    return prs[0], ""


def declared_own_pr(changelog_text: str, base_changelog_text: str,
                    main_changelog_text: str = "",
                    merged_prs: Iterable[tuple[int, int]] = ()) -> int | None:
    """The declared own PR (see own_pr_declaration), or None."""
    return own_pr_declaration(changelog_text, base_changelog_text, main_changelog_text,
                              merged_prs)[0]


def split_row(line: str) -> list[str]:
    """Return the stripped cells of a markdown table row (bounding pipes dropped)."""
    parts = line.split("|")
    if parts and parts[0].strip() == "":
        parts = parts[1:]
    if parts and parts[-1].strip() == "":
        parts = parts[:-1]
    return [c.strip() for c in parts]


def is_separator_row(cells: list[str]) -> bool:
    """True for a ``|---|---|`` style separator row (or an empty pipe line).

    ``cells`` is a :func:`split_row` result. An EMPTY cell list is not a
    separator (returns False). One caller (the matrix control-code gate)
    deliberately keeps its own empty-is-separator variant; the other
    table-scanning framework gates share this definition.
    """
    return bool(cells) and set("".join(cells)) <= set("-: ")


# Inline code spans. Two shapes are in live use and they are NOT
# interchangeable, so both are named here:
#
# - ``CODE_SPAN_RE`` is the multi-backtick-aware form: a run of N
#   backticks, content, a closing run of N backticks (the CommonMark
#   code-span shape, so ``...`` spans with embedded single backticks
#   are handled).
# - ``SIMPLE_CODE_SPAN_RE`` is the single-backtick form several gates
#   deliberately use (their corpora only carry single-backtick spans,
#   and the simpler pattern cannot pair two fence-like runs).
#
# What a gate does WITH a matched span (drop it, blank it
# length-preserving, mask it with a placeholder) is per-gate semantics
# and stays at the call site; only the span grammar is shared.
CODE_SPAN_RE = re.compile(r"(`+)(.+?)\1")
SIMPLE_CODE_SPAN_RE = re.compile(r"`[^`]*`")


def strip_code_spans(line: str) -> str:
    """Return ``line`` with multi-backtick-aware inline code spans removed."""
    return CODE_SPAN_RE.sub("", line)


def is_fence_line(line: str) -> bool:
    """True if ``line`` is a fenced-code-block delimiter.

    A fence starts with three backticks (``` ``` ```) OR three tildes
    (``~~~``), preceded by zero to three ASCII spaces (the CommonMark fence
    indent limit). Four or more leading spaces are not a fence: under
    CommonMark such a line is indented code, or a paragraph continuation, so
    it neither opens nor closes a block. Tabs advance indentation to a
    multiple of four columns, so a tab before the marker also makes the line
    ineligible. This is the same rule as the AIQT generic core's
    ``aiqt_corpus.is_fence_line``. Container blocks are not modelled: a
    fence nested in a list item four or more columns in, after a
    block-quote ``>``, or opened on the list-marker line itself (``- ``
    then a marker) is not recognized, and a fence CommonMark closes where
    its container ends stays open to this model until the next recognized
    fence line. Both fence characters count so that a stray
    CommonMark-valid ``~~~`` fence cannot silently suppress scanning of
    everything after it (the tilde-blindness class).

    This is the SHARED fence predicate the corpus linters use for their
    in-code-block skip loops, so a fence toggle is recognized consistently
    across gates. It replaces the per-linter private ``startswith("```")``
    checks, six of which were tilde-blind in the earlier repository before this
    consolidation. A toggle is a toggle: this predicate does not pair fences by
    character or match fence widths, consistent with :func:`iter_non_code_lines`.
    """
    return re.match(r" {0,3}(?:`{3}|~{3})", line) is not None


def iter_non_code_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield ``(lineno, line)`` for each line outside a fenced code block.

    ``lineno`` is 1-indexed.

    Fence detection (deliberately simple):

      - A fence is a line starting with zero to three ASCII spaces
        followed by three backticks (``` ``` ```) OR three tildes
        (``~~~``), as :func:`is_fence_line` decides. The library
        convention is backtick fences and no document currently uses
        tilde fences, but a stray CommonMark-valid ``~~~`` fence would
        otherwise silently suppress scanning of everything after it,
        so both fence characters toggle.
      - Up to three spaces of indentation before the fence are
        tolerated, the CommonMark limit. Four or more indentation
        columns, including a tab, are not a fence and do not toggle,
        so an indented backtick pair cannot hide the lines between
        it from a fence-aware gate.
      - Fence parsing is a state toggle per fence character: every
        fence line flips ``in_code``. A line containing ``\\`\\`\\``
        inside an inline code block on its own (which is unusual but
        possible) would erroneously toggle the state. The linters that
        use this helper do not encounter this in practice. Backtick
        and tilde fences are tracked with ONE toggle, not paired by
        character (a toggle is a toggle; mixed-character fence pairs
        are not a corpus shape).

    Edge cases:

      - File starts with a fence: the fence line is consumed; lines
        until the next fence are skipped; yielding resumes after the
        close.
      - Unterminated fence: every line after the unclosed fence is
        skipped. The function does not warn about unbalanced fences.
      - Nested or re-opened fences: each fence line toggles state, so
        ``` ``` ... ``` ... ``` ... ``` ``` ``` toggles include/exclude
        in pairs.

    The function does not attempt to recognize matching fence widths
    (CommonMark requires the closing fence to be at least as wide as
    the opening fence); a toggle is a toggle.
    """
    in_code = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        if is_fence_line(line):
            in_code = not in_code
            continue
        if in_code:
            continue
        yield lineno, line


# ---------------------------------------------------------------------------
# Cross-file section-reference shared constants (gates 62 and 65).
#
# The two cross-file reference linters (lint-cross-file-section-refs.py,
# the numbers phase, and lint-cross-file-section-names.py, the names
# phase) share these extraction constants. This single definition is the
# source of truth for both, so a sentinel or window change cannot drift
# between the phases.

# Cross-file section references: a section-number citation in prose.
CROSS_REF_PATTERNS = [
    re.compile(r"§\s?(\d+(?:\.\d+){0,3})"),
    re.compile(r"\bSection\s+(\d+(?:\.\d+){0,3})\b"),
]

# A markdown link to another .md file (the reference's binding target).
CROSS_MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")

# The explicit binding sentence: section numbers on the line cite the
# named external standard, not a corpus document.
CROSS_BINDING_SENTINEL = "Section numbers below refer to that standard."

# A line naming an external standard: its section numbers cite that
# standard, not a corpus document.
CROSS_EXTERNAL_CONTEXT_RE = re.compile(
    r"\b(?:ISO(?:/IEC)?|IEC|NIST|OWASP|GDPR|BASC|CSA|CCM|AICM|COBIT|CTPAT|PIP|"
    r"HIPAA|PIPEDA|DORA|MiCA|SOX|Clause|Article|Annex|SP\s?800|SP\s?600|CSF|SSDF|ASVS)\b"
)

# Maximum distance (characters) between a reference and its naming link
# for the adjacent-link class.
CROSS_ADJACENCY_WINDOW = 40


# ---------------------------------------------------------------------------
# PR-delta git-range helpers.
#
# In the earlier repository, the PR-time delta checks D1-D4 and D7 each
# carried a verbatim copy of the same ~40 lines: a ``git`` subprocess
# wrapper, the positional-base fallback to ``origin/$GITHUB_BASE_REF``,
# and merge-base resolution with a shared error message. D1-D4 and D7 now
# share the single definition below. The delta checks whose range
# resolution deliberately differs (D5's own git plus merge-base flow, D9's
# argless origin/main default) keep their own resolution flow.


def git(*args: str, raw: bool = False) -> str | bytes:
    """Run ``git <args>``; return stdout with only trailing newlines removed.

    Uses ``.rstrip(chr(10))`` NOT ``.strip()``: a ``-z`` caller gets NUL-delimited
    output whose paths may begin or end with whitespace, and stripping the whole
    string corrupts the first path leading whitespace; removing only trailing
    newlines still drops the trailing newline that non-``-z`` callers and
    ``resolve_pr_range`` rely on. ``raw=True`` returns stdout as bytes, neither
    decoded nor stripped, for output that need not be UTF-8 (tree entry names).
    Raises on non-zero exit."""
    out = subprocess.check_output(["git", *args], stdin=subprocess.DEVNULL, text=not raw)
    return out if raw else out.rstrip("\n")


def tree_entry_type(ref: str, path: str, *, repo: str | os.PathLike | None = None) -> str | None:
    """Object type of the tree entry at ``ref:path`` (``"blob"``, ``"tree"``, or ``"commit"``
    for a gitlink), or ``None`` when every tree on the way is readable and no entry is at
    ``path`` (a name not found, or a component before the last that is not a tree).

    Walks ``git ls-tree --full-tree -z`` from the root tree of ``ref``, one path component at a
    time, so it reads only the objects ``ref^{tree}`` peels through and the trees on the way,
    never the entry's own object, and passes no pathspec, so no pathspec magic applies to
    ``path``: a missing or corrupt blob still has a type here. ``--full-tree`` lists every
    entry wherever the caller runs; without it git lists only the part of each tree under the
    current directory, and from a subdirectory an existing entry read as absent. Entry names
    are compared as bytes with ``os.fsencode(path)``, the bytes git receives for
    ``ref:path``, so a sibling name that is not UTF-8 is never decoded. Absence is therefore
    established, never inferred from a failed read; a bad ref or an unreadable tree
    raises ``CalledProcessError``. Runs through ``git`` above, so the hook import graph gains
    no new subprocess call."""
    prefix = () if repo is None else ("-C", str(repo))
    tree = f"{ref}^{{tree}}"
    parts = os.fsencode(path).split(b"/")
    for depth, name in enumerate(parts):
        for record in git(*prefix, "ls-tree", "--full-tree", "-z", tree, raw=True).split(b"\0"):
            meta, _, entry = record.partition(b"\t")
            if record and entry == name:
                _mode, kind, oid = meta.decode("ascii").split()
                break
        else:
            return None
        if depth == len(parts) - 1:
            return kind
        if kind != "tree":
            return None
        tree = oid
    return None


def git_show(ref: str, path: str) -> str | None:
    """Return file content at ``ref:path`` or ``None`` if the file is absent.

    A failed read is ``None`` only when ``tree_entry_type`` establishes that ``ref`` holds no
    blob at ``path``: the path is absent, a gitlink, or a tree whose own object git cannot read.
    An intact tree is not a failed read: git prints its listing, and that is returned. Any other
    failure (a bad ref, an unreadable tree on the way to ``path``, a missing or corrupt blob)
    raises ``CalledProcessError``, so a git failure can never make a file read as added or
    deleted. The trailing ``--`` makes git read ``ref:path`` only as an object name: without it
    an absent path holding a glob character is taken as a pathspec and reads as ``''``. stderr
    is discarded, not decoded: git's message names the path, and a name that is not UTF-8
    would raise before the absence check."""
    try:
        return subprocess.check_output(
            ["git", "show", f"{ref}:{path}", "--"],
            stdin=subprocess.DEVNULL,
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        if tree_entry_type(ref, path) != "blob":
            return None
        raise


# git ls-tree accepts only the top and literal pathspec magic, so an inherited
# GIT_GLOB_PATHSPECS or GIT_ICASE_PATHSPECS makes it exit 128, and
# GIT_LITERAL_PATHSPECS or GIT_NOGLOB_PATHSPECS would read the :(literal)
# prefix git_tree_entry adds as part of the name; it runs without all four.
_TREE_ENTRY_DROPPED_ENV = (
    "GIT_GLOB_PATHSPECS", "GIT_ICASE_PATHSPECS", "GIT_LITERAL_PATHSPECS", "GIT_NOGLOB_PATHSPECS",
)


def git_tree_entry(rev: str, path: str) -> tuple[str, str] | None:
    """``(type, object id)`` of the entry the tree of ``rev`` lists at
    ``path``, or ``None`` when it lists none: git's own answer that the path
    does not exist at that revision (``git ls-tree`` exits 0 and prints
    nothing). --full-tree reads ``path`` from the repository top level, as
    ``rev:path`` does, and the :(literal) prefix keeps a name that begins
    with pathspec magic literal. Any other outcome is a failure, not that
    answer, and raises for the caller to refuse on: a nonzero exit (``rev``
    or a tree on the path unreadable) as CalledProcessError, git not
    running at all as OSError, and a listing that is not an ls-tree entry as
    ValueError."""
    env = {k: v for k, v in os.environ.items() if k not in _TREE_ENTRY_DROPPED_ENV}
    listing = subprocess.check_output(
        ["git", "ls-tree", "-z", "--full-tree", rev, "--", f":(literal){path}"],
        stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env,
    )
    if not listing:
        return None
    fields = listing.split(b"\t", 1)[0].split()
    if len(fields) != 3:
        raise ValueError(f"git ls-tree {rev} -- {path} printed {listing[:80]!r}, not an entry")
    return fields[1].decode("ascii", "replace"), fields[2].decode("ascii", "replace")


def git_show_strict(ref: str, path: str) -> str | None:
    """File content at ``ref:path``, or ``None`` only when git_tree_entry
    finds no entry there (the path does not exist at that revision) or an
    entry that is not a blob (a gitlink or a tree), which holds no file
    content: ``git show`` exits 128 on a gitlink whose commit the repository
    does not hold and prints a held commit's log or a tree's listing, so
    neither is read, as D4's blob_at reads them. As in git_show, a
    failure is never read as absence: the listing's own failures, and a
    listed blob whose ``git show`` read exits nonzero, raise
    CalledProcessError; git not running at all raises OSError, and
    content the locale codec cannot decode UnicodeDecodeError."""
    entry = git_tree_entry(ref, path)
    if entry is None or entry[0] != "blob":
        return None
    return subprocess.check_output(
        ["git", "show", f"{ref}:{path}"],
        stdin=subprocess.DEVNULL,
        text=True,
        stderr=subprocess.DEVNULL,
    )


class PrRangeError(Exception):
    """A PR base/head range could not be resolved.

    ``str(exc)`` is the exact operator-facing message the delta checks print
    to stderr before returning exit code 2; those checks share the wording
    verbatim.
    """


def pr_range_resolution(head: str) -> tuple[str, str]:
    """``(head commit SHA, repository top-level)`` the range resolves to, in
    the repository git selects from the current directory. A ref that no
    longer resolves is echoed back verbatim and a missing work tree is
    reported as such, so a refusal message can still be composed. The top
    level is diagnostic only: git failing to run at all (OSError) or printing
    a top level the locale codec cannot decode (UnicodeDecodeError, a path
    that is not valid UTF-8) degrades it the same way, as D12's _toplevel
    does, so resolve_pr_range, which runs this on every call, keeps the
    gate's real verdict instead of escaping as a traceback. The head SHA is
    not: resolve_pr_range compares it with the merge base to detect a
    collapsed range, so its read degrades on a CalledProcessError only. Any
    other failure there leaves the SHA unread, and the echoed ref name would
    then read a collapsed range as a real one, so such a failure (git
    failing to run at all, OSError, say) raises PrRangeError instead, the
    refusal every resolve_pr_range caller already catches (exit 2 in the
    strict gates, D15's fail-open NOTE): never a fallback to the ref name
    and never a traceback. empty_pr_range_message runs this a second time,
    outside that handler, once the changed set is already empty; there the
    head SHA is diagnostic only, so it catches the PrRangeError and degrades
    the SHA to a placeholder instead."""
    try:
        head_sha = git("rev-parse", "--verify", f"{head}^{{commit}}")
    except subprocess.CalledProcessError:
        head_sha = head
    except Exception as exc:  # noqa: BLE001 - any other failure leaves the head SHA unread
        raise PrRangeError(
            f"CANNOT-EVALUATE: git rev-parse --verify {head}^{{commit}} failed "
            f"({exc.__class__.__name__}: {exc}); without the head SHA a "
            f"collapsed range cannot be told from a real one, so nothing was "
            f"evaluated. Fix the git installation or repository state and "
            f"re-run."
        ) from exc
    try:
        toplevel = git("rev-parse", "--show-toplevel")
    except (subprocess.CalledProcessError, OSError, UnicodeDecodeError):
        toplevel = "(no work tree)"
    return head_sha, toplevel


def empty_pr_range_message(merge_base: str, head: str) -> str:
    """The CANNOT-EVALUATE message for a resolvable base..head whose changed
    set is empty. A named range that selects nothing is indistinguishable from a
    gate run against the wrong repository (in the earlier repository, a main clone
    whose HEAD was the branch point while the change lived in a worktree printed a
    false clean), so the delta gates refuse it instead of reporting a clean pass.

    The callers run this outside their resolve_pr_range handler, after the
    range is already found empty, so the head SHA and top level here are
    diagnostic only: a head-SHA read that fails this second time (the
    PrRangeError pr_range_resolution raises) degrades to a placeholder, and
    the top level degrades as pr_range_resolution's own read does, so the
    refusal is still composed and never escapes as a traceback."""
    try:
        head_sha, toplevel = pr_range_resolution(head)
    except PrRangeError:
        head_sha = "(head SHA unread)"
        try:
            toplevel = git("rev-parse", "--show-toplevel")
        except (subprocess.CalledProcessError, OSError, UnicodeDecodeError):
            toplevel = "(no work tree)"
    return (
        f"CANNOT-EVALUATE: refs were named but no files changed in the range "
        f"(repo={toplevel} base={merge_base} head={head} -> {head_sha}); "
        f"nothing was evaluated. If the change lives in a worktree, run from "
        f"that worktree, or pass a base..head range that selects the change."
    )


def resolve_pr_range(base: str | None, head: str = "HEAD") -> tuple[str, str]:
    """Resolve the ``(merge_base, head)`` pair a PR-delta check diffs across.

    ``base`` is the check's optional positional base ref; when empty it
    falls back to ``origin/$GITHUB_BASE_REF`` (the GitHub Actions PR base).
    Raises :class:`PrRangeError` when neither is available, when
    ``git merge-base`` fails (typically a shallow checkout in CI), cannot
    run at all (OSError) or prints a merge base the locale codec cannot
    decode (UnicodeDecodeError), when base and head have more than one
    merge base, or when base and head resolve to the same commit: a
    collapsed range evaluates nothing, and the main-clone-vs-worktree
    misrun it signals must surface as a refusal, never as a clean pass.

    A criss-cross history gives base and head more than one merge base, and
    ``git merge-base`` without --all prints only one of them, so a gate
    diffing against that one alone judges a change the others would show
    differently. Every caller diffs against a single merge base, so the
    merge bases are read with --all and more than one refuses, as does a
    run that prints none; D12, whose floor comparison can be made against
    each merge base in turn, reads them itself.
    """
    if not base:
        github_base = os.environ.get("GITHUB_BASE_REF")
        if not github_base:
            raise PrRangeError(
                "ERROR: base ref not provided and GITHUB_BASE_REF is unset. "
                "Pass a base ref as the first positional argument when running "
                "locally (e.g. origin/main)."
            )
        base = f"origin/{github_base}"

    try:
        merge_bases = git("merge-base", "--all", base, head).split()
    except subprocess.CalledProcessError as exc:
        raise PrRangeError(
            f"ERROR: could not determine merge-base of {base}..{head}: {exc}. "
            f"In GitHub Actions, ensure that actions/checkout uses fetch-depth: 0."
        ) from exc
    except (OSError, UnicodeDecodeError) as exc:
        # git not running at all, or a merge base that cannot be decoded,
        # leaves the range unresolved: the same refusal every caller already
        # catches, never a traceback.
        raise PrRangeError(
            f"CANNOT-EVALUATE: git merge-base --all {base} {head} failed "
            f"({exc.__class__.__name__}: {exc}); the range is undetermined, so "
            f"nothing was evaluated. Fix the git installation or repository "
            f"state and re-run."
        ) from exc
    if not merge_bases:
        raise PrRangeError(
            f"CANNOT-EVALUATE: git merge-base --all {base} {head} printed no "
            f"merge base; the range is undetermined, so nothing was evaluated. "
            f"Fix the git installation or repository state and re-run."
        )
    if len(merge_bases) > 1:
        raise PrRangeError(
            f"CANNOT-EVALUATE: {base} and {head} have {len(merge_bases)} merge "
            f"bases ({', '.join(merge_bases)}), a criss-cross history; this "
            f"gate diffs the head against one merge base, and any one of them "
            f"alone can hide the change against another, so nothing was "
            f"evaluated. Merge {base} into the branch (its tip is then the only "
            f"merge base), or rebase the branch onto {base}, and re-run."
        )
    merge_base = merge_bases[0]
    head_sha, toplevel = pr_range_resolution(head)
    if merge_base == head_sha:
        raise PrRangeError(
            f"CANNOT-EVALUATE: base {base} and head {head} resolve to the same "
            f"commit (repo={toplevel} base={merge_base} head={head_sha}); the "
            f"named range is empty, so nothing was evaluated. If the change "
            f"lives in a worktree, run from that worktree, or pass a "
            f"base..head range that selects the change."
        )
    return merge_base, head


def _existing_realpath(path: bytes) -> bytes | None:
    """realpath of ``path`` where it exists as spelled, else None. Python's
    realpath tidies a trailing slash on a file and a path through a missing
    component (``missing/..``), and realpath(1) builds differ on a file
    followed by ``/.`` or ``/..``, so here the kernel must resolve the
    spelling first, as the existing_realpath of
    .claude/skills/corpus-management/tools/git-hooks/pre-push requires with test -e."""
    try:
        os.stat(path)
    except OSError:
        return None
    return os.path.realpath(path)


# Bounds on the walk of the worktrees and reftable trees: an entry
# deeper than this many levels below the walk's top, or more entries
# than this in one walk, refuses. git 2.53 kept a linked worktree's
# files at most a few levels below worktrees/<id> (refs/bisect/<name>,
# logs/HEAD, reftable/<table>), each worktree a few dozen entries,
# and a reftable directory a few tables between compactions.
# .claude/skills/corpus-management/tools/git-hooks/pre-push keeps the same numbers.
_LINK_WALK_MAX_DEPTH = 32
_LINK_WALK_MAX_ENTRIES = 20000

# Looks at one reftable's tables.list while it changes between a
# look's read and the read after a table it names is found absent;
# .claude/skills/corpus-management/tools/git-hooks/pre-push keeps the same number (reftable_looks).
_REFTABLE_LOOKS = 10

# The most bytes of one tables.list either check reads (in the earlier
# repository, a symbolic link to /dev/zero made the read unbounded): git 2.53
# writes one line of a few dozen bytes per table, so 1 MiB is some twenty
# thousand tables. .claude/skills/corpus-management/tools/git-hooks/pre-push keeps the same number.
_TABLES_LIST_MAX_BYTES = 1 << 20

# The text of a symbolic link git 2.53 writes itself in a files repository
# with the deprecated core.preferSymlinkRefs: a linked worktree's HEAD, a
# per-worktree symbolic ref under worktrees/<id>/refs, or a symbolic ref at
# any depth under the common refs (refs/remotes/origin/HEAD from git clone,
# or any git symbolic-ref), naming a ref. git reads a link whose text starts
# refs/ and is a valid ref name as that name and never follows it, so git
# check-ref-format decides (a character class the earlier repository used
# refused refs/heads/rel@2026, refs/heads/café, refs/notes/n@1 and a
# worktree HEAD naming refs/heads/w@t), with no ".." in the text. A git that
# fails to run refuses. .claude/skills/corpus-management/tools/git-hooks/pre-push's
# symref_link_text asks git the same.
def _symref_link_text(text: bytes) -> bool:
    # The ".." test is redundant with git check-ref-format, which refuses ".." anywhere
    # (git 2.53; removing it changes no verdict); kept so the rule reads here.
    if not text.startswith(b"refs/") or b".." in text:
        return False
    try:
        return subprocess.run(["git", "check-ref-format", text], stdin=subprocess.DEVNULL,
                              capture_output=True).returncode == 0
    except OSError:
        return False


# A refusal message for an entry found absent, unexaminable or unreadable
# part-way through a walk, which the worktrees race rule (_worktrees_refusal)
# looks at a second time; any other caller refuses it as it would any
# message. A symbolic link, an entry that is not a regular file where
# only one may be, a bad tables.list line and the walk's bounds are never
# unsettled.
class _Unsettled(str):
    pass

# The refs git 2.53 keeps directly in a git directory under a fixed name
# (its root refs and pseudorefs), each of which, as a symbolic link to
# another repository's ref file or to a file holding an object name, gave
# git rev-parse that repository's commit (HEAD so linked failed closed).
# .claude/skills/corpus-management/tools/git-hooks/pre-push lists the same names.
_TOP_LEVEL_REFS = (b"HEAD", b"ORIG_HEAD", b"FETCH_HEAD", b"MERGE_HEAD", b"CHERRY_PICK_HEAD",
                   b"REVERT_HEAD", b"BISECT_HEAD", b"REBASE_HEAD", b"AUTO_MERGE",
                   b"BISECT_EXPECTED_REV", b"NOTES_MERGE_PARTIAL", b"NOTES_MERGE_REF",
                   b"MERGE_AUTOSTASH")

# The fixed names git 2.53 writes as a symbolic link itself, in the common
# directory and in worktrees/<id>, with core.preferSymlinkRefs: HEAD, and
# NOTES_MERGE_REF while a git notes merge is unfinished. Merge, cherry-pick,
# revert, rebase (--autostash too), bisect, fetch and stash wrote no other
# link there. .claude/skills/corpus-management/tools/git-hooks/pre-push admits the same names.
_SYMREF_TOP_LEVEL = (b"HEAD", b"NOTES_MERGE_REF")

# Top-level entries in the common directory named as the first component of
# a ref the PR gates use (origin/<target>): git rev-parse reads
# <git-dir>/origin/main before refs/remotes/origin/main, so a directory
# origin holding a file main, or a symbolic link origin, gave git another
# commit for origin/main with only an ambiguity warning. Any entry there
# refuses. .claude/skills/corpus-management/tools/git-hooks/pre-push refuses the same names.
_REF_PREFIX_ENTRIES = (b"origin",)


def _git_symref_link(top: bytes, path: bytes, symrefs: str) -> bool:
    """Whether the symbolic link ``path`` below ``top`` is one git writes as
    a symbolic ref: with ``symrefs`` "worktrees" (``top`` is the worktrees
    directory) at worktrees/<id>/HEAD (or NOTES_MERGE_REF, _SYMREF_TOP_LEVEL)
    or under worktrees/<id>/refs, with "refs" (``top`` is the common refs
    directory) anywhere below it, with text that is a plain ref name under
    refs/ (_SYMREF_LINK_TEXT, no ".." in it; _symref_link_text). Raises
    OSError where the link cannot be read."""
    parts = os.path.relpath(path, top).split(b"/")
    if symrefs != "refs" and not ((len(parts) == 2 and parts[1] in _SYMREF_TOP_LEVEL)
                                  or (len(parts) > 2 and parts[1] == b"refs")):
        return False
    return _symref_link_text(os.readlink(path))


def _link_refusal(top: bytes, where: str, repo_root: Path, *, symrefs: str | None = None) -> str | None:
    """A refusal message when ``top`` (in ``where``), or anything below it to
    any depth, is a symbolic link, else None. The walk never follows a link:
    each entry a listing finds is examined with lstat.

    Refused, naming the path: ``top`` as a symbolic link (a broken one too),
    or as something other than a directory; an entry at any depth below it
    that is a symbolic link, except, with ``symrefs`` "worktrees" (``top``
    is the common directory's worktrees directory) or "refs" (its refs
    directory), one git 2.53 writes itself in a files repository with
    core.preferSymlinkRefs (_git_symref_link); a listing, lstat or readlink
    failing other than by the path's absence; and an entry deeper than
    _LINK_WALK_MAX_DEPTH levels below ``top`` or more than
    _LINK_WALK_MAX_ENTRIES entries. Not refused: ``top`` absent, and an
    entry that a listing found but that is gone when examined, or a
    directory gone when listed, as during git worktree remove, which deletes
    worktrees/<id> and then an empty worktrees (in the earlier repository,
    pre-push refused a third of runs during one). A hard link or bind mount
    below ``top`` is not a symbolic link and is not refused, nor is a
    directory replaced by a symbolic link between its lstat and its listing."""
    tail = (f"; git reads refs and each linked worktree's HEAD through it, wherever it leads, "
            f"so to read this script's repository {repo_root}'s own keep "
            f"{os.fsdecode(top)!r} free of symbolic links; .claude/skills/corpus-management/tools/git-hooks/pre-push refuses "
            f"the same layout")
    try:
        mode = os.lstat(top).st_mode
    except FileNotFoundError:
        return None
    except OSError as exc:
        return f"could not examine {os.fsdecode(top)!r} in {where}: {exc}" + tail
    if _stat.S_ISLNK(mode):
        return f"{os.fsdecode(top)!r} in {where} is a symbolic link" + tail
    if not _stat.S_ISDIR(mode):
        return f"{os.fsdecode(top)!r} in {where} is not a directory" + tail
    count = 0

    def walk(start: bytes, start_depth: int) -> str | None:
        nonlocal count
        pending = [(start, start_depth)]
        while pending:
            directory, depth = pending.pop()
            try:
                with os.scandir(directory) as listing:
                    names = sorted(entry.name for entry in listing)
            except FileNotFoundError:
                continue
            except OSError as exc:
                return _Unsettled(f"could not list {os.fsdecode(directory)!r} in {where}: {exc}" + tail)
            for name in names:
                path = os.path.join(directory, name)
                try:
                    mode = os.lstat(path).st_mode
                    count += 1
                    if count > _LINK_WALK_MAX_ENTRIES or depth + 1 > _LINK_WALK_MAX_DEPTH:
                        return (f"{os.fsdecode(top)!r} in {where} holds more than "
                                f"{_LINK_WALK_MAX_ENTRIES} entries or an entry deeper than "
                                f"{_LINK_WALK_MAX_DEPTH} levels ({os.fsdecode(path)!r}), so it "
                                f"cannot be confirmed free of symbolic links"
                                + ("; if loose refs fill it, git pack-refs --all packs them into "
                                   "packed-refs" if symrefs == "refs" else "") + tail)
                    if _stat.S_ISLNK(mode) and not (symrefs and _git_symref_link(top, path, symrefs)):
                        return f"{os.fsdecode(path)!r} in {where} is a symbolic link" + tail
                except FileNotFoundError:
                    continue
                except OSError as exc:
                    return _Unsettled(f"could not examine {os.fsdecode(path)!r} in {where}: {exc}"
                                      + tail)
                if not _stat.S_ISDIR(mode):
                    continue
                if symrefs == "worktrees" and directory == top:
                    # Each worktrees/<id> is walked whole under the race
                    # rule; a second look recounts it.
                    before = count
                    refusal = walk(path, depth + 1)
                    if isinstance(refusal, _Unsettled):
                        count = before
                        refusal = _second_look(path, where,
                                               lambda path=path, depth=depth: walk(path, depth + 1))
                    if refusal:
                        return refusal
                else:
                    pending.append((path, depth + 1))
        return None

    return walk(top, 0)


def _second_look(worktree: bytes, where: str, look) -> str | None:
    """The worktrees race rule: ``look`` gave an _Unsettled message for the
    linked worktree git directory ``worktree`` (worktrees/<id> in the common
    directory), as it can while git worktree remove deletes it or git
    worktree add writes it. It is examined again with lstat: gone, it is
    skipped (git reads nothing there); still present, ``look`` runs once
    more and its message, if any, refuses. An lstat failing other than by
    absence refuses as unsettled, as in pre-push (in the earlier repository
    it was a plain refusal here).
    .claude/skills/corpus-management/tools/git-hooks/pre-push applies the same rule (second_look)."""
    try:
        os.lstat(worktree)
    except FileNotFoundError:
        return None
    except OSError as exc:
        return _Unsettled(f"could not examine {os.fsdecode(worktree)!r} in {where} a second time: "
                          f"{exc}")
    return look()


class _NotRegularFile(OSError):
    pass


def _read_tables_list(path: bytes) -> bytes | None:
    """The bytes of the tables.list ``path``, or None where it holds more
    than _TABLES_LIST_MAX_BYTES. It is opened without following a symbolic
    link and without blocking, and the open descriptor must be a regular
    file: in the earlier repository a FIFO swapped in hung the read, and a
    symbolic link to /dev/zero made it unbounded. Raises _NotRegularFile
    where it is a symbolic link or anything else but a regular file, and
    OSError (FileNotFoundError where absent) where it cannot be opened or
    read. pre-push's tables_reader reads it the same way."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise _NotRegularFile(exc.errno, "it is a symbolic link", path) from exc
        raise
    try:
        if not _stat.S_ISREG(os.fstat(fd).st_mode):
            raise _NotRegularFile(errno.EINVAL, "it is not a regular file", path)
        chunks, size = [], 0
        while size <= _TABLES_LIST_MAX_BYTES:
            chunk = os.read(fd, _TABLES_LIST_MAX_BYTES + 1 - size)
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
    finally:
        os.close(fd)
    return None if size > _TABLES_LIST_MAX_BYTES else b"".join(chunks)


def _reftable_refusal(reftable: bytes, where: str, repo_root: Path) -> str | None:
    """A refusal message when the reftable directory ``reftable`` in ``where``
    can give git refs other than its own files', else None.

    Refused: an entry in it that is a symbolic link, a subdirectory or
    anything else but a regular file, and a non-empty line of its
    tables.list that is not a bare file name (it has a "/" or a NUL, or is
    "." or "..") or does not name a regular file in it. git 2.53 read
    another repository's refs through a tables.list line
    ../../../<other>/.git/reftable/<table> and through symbolic links at
    sub/<table>, and a linked worktree's HEAD through links in its own
    reftable. Refused too: a ``reftable`` that exists but is not a directory
    or is a symbolic link, and any probe or read of it that fails other than
    by its absence, so a failed probe cannot pass a layout it would refuse.
    require_own_git_dir walks for symbolic links first (_link_refusal). Not
    refused: a reftable that is absent or gone when listed or read, or a
    missing table once the reftable itself is gone (git worktree remove
    deleting worktrees/<id> meanwhile), a directory with no tables.list, and
    a table or tables.list that is a hard link to another repository's. As
    pre-push's check_reftable takes them: an entry the listing found that is
    gone when examined, and a tables.list gone when read, are absence; a
    reftable that is not a directory refuses at the first look. A table
    found absent has tables.list read again, and looked at again where it
    changed (compaction), at most _REFTABLE_LOOKS looks. Each table is
    examined with one lstat, and tables.list is read without following a link
    or blocking (_read_tables_list); one over _TABLES_LIST_MAX_BYTES refuses."""
    tail = (f"; git reads refs through tables.list and the tables it names, wherever they "
            f"lead, so to read this script's repository {repo_root}'s own keep only those, as "
            f"regular files, in {os.fsdecode(reftable)!r}; .claude/skills/corpus-management/tools/git-hooks/pre-push refuses "
            f"the same layout")
    try:
        mode = os.lstat(reftable).st_mode
    except FileNotFoundError:
        return None
    except OSError as exc:
        return _Unsettled(f"could not examine the reftable {os.fsdecode(reftable)!r} in {where}: "
                          f"{exc}" + tail)
    if _stat.S_ISLNK(mode):
        return f"the reftable {os.fsdecode(reftable)!r} in {where} is a symbolic link" + tail
    if not _stat.S_ISDIR(mode):
        return f"the reftable {os.fsdecode(reftable)!r} in {where} is not a directory" + tail
    try:
        odd = []
        with os.scandir(reftable) as entries:
            for entry in entries:
                if entry.is_file(follow_symlinks=False):
                    continue
                try:
                    os.lstat(entry.path)
                except FileNotFoundError:
                    # Gone since the listing found it, as pre-push takes it.
                    continue
                odd.append((entry.path, entry.is_symlink()))
        odd.sort()
        if odd:
            path, link = odd[0]
            return (f"the reftable entry {os.fsdecode(path)!r} in {where} is "
                    f"{'a symbolic link' if link else 'not a regular file'}" + tail)
    except FileNotFoundError:
        return None
    except OSError as exc:
        return _Unsettled(f"could not examine the reftable {os.fsdecode(reftable)!r} in {where}: "
                          f"{exc}" + tail)
    tables_list = os.path.join(reftable, b"tables.list")
    # A table found absent has tables.list read again: git's compaction
    # writes a new tables.list and then deletes the tables it replaced, so
    # where its bytes changed since this look's read, look again, at most
    # _REFTABLE_LOOKS looks in all; unchanged, the absent table is unsettled.
    # A state that lasts reads the same each time and never passes; a
    # tables.list that changes at every look refuses at the bound. pre-push's
    # check_reftable has the same rule.
    for _look in range(_REFTABLE_LOOKS):
        try:
            # Opened, not lstat then os.path.isfile, which in the earlier repository
            # took a reftable it could list but not search for one with no
            # tables.list and passed it; pre-push refuses it as unsettled. The
            # listing found it a regular file, so anything else here is a swap
            # since, unsettled, as in pre-push (the earlier repository passed it).
            data = _read_tables_list(tables_list)
        except FileNotFoundError:
            return None
        except _NotRegularFile:
            return _Unsettled(f"{os.fsdecode(tables_list)!r} in {where} is not a regular file"
                              + tail)
        except OSError as exc:
            return _Unsettled(f"could not examine the reftable {os.fsdecode(reftable)!r} in "
                              f"{where}: {exc}" + tail)
        if data is None:
            return (f"{os.fsdecode(tables_list)!r} in {where} holds more than "
                    f"{_TABLES_LIST_MAX_BYTES} bytes, so the tables it names cannot be confirmed"
                    + tail)
        missing = None
        for name in (name for name in data.split(b"\n") if name):
            if b"/" in name or b"\0" in name or name in (b".", b".."):
                return (f"{os.fsdecode(tables_list)!r} in {where} names {os.fsdecode(name)!r}, "
                        f"not a bare file name" + tail)
            table = os.path.join(reftable, name)
            # One lstat decides: in the earlier repository, os.path.islink and
            # then os.path.isfile, which follows a link, passed a link to
            # another repository's table made between the two.
            absent = False
            try:
                if _stat.S_ISREG(os.lstat(table).st_mode):
                    continue
            except FileNotFoundError:
                absent = True
            except OSError:
                pass
            try:
                os.lstat(reftable)
            except FileNotFoundError:
                return None
            except OSError:
                absent = False
            # A table that is absent (not a link or other entry) is
            # unsettled: git worktree remove deletes it before its
            # tables.list and directory. One that cannot be examined, or in
            # a reftable that cannot be, refuses at the first look, as in
            # pre-push; in the earlier repository os.path.lexists took it,
            # and a reftable that could not be examined, for absence.
            message = (f"{os.fsdecode(tables_list)!r} in {where} names "
                       f"{os.fsdecode(name)!r}, not a regular file in that directory" + tail)
            if not absent:
                return message
            missing = _Unsettled(message)
            break
        if missing is None:
            return None
        try:
            again = _read_tables_list(tables_list)
        except OSError:
            again = None
        if again == data:
            return missing
    return _Unsettled(f"{os.fsdecode(tables_list)!r} in {where} changed at each of "
                      f"{_REFTABLE_LOOKS} looks, so the tables it names cannot be confirmed" + tail)


# git's repository-local variables (git rev-parse --local-env-vars) that move
# the common directory, the object store or the history git reads, and that
# git 2.53 exported to no pre-push or commit hook, so any value refuses.
# .claude/skills/corpus-management/tools/git-hooks/pre-push refuses the same names.
_GIT_REDIRECT_VARIABLES = ("GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                           "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_GRAFT_FILE",
                           "GIT_SHALLOW_FILE")


def require_own_git_dir(repo_root: Path, *, from_cwd: bool = False) -> str | None:
    """A refusal message when git, under the inherited environment, reads a
    repository other than ``repo_root``'s own, else None.

    In the earlier repository, a gate that checks the work tree top level
    against ``repo_root`` still printed a clean verdict over another
    repository's history wherever that top level came out as ``repo_root``
    while GIT_DIR named the other repository: GIT_DIR alone (git then takes
    the current directory, or ``-C repo_root``, as the top level), GIT_DIR
    plus GIT_WORK_TREE naming ``repo_root``, a GIT_DIR whose own
    core.worktree names it, and the GIT_DIR git exports to the hooks of a
    linked worktree, which reached the main checkout's copy of a gate run
    there. This compares ``git rev-parse --absolute-git-dir`` read the way
    the gate runs git (``-C repo_root``, or the current directory with
    ``from_cwd``, as D5 and tension-scan run it) with the value ``repo_root``
    gives with GIT_DIR and GIT_WORK_TREE removed, the comparison
    .claude/skills/corpus-management/tools/git-hooks/pre-push makes. Both are
    canonicalized with realpath and compared as bytes, so no path needs to
    decode. Either read failing to run or exiting non-zero is a refusal too:
    the repository cannot be confirmed. So is either read printing anything
    but an absolute path, checked before realpath, which resolves a relative
    one against the current directory: git rev-parse echoes an option it does
    not know and exits 0, so a git without --absolute-git-dir would print the
    flag itself for both reads, and in the earlier repository a shim git
    doing that made the two compare equal. Last, ``repo_root`` must be a work
    tree registered with the git directory git reads, the check
    .claude/skills/corpus-management/tools/git-hooks/pre-push makes, ported
    here: a .git in ``repo_root`` that is a symbolic link refuses, and so do
    objects or refs in the common directory (``git rev-parse
    --path-format=absolute --git-common-dir``, read the way the gate runs
    git, and absolute) that are symbolic links; a .git directory must be that
    git directory and its own common directory; a .git file must be the one
    that git directory's gitdir file names, with the git directory in its
    common directory's worktrees directory (a linked worktree) or, where the
    git directory has no gitdir file and is not its parent's .git (a separate
    git directory, as a submodule's is), its own config file must give a
    core.worktree that resolves to ``repo_root`` and it must be its own
    common directory, so a separate git directory that sets no core.worktree,
    as git init or git clone --separate-git-dir leaves one, refuses with that
    fix. In the earlier repository, a main-tree alias whose .git file names
    another checkout's git directory gave both reads that directory while git
    took the alias as the top level, so it passed the comparison above and
    the gates' top-level check; so did an alias whose .git directory, or the
    git directory its .git file names, has a commondir file naming another
    checkout's git directory, or objects and refs that are symbolic links
    into it, since git then reports the alias's own git directory but reads
    that checkout's objects and refs. Objects, refs or reftable that are
    symbolic links refuse wherever they point, so a repository whose own
    objects directory was moved and linked back (a relocated objects
    directory) and a git-new-workdir checkout, which links another checkout's
    objects, refs and hooks, refuse too, and the message names both; reftable
    is checked because a reftable repository keeps its refs there, not in
    refs. A reftable that is a directory, in the common directory and, for a
    linked worktree, in the git directory git reads (where git 2.53 keeps
    that worktree's HEAD and other per-worktree refs), refuses too unless
    every entry in it is a regular file, not a symbolic link or subdirectory,
    and every non-empty line of its tables.list is a bare file name naming
    one of those files (_reftable_refusal), naming the path: a reftable clone
    whose tables.list and tables were linked to another reftable repository's
    read that repository's refs and HEAD, as did a regular tables.list naming
    ../../../<other>/.git/reftable/<table> or sub/<table> with sub/<table> a
    symbolic link, and a linked worktree whose own reftable entries were
    linked to another repository's had that repository's HEAD, and each
    passed here and in pre-push in the earlier repository. That linked
    worktree's reftable as a symbolic link refused as an unregistered layout;
    the walk below now refuses it, and the common reftable as one, first,
    naming the path. Every other linked worktree's reftable
    (worktrees/<id>/reftable in the common directory) is checked the same way
    and refuses as a symbolic link too, since git log --all, as
    lint-todo-staleness.py runs it, reads each worktree's HEAD, and git
    rev-parse worktrees/<id>/HEAD from the main checkout gave another
    repository's HEAD through such links while this and pre-push passed in
    the earlier repository; a worktrees directory that exists but cannot be
    listed refuses. A reftable path that exists but is not a directory, or
    that cannot be examined, refuses: only its absence passes. The common
    directory's worktrees directory (worktrees itself, each worktrees/<id>
    and everything in each, to any depth) and its reftable directory are
    walked without following links (_link_refusal), and a symbolic link
    anywhere in them refuses, naming the path, as does either top existing as
    something other than a directory, a listing or lstat failing other than
    by absence, or the walk passing _LINK_WALK_MAX_DEPTH levels or
    _LINK_WALK_MAX_ENTRIES entries. git 2.53 read another repository's
    worktree HEAD and refs, from git rev-parse and git log --all, through
    worktrees as a symbolic link to that repository's worktrees directory,
    through worktrees/<id> as a symbolic link to its worktree git directory
    (reftable and files repositories), and through a files repository's
    worktrees/<id>/HEAD as a symbolic link to its detached HEAD, and this and
    pre-push passed each in the earlier repository. The one symbolic link git
    2.53 was found to write there passes: a files repository with the
    deprecated core.preferSymlinkRefs makes a linked worktree's HEAD, and a
    per-worktree symbolic ref under worktrees/<id>/refs, a link whose text is
    the ref it names (refs/heads/<branch>), which git reads as that name and
    does not follow; with that setting off, and in a reftable repository
    either way, worktree add (with --detach, -b, --lock, --orphan and
    --relative-paths), checkout, commit, bisect, lock, unlock, move, repair,
    prune, remove, pack-refs, gc, maintenance and reftable auto-compaction
    made no symbolic link in either tree. An entry or directory gone when
    examined (git worktree remove deleting worktrees/<id> meanwhile) is
    absence, as a missing worktrees directory is; in the earlier repository
    pre-push refused a third of runs during one. The common directory's refs
    directory is walked the same way, to any depth, in a files or a reftable
    repository, with the same bounds and absence rules, and a packed-refs
    there that is a symbolic link refuses, naming the path (refs itself as a
    symbolic link is not walked and refuses as an unregistered layout, as
    above). A worktrees/<id>/HEAD link with the permitted text
    refs/heads/foreign, while refs/heads/foreign was a symbolic link to
    another repository's ref file, gave git that repository's ref as the
    worktree's HEAD, and this and pre-push passed in the earlier repository.
    git 2.53 with core.preferSymlinkRefs writes a symbolic ref anywhere under
    refs (refs/remotes/origin/HEAD from git clone, any git symbolic-ref, at
    any depth) as a link whose text is the ref it names, and pack-refs and gc
    leave it; such a link passes there, as under worktrees/<id>/refs. More
    than _LINK_WALK_MAX_ENTRIES loose refs and directories under refs refuse;
    git pack-refs --all brings them under, and the refusal says so. Each ref
    git keeps directly in the common directory under a fixed name
    (_TOP_LEVEL_REFS: HEAD, ORIG_HEAD, FETCH_HEAD, MERGE_HEAD,
    CHERRY_PICK_HEAD, REVERT_HEAD, BISECT_HEAD, REBASE_HEAD, AUTO_MERGE,
    BISECT_EXPECTED_REV, NOTES_MERGE_PARTIAL, NOTES_MERGE_REF and
    MERGE_AUTOSTASH) and logs itself are examined with lstat, and a symbolic
    link there refuses, naming the path, as does an lstat failing other than
    by absence: git 2.53 rev-parse gave another repository's commit through
    each of those names but HEAD as a symbolic link to that repository's ref
    file or to a file holding its object name, and another repository's
    reflog (HEAD@{1}, main@{1}) through logs as a link to its logs, and this
    and pre-push passed each in the earlier repository. A regular file, git's
    own symbolic ref form ("ref: refs/heads/<branch>"), passes, and so does
    HEAD as a link whose text is a ref name (_SYMREF_LINK_TEXT), which git
    2.53 writes with core.preferSymlinkRefs and reads as that name; a linked
    worktree's own HEAD, ORIG_HEAD and the like are in worktrees/<id>, walked
    above. NOTES_MERGE_REF, which git 2.53 with core.preferSymlinkRefs leaves
    as such a link (text refs/notes/<n>) while a git notes merge is
    unfinished, passes as HEAD does, in the common directory and at
    worktrees/<id>/NOTES_MERGE_REF (_SYMREF_TOP_LEVEL); merge, cherry-pick,
    revert, rebase (--autostash too), bisect, fetch and stash wrote no other
    link there. An entry in the common directory named origin
    (_REF_PREFIX_ENTRIES), whatever it is, refuses, naming the path: git
    rev-parse origin/main read a file main in a directory origin there, or in
    another repository through a symbolic link origin, before
    refs/remotes/origin/main, warning only that the name was ambiguous, and
    the PR gates take origin/<target> as their base; the gates also resolve
    their base unambiguously (resolve_base_ref). A link git writes passes
    wherever its text is a ref name under refs/ by git check-ref-format
    (_symref_link_text), not only one in the character class the earlier
    repository used, so HEAD naming refs/heads/rel@2026 or refs/heads/café,
    NOTES_MERGE_REF naming refs/notes/n@1 and a worktree HEAD naming
    refs/heads/w@t pass. What the walk of worktrees/<id> or the check of its
    reftable finds absent, unexaminable or unreadable part-way through
    (_Unsettled: a listing or lstat failing other than by absence, a table
    tables.list names that is absent) is looked at a second time
    (_second_look): worktrees/<id> gone, it is skipped; still present, it is
    walked or checked once more and refuses only if that look refuses. git
    worktree add and remove made those states (in the earlier repository,
    pre-push refused 103 of 939 runs, this check 2, during them). A symbolic
    link, a non-regular entry in a reftable, a tables.list line that is not a
    bare name and the walk's bounds refuse at the first look. Paths a .git
    file, a gitdir file or core.worktree spells are compared canonically, as
    pre-push compares them: each must exist as spelled (_existing_realpath),
    so a trailing slash on a file, a path through a missing component and a
    file followed by /. or /.. refuse, here and in pre-push, whichever
    realpath(1) build it runs (uutils realpath 0.10.0 resolves the last two,
    and in the earlier repository pre-push passed them).

    git's repository-local variables (``git rev-parse --local-env-vars``)
    that move what git reads refuse too. GIT_COMMON_DIR, GIT_OBJECT_DIRECTORY,
    GIT_ALTERNATE_OBJECT_DIRECTORIES, GIT_GRAFT_FILE and GIT_SHALLOW_FILE
    (_GIT_REDIRECT_VARIABLES) refuse by name, whatever their value,
    before any read: git 2.53 exported none of them to a pre-push or
    commit hook in any layout tried (a checkout, a subdirectory, a linked
    worktree, a separate git directory, a submodule, git -C, --git-dir,
    --work-tree, -c and --no-replace-objects), so none is a value git
    chose, and in the earlier repository, with GIT_OBJECT_DIRECTORY naming
    another repository's objects, this passed, as pre-push did, while
    git wrote objects there. The three git does export refuse only where
    they point away from ``repo_root``: GIT_DIR (exported to the hooks of a
    linked worktree, a submodule or a separate git directory) through the
    git-directory comparison above; GIT_WORK_TREE (passed on from git
    --work-tree or the caller) where ``git rev-parse --show-toplevel``, read
    the way the gate runs git, is not ``repo_root``; and GIT_INDEX_FILE
    (exported to commit hooks, naming index, index.lock or
    next-index-<pid>.lock in the git directory git runs in) where the index
    ``git rev-parse --path-format=absolute --git-path index`` gives is not
    directly in the git directory git reads. The other seven moved nothing
    git reads when set to values naming another repository (git 2.53):
    GIT_CONFIG affects only git config, which is given --file here;
    GIT_CONFIG_PARAMETERS and GIT_CONFIG_COUNT add runtime configuration, as
    git -c does, and core.worktree is read from the git directory's own
    config file; GIT_NO_REPLACE_OBJECTS and GIT_REPLACE_REF_BASE choose
    replace refs within the repository; GIT_PREFIX names the caller's
    subdirectory; and GIT_IMPLICIT_WORK_TREE=0 changed no read.

    Known residuals, each passing here as it passes pre-push: a common
    directory whose objects, refs and reftable are its own directories but
    that takes another checkout's objects from deeper inside objects (which
    is not walked: a symbolic link there, or a pack), another checkout's
    refs through a loose ref or a packed-refs file that is a hard link,
    through a tables.list or table in reftable that is a hard link to
    another repository's (not refused: st_nlink is not relied on to tell one
    from an ordinary table, in the common directory's reftable or any linked
    worktree's), or through objects/info/alternates; a file anywhere in the
    worktrees or refs directory or a reftable that is a hard link to another
    repository's (st_nlink is not relied on there either); a worktrees
    directory, a worktrees/<id> or anything in one, a refs directory or
    anything in it, or a reftable directory or table, that is a bind mount
    of another repository's; a worktrees, refs or reftable tree changed
    between this walk and git's read (a directory replaced by a symbolic
    link after its lstat is listed through it, or a worktrees/<id> whose
    first look was unsettled changed before the second); the common reftable
    read part-way through a compaction at both its looks, and the linked
    worktree's own at its one look (a table removed meanwhile refuses, fail
    closed, where tables.list reads the same after, or changed at each of
    _REFTABLE_LOOKS looks); and a .git directory that is a bind mount of
    another checkout's, which realpath does not reveal. In the common
    directory, a _TOP_LEVEL_REFS file or logs that is a hard link or bind
    mount of another repository's, a symbolic link at any other name git
    reads as a ref if asked for it by name (git 2.53 rev-parse followed one
    at FOO_HEAD), a file, directory or symbolic link there named like a ref
    or its first component other than origin (git 2.53 rev-parse main read
    <git-dir>/main before refs/heads/main; resolve_base_ref refuses such a
    base in the PR gates, but other callers of git are not covered), and a
    symbolic link below logs (logs/HEAD, logs/refs/...), which is not
    walked, are not examined. A linked checkout whose .git file names a
    second repository's worktrees/<id>, with that directory's gitdir file
    changed to name the checkout's .git, passes here and in pre-push, and
    both then act on the second repository as the checkout's own worktree.
    That state is reachable with git's own commands: git worktree repair and
    git worktree move (git 2.53) each reached the same passing state. Local
    state cannot tell it from a genuine worktree of the second repository
    moved by hand to the checkout's path and fixed with git worktree repair
    (git 2.53), whose .git file and gitdir file have the same form and whose
    worktrees/<id> holds the same files git worktree add made; git keeps no
    record of the path a worktree was added at, and the checkout keeps no
    history, index or config of its own to disagree (its index and HEAD are
    in worktrees/<id>). The only trace is the first repository's stale
    worktrees/<id> listing, still naming the checkout, and it lies in the
    first repository, outside the checkout, where neither check looks; a
    worktree deleted by hand and re-added at the same path from another
    repository leaves the same."""
    redirect = next((name for name in _GIT_REDIRECT_VARIABLES if name in os.environ), None)
    if redirect:
        return (f"{redirect} in the environment moves what git reads (its common directory, "
                f"objects, grafts or shallow file) away from this script's repository "
                f"{repo_root}; unset it and run again")
    here = [] if from_cwd else ["-C", str(repo_root)]
    own_env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}
    try:
        current = subprocess.check_output(["git", *here, "rev-parse", "--absolute-git-dir"],
                                          stdin=subprocess.DEVNULL)
        own = subprocess.check_output(["git", "-C", str(repo_root), "rev-parse", "--absolute-git-dir"],
                                      stdin=subprocess.DEVNULL, env=own_env)
    except (subprocess.CalledProcessError, OSError) as exc:
        return f"could not confirm that git reads this script's repository {repo_root}: {exc}"
    current, own = current.rstrip(b"\n"), own.rstrip(b"\n")
    if not (os.path.isabs(current) and os.path.isabs(own)):
        return (f"could not confirm that git reads this script's repository {repo_root}: "
                f"git rev-parse --absolute-git-dir printed {os.fsdecode(current)!r} and "
                f"{os.fsdecode(own)!r}, not two absolute paths")
    current = os.path.realpath(current)
    own = os.path.realpath(own)
    if current != own:
        return (f"git reads the git directory {os.fsdecode(current)!r}, not this script's "
                f"repository's own {os.fsdecode(own)!r} (GIT_DIR or GIT_WORK_TREE in the "
                f"environment, or a core.worktree, points git at another repository)")
    root = os.path.realpath(os.fsencode(repo_root))
    dot_git = os.path.join(root, b".git")
    registered = False
    try:
        # git passes GIT_WORK_TREE on to hooks and names a file in the git
        # directory it runs in with GIT_INDEX_FILE, so each refuses only
        # where it points away from repo_root.
        if "GIT_WORK_TREE" in os.environ:
            top = subprocess.check_output(["git", *here, "rev-parse", "--show-toplevel"],
                                          stdin=subprocess.DEVNULL).rstrip(b"\n")
            if not (os.path.isabs(top) and _existing_realpath(top) == root):
                return (f"GIT_WORK_TREE in the environment gives git the work tree "
                        f"{os.fsdecode(top)!r}, not this script's repository {repo_root}")
        if "GIT_INDEX_FILE" in os.environ:
            index = subprocess.check_output(
                ["git", *here, "rev-parse", "--path-format=absolute", "--git-path", "index"],
                stdin=subprocess.DEVNULL).rstrip(b"\n")
            if not (os.path.isabs(index) and _existing_realpath(os.path.dirname(index)) == current):
                return (f"GIT_INDEX_FILE in the environment gives git the index "
                        f"{os.fsdecode(index)!r}, not one in the git directory "
                        f"{os.fsdecode(current)!r} it reads; unset it and run again")
        common = subprocess.check_output(
            ["git", *here, "rev-parse", "--path-format=absolute", "--git-common-dir"],
            stdin=subprocess.DEVNULL).rstrip(b"\n")
        if not os.path.isabs(common):
            return (f"could not confirm that git reads this script's repository {repo_root}: "
                    f"git rev-parse --git-common-dir printed {os.fsdecode(common)!r}, not an "
                    f"absolute path")
        common = os.path.realpath(common)
        # A reftable directory of its own still gives git another repository's
        # refs through an entry there that is a symbolic link, a tables.list
        # line that is a path out of it, or a table in a subdirectory. A linked
        # worktree keeps its HEAD and other per-worktree refs in reftable in its
        # own git directory, and git log --all (lint-todo-staleness.py) reads
        # every linked worktree's HEAD, so each worktrees/<id>/reftable is
        # checked too. A symbolic link anywhere in the worktrees directory
        # (worktrees itself, worktrees/<id>, a files repository's
        # worktrees/<id>/HEAD) or the common reftable gave git another
        # repository's worktree refs too, so those trees are walked for any
        # symbolic link first. So is the common refs directory: a permitted
        # worktrees/<id>/HEAD link naming refs/heads/<b>, with refs/heads/<b> a
        # link to another repository's ref file, gave git that ref; a
        # packed-refs link too. refs itself as a link is left to the
        # registration check below, which names the git-new-workdir layout.
        worktrees = os.path.join(common, b"worktrees")
        refs = os.path.join(common, b"refs")
        for top, label, symrefs in (
                (os.path.join(common, b"reftable"), "the common git directory", None),
                (refs, "the common git directory", "refs"),
                (worktrees, "the common git directory", "worktrees")):
            if symrefs == "refs" and os.path.islink(refs):
                continue
            refusal = _link_refusal(top, label, repo_root, symrefs=symrefs)
            if refusal:
                return refusal
        packed = os.path.join(common, b"packed-refs")
        if os.path.islink(packed):
            return (f"{os.fsdecode(packed)!r} in the common git directory is a symbolic link; "
                    f"git reads packed refs through it, wherever it leads, so to read this "
                    f"script's repository {repo_root}'s own keep it a regular file; "
                    f".claude/skills/corpus-management/tools/git-hooks/pre-push refuses the same layout")
        # A symbolic link at ORIG_HEAD, FETCH_HEAD or another fixed-name ref
        # in the common directory gave git rev-parse another repository's
        # commit, and logs as one its reflog. HEAD or NOTES_MERGE_REF as a
        # link whose text is a ref name is git's own (core.preferSymlinkRefs)
        # and passes. An entry named origin, whatever it is, refuses: git
        # reads origin/<b> there before refs/remotes.
        for name in (*_TOP_LEVEL_REFS, b"logs", *_REF_PREFIX_ENTRIES):
            path = os.path.join(common, name)
            try:
                mode = os.lstat(path).st_mode
                if name in _REF_PREFIX_ENTRIES:
                    return (f"{os.fsdecode(path)!r} in the common git directory exists; in a "
                            f"repository that stores refs as files git reads "
                            f"{os.fsdecode(name)}/<branch> there before refs/remotes, wherever "
                            f"it leads (git 2.53 with reftable storage did not, but the entry "
                            f"refuses in either), so to read this script's repository "
                            f"{repo_root}'s own remove it; .claude/skills/corpus-management/tools/git-hooks/pre-push refuses "
                            f"the same layout")
                if not _stat.S_ISLNK(mode):
                    continue
                if name in _SYMREF_TOP_LEVEL and _symref_link_text(os.readlink(path)):
                    continue
            except FileNotFoundError:
                continue
            except OSError as exc:
                return (f"could not examine {os.fsdecode(path)!r} in the common git directory, so "
                        f"this script's repository {repo_root}'s refs cannot be confirmed: {exc}")
            read = "reflogs" if name == b"logs" else "that ref"
            return (f"{os.fsdecode(path)!r} in the common git directory is a symbolic link; git "
                    f"reads {read} through it, wherever it leads, so to read this script's "
                    f"repository {repo_root}'s own keep it a regular "
                    f"{'directory' if name == b'logs' else 'file'}; .claude/skills/corpus-management/tools/git-hooks/pre-push "
                    f"refuses the same layout")
        where = [(common, "the common git directory")]
        if current != common:
            where.append((current, "the linked worktree's git directory"))
        try:
            with os.scandir(worktrees) as entries:
                others = sorted(entry.path for entry in entries)
        except FileNotFoundError:
            others = []
        except OSError as exc:
            return (f"could not list the linked worktrees in {os.fsdecode(worktrees)!r}, whose "
                    f"reftables git log --all reads, so this script's repository {repo_root}'s "
                    f"refs cannot be confirmed: {exc}")
        for git_dir, label in where:
            refusal = _reftable_refusal(os.path.join(git_dir, b"reftable"), label, repo_root)
            # The common reftable gets one more look where the first was
            # unsettled, as each worktrees/<id>'s does: git worktree add -b
            # compacts it, and its tables.list named a table just removed.
            # pre-push settles it. The linked worktree's own reftable gets no
            # second look here, as pre-push checks it once outside settle:
            # within either look a tables.list that changed is read again
            # (_reftable_refusal), and what is still unsettled refuses, fail
            # closed (test_linked_worktree_reftable_looked_at_once).
            if isinstance(refusal, _Unsettled) and git_dir == common:
                refusal = _reftable_refusal(os.path.join(git_dir, b"reftable"), label, repo_root)
            if refusal:
                return refusal
        # Every other linked worktree's reftable, under the worktrees race
        # rule (_second_look).
        for other in others:
            if os.path.realpath(other) == current:
                continue
            label = f"the linked worktree git directory {os.fsdecode(other)!r}"
            refusal = _reftable_refusal(os.path.join(other, b"reftable"), label, repo_root)
            if isinstance(refusal, _Unsettled):
                refusal = _second_look(other, "the common git directory", lambda other=other, label=label:
                                       _reftable_refusal(os.path.join(other, b"reftable"), label,
                                                         repo_root))
            if refusal:
                return refusal
        # git reads objects and refs from the common directory: a commondir file
        # naming another checkout's git directory, or objects or refs there as
        # symbolic links into one, gives git that checkout's while it reports
        # this git directory. A reftable repository keeps its refs in reftable,
        # and a linked worktree its per-worktree refs in its own git directory's.
        if os.path.islink(dot_git) or os.path.islink(os.path.join(current, b"reftable")) or any(
                os.path.islink(os.path.join(common, part)) for part in (b"objects", b"refs", b"reftable")):
            pass
        elif os.path.isdir(dot_git):
            registered = _existing_realpath(dot_git) == current and common == current
        elif os.path.isfile(dot_git) and os.path.isfile(os.path.join(current, b"gitdir")):
            with open(os.path.join(current, b"gitdir"), "rb") as fh:
                linked = _existing_realpath(os.path.join(current, fh.read().rstrip(b"\n")))
            # A linked worktree's git directory sits in its common directory's
            # worktrees directory, where git worktree add makes it.
            registered = (linked is not None and linked == _existing_realpath(dot_git)
                          and os.path.dirname(current)
                          == _existing_realpath(os.path.join(common, b"worktrees")))
        elif os.path.isfile(dot_git) and current != os.path.join(os.path.dirname(current), b".git"):
            # Read from the git directory's own config file only, as pre-push
            # reads it, so -c and GIT_CONFIG_* cannot supply one.
            try:
                worktree = subprocess.check_output(
                    ["git", "config", "--file", os.path.join(current, b"config"), "--get", "core.worktree"],
                    stdin=subprocess.DEVNULL)
            except subprocess.CalledProcessError:
                worktree = b""
            worktree = worktree.rstrip(b"\n")
            if not worktree:
                return (f"git reads the separate git directory {os.fsdecode(current)!r}, which "
                        f"sets no core.worktree, so this script's repository {repo_root} cannot "
                        f"be confirmed as its work tree; in that checkout run: "
                        f"git config core.worktree \"$PWD\"")
            registered = (_existing_realpath(os.path.join(current, worktree)) == root
                          and common == current)
    except (subprocess.CalledProcessError, OSError) as exc:
        return f"could not confirm that git reads this script's repository {repo_root}: {exc}"
    if not registered:
        return (f"this script's repository {repo_root} is not a work tree registered with the "
                f"git directory {os.fsdecode(current)!r} that git reads (a .git symbolic link, "
                f"a .git file naming another checkout's git directory, a git directory taking "
                f"its common directory from another checkout, or objects, refs or reftable "
                f"that are symbolic links, as in a relocated objects directory or a "
                f"git-new-workdir checkout: keep them as directories in the git directory, "
                f"or make the checkout with git worktree add); .claude/skills/corpus-management/tools/git-hooks/pre-push "
                f"refuses the same layout")
    return None


# A base the PR gates accept from their caller: a name with ~<n> and ^<n>
# steps after it; git, not a character class, judges the name (resolve_base_ref).
_BASE_REVISION = re.compile(r"(?P<name>[^~^]*)(?P<steps>(?:[~^][0-9]*)*)")
_HEX_NAME = re.compile(r"[0-9a-fA-F]+")
# The width of a full object name in each object format git 2.53 knows
# (git rev-parse --show-object-format).
_OBJECT_NAME_WIDTH = {b"sha1": 40, b"sha256": 64}


def _base_validation_refusal(base: str, repo_root: Path, call: str, exc: OSError) -> str:
    """resolve_base_ref's refusal when a validation call fails to start
    with an OSError other than git being absent."""
    return (f"git could not be run validating the base {base!r} (git {call}): {exc}; it "
            f"cannot be confirmed to name this script's repository {repo_root}'s own commit")


def _base_validation_failure(base: str, repo_root: Path, results) -> str:
    """resolve_base_ref's refusal when git rev-parse --symbolic-full-name
    exits nonzero and git rev-parse --verify, of the name or of its
    ^{commit} form, does not give git's own answer for a name it does not
    know; ``results`` is ``(call, proc)`` for each call made."""
    detail = "; ".join(
        f"git {call} exited {proc.returncode}, git said: "
        f"{proc.stderr.decode('utf-8', 'replace').strip() or '(nothing)'}"
        for call, proc in results)
    return (f"git failed validating the base {base!r} ({detail}), not git's answer for a "
            f"name it does not know (git rev-parse --verify exiting 1 with no output); it "
            f"cannot be confirmed to name this script's repository {repo_root}'s own commit")


def resolve_base_ref(base: str, repo_root: Path, *, from_cwd: bool = False) -> tuple[str, str | None]:
    """The base a PR gate should hand git, and a refusal message or None.

    git rev-parse origin/main read <git-dir>/origin/main, a file in a
    directory origin or a file through a symbolic link origin, before
    refs/remotes/origin/main, and warned only that the name was ambiguous;
    a single-level name (<git-dir>/main before refs/heads/main) behaved
    the same. So a base that names a ref is resolved here with ``git
    rev-parse --symbolic-full-name`` (core.warnAmbiguousRefs forced on,
    read the way the gate runs git: ``-C repo_root``, or the current
    directory with ``from_cwd``) and handed back fully qualified, any ~<n>
    or ^<n> steps kept; it refuses where git finds the name ambiguous (git
    then prints nothing) or resolves it to anything but a ref under refs/
    (a name found only in the git directory). A full object name and HEAD,
    examined by require_own_git_dir, pass unchanged. A name of hexadecimal
    digits that is not a full object name (an abbreviated object name,
    unique or ambiguous, or a ref named that way) refuses before any ref
    lookup, telling the caller to pass a fully qualified ref or a full
    object name. Any other form (a reflog or range expression, a name
    starting with "-") refuses, and a name git resolves to no ref (a
    describe-style <tag>-<n>-g<hex> name) refuses as above. Where
    rev-parse --symbolic-full-name exits nonzero, the base passes
    unchanged only when ``git rev-parse --verify --quiet --end-of-options
    <name>`` and then ``git rev-parse --verify --quiet --end-of-options
    <name>^{commit}``, each read the same way, both exit exactly 1 with
    empty stdout and empty stderr (git does not know the name), so each
    gate keeps its own handling of a missing base; any other result of any
    of these calls (a negative return code from a signal, 128 or any other
    code, output, or an OSError other than FileNotFoundError or
    PermissionError) refuses, naming the calls and their return codes or
    the error. At the check-ref-format, rev-parse --symbolic-full-name
    and both rev-parse --verify calls, a git that cannot be found or
    executed (FileNotFoundError or PermissionError) passes the base
    unchanged, so the calling gate's own git-failure handling names
    it; any other OSError (EAGAIN, ENOMEM, EMFILE and the like, a
    git that exists but failed to start) refuses, naming the call
    and the error. The gates build their default base fully qualified
    (refs/remotes/origin/<target>), which git reads as that ref and no
    other, and resolve it here as well.

    In the earlier repository, a character class refused ref names git
    creates and resolves (feature@v1, topic#123, a!b, a'b, pct%20, café)
    and an uppercase full object name, so a PR into such a branch was
    refused, from GITHUB_BASE_REF too. Any name but a full object name
    must pass git check-ref-format --allow-onelevel (which refuses "..",
    "@{", ":", "@" alone and the other forms git never takes as a ref
    name) and must not start with "-"; the name is then resolved as above.

    A full object name is hexadecimal digits, in either case, at the width
    of the repository's object format as ``git rev-parse
    --show-object-format`` reports it, read the way the gate runs git (40
    for sha1, 64 for sha256). git 2.53 reads hexadecimal digits at any
    other width as a ref name first: in a sha1 repository a symbolic link
    at <git-dir>/<64 digits> to another repository's ref file gave git
    rev-parse that repository's commit, as did <git-dir>/<40 digits> in a
    sha256 repository, and in the earlier repository this check passed
    both unchanged. Such a name, or any where the object format cannot be
    read, was then a ref name here; it now refuses, as above.

    In the earlier repository, any OSError at check-ref-format or
    rev-parse --symbolic-full-name passed the base unchanged, so a
    transient spawn failure on a validation call let an unvalidated base
    reach the gate's merge-base call while git otherwise ran; only a git
    that cannot be found or executed passes it now, as above.

    In the earlier repository, any nonzero exit of rev-parse
    --symbolic-full-name passed the base unchanged, a git killed by a
    signal (a negative return code) or exiting 128 on an internal error as
    well as a name git does not know, so the unqualified base reached the
    gate's merge-base call; only git's own unknown-name answer at
    rev-parse --verify passes it now, as above. In git 2.53 that answer is
    exit 1 with no output, where a known name and a unique abbreviated
    object name exit 0 printing the object name.

    git 2.53's rev-parse --verify --quiet gives the same answer, exit 1 with
    no output, for an abbreviated object name whose prefix a commit and
    another object share (a four-digit prefix), so in the earlier repository
    this check passed <prefix>~1 unchanged and the gate's merge-base
    call resolved it. Hexadecimal digits that are not a full object name
    now refuse before any ref lookup, and an unknown name must also fail
    rev-parse --verify --quiet <name>^{commit}, where git resolves such a
    prefix to its commit and exits 0, as above."""
    match = _BASE_REVISION.fullmatch(base)
    name = match.group("name") if match else ""
    here = [] if from_cwd else ["-C", str(repo_root)]
    full_object = False
    if _HEX_NAME.fullmatch(name) and len(name) in _OBJECT_NAME_WIDTH.values():
        try:
            proc = subprocess.run(["git", *here, "rev-parse", "--show-object-format"],
                                  stdin=subprocess.DEVNULL, capture_output=True)
            full_object = (proc.returncode == 0
                           and _OBJECT_NAME_WIDTH.get(proc.stdout.rstrip(b"\n")) == len(name))
        except OSError:
            pass
    # Hexadecimal digits that are not a full object name refuse before any
    # ref lookup: git 2.53 reads them as a ref name first and, where the
    # prefix is shared by objects of two types, rev-parse --verify --quiet
    # exits 1 with no output, its unknown-name answer.
    if _HEX_NAME.fullmatch(name) and not full_object:
        return base, (f"the base {base!r} is hexadecimal digits but not a full object name "
                      f"(an abbreviated object name, which git reads as a ref name first and "
                      f"may find ambiguous), so it cannot be confirmed to name this script's "
                      f"repository {repo_root}'s own commit; pass a fully qualified ref, for "
                      f"example refs/remotes/origin/main, or a full object name")
    # The leading "-" test is redundant with git check-ref-format, which takes such a
    # name for an option and exits 129 (git 2.53: "-", "-x", "-main", "--", "--branch",
    # "--normalize", "--print"); kept so no base reaches git as an option.
    valid = bool(name) and not name.startswith("-")
    if valid and name != "HEAD" and not full_object:
        try:
            valid = subprocess.run(["git", "check-ref-format", "--allow-onelevel", name],
                                   stdin=subprocess.DEVNULL, capture_output=True).returncode == 0
        except (FileNotFoundError, PermissionError):
            # git that cannot be found or executed passes the base
            # unchanged, as the docstring says, so the gate's own
            # git-failure handling names it (D13 refuses with exit 2).
            return base, None
        except OSError as exc:
            # Any other OSError (a transient spawn failure) refuses:
            # the base was never validated.
            return base, _base_validation_refusal(base, repo_root, "check-ref-format", exc)
    if not valid:
        return base, (f"the base {base!r} is not a full object name, HEAD or a ref name (each "
                      f"optionally followed by ~<n> or ^<n>), so it cannot be confirmed to name "
                      f"this script's repository {repo_root}'s own commit; pass, for example, "
                      f"refs/remotes/origin/main")
    steps = match.group("steps")
    if name == "HEAD" or full_object:
        return base, None
    try:
        proc = subprocess.run(["git", *here, "-c", "core.warnAmbiguousRefs=true", "rev-parse",
                               "--symbolic-full-name", name],
                              stdin=subprocess.DEVNULL, capture_output=True)
    except (FileNotFoundError, PermissionError):
        return base, None
    except OSError as exc:
        return base, _base_validation_refusal(base, repo_root, "rev-parse --symbolic-full-name",
                                              exc)
    if proc.returncode != 0:
        # Only git's own answer for a name it does not know passes the base
        # unchanged, to the gate's merge-base handling; a signal, an
        # internal error or a name git knows refuses.
        try:
            check = subprocess.run(["git", *here, "rev-parse", "--verify", "--quiet",
                                    "--end-of-options", name],
                                   stdin=subprocess.DEVNULL, capture_output=True)
        except (FileNotFoundError, PermissionError):
            return base, None
        except OSError as exc:
            return base, _base_validation_refusal(base, repo_root, "rev-parse --verify", exc)
        results = (("rev-parse --symbolic-full-name", proc), ("rev-parse --verify", check))
        if check.returncode == 1 and not check.stdout and not check.stderr:
            # An ambiguous object name gives the same answer; peeled to a
            # commit, git picks the commit and exits 0.
            try:
                peeled = subprocess.run(["git", *here, "rev-parse", "--verify", "--quiet",
                                         "--end-of-options", name + "^{commit}"],
                                        stdin=subprocess.DEVNULL, capture_output=True)
            except (FileNotFoundError, PermissionError):
                return base, None
            except OSError as exc:
                return base, _base_validation_refusal(base, repo_root,
                                                      "rev-parse --verify ^{commit}", exc)
            if peeled.returncode == 1 and not peeled.stdout and not peeled.stderr:
                return base, None
            results += (("rev-parse --verify ^{commit}", peeled),)
        return base, _base_validation_failure(base, repo_root, results)
    full = proc.stdout.rstrip(b"\n")
    if not full.startswith(b"refs/") or b"\n" in full:
        return base, (f"git resolves the base {base!r} ambiguously or to "
                      f"{os.fsdecode(full) or 'no ref'!r}, not one ref under refs/ in this "
                      f"script's repository {repo_root} (a file or directory named like it in the "
                      f"git directory, or a branch and a tag of that name, is read first); pass "
                      f"the fully qualified ref, for example refs/remotes/origin/main")
    return os.fsdecode(full) + steps, None


# --- TODO index-format parsing ----------------------------------------------
# .working/TODO.md is an INDEX of ``| <id> | <title> | <tags> |`` rows under ``## Priority
# N`` bands; the per-item detail lives in the PRIVATE sibling's TODO-REFERENCE.md as
# ``### <id> <title>`` blocks. A backlog file may still hold the legacy ``### <id>``
# section shape, which has_todo_index_header tells apart from the index form. These
# helpers parse the index form so every backlog reader shares one tested parser rather
# than re-deriving the grammar.

TODO_ID_RE = re.compile(
    r"^(?:P-\d+(?:\.\d+){1,2}[a-z]?|\d+(?:\.\d+)+(?:\.[a-z]|[a-z])?|TF-\d+)$"
)

# '**Next item number: N.M.**', optionally a '- **...** (note)' list item.
TODO_COUNTER_RE = re.compile(
    r"^\s*-?\s*\*\*Next item number:\s*((?:\d+\.\d+)|TF-\d+)\.\*\*"
)

_TODO_TAG_RE = re.compile(r"`\[[^\]]*\]`")


def parse_todo_index(text: str) -> list[dict]:
    """Parse a new-format .working/TODO.md index into a list of item dicts, in file order.

    Each open item is a table row ``| <id> | <title> | <tags> |`` under a
    ``## Priority N`` band. Returns ``[{"id", "title", "tags" (list of raw
    ``[..]`` code spans), "line"}]``. Rows whose first cell is not a backlog id
    (the ``| ID | Item | Tags |`` header, the ``|---|`` separator, any non-item
    row) are skipped, so the header row cannot be mistaken for an item.
    """
    items: list[dict] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        s = line.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = split_row(line)
        if len(cells) < 3 or is_separator_row(cells):
            continue
        item_id = cells[0].strip()
        if not TODO_ID_RE.match(item_id):
            continue
        tags = _TODO_TAG_RE.findall(cells[2])
        items.append(
            {"id": item_id, "title": cells[1].strip(), "tags": tags, "line": lineno}
        )
    return items


def todo_index_ids(text: str) -> set[str]:
    """The set of live backlog ids declared as index rows in a new-format .working/TODO.md."""
    return {it["id"] for it in parse_todo_index(text)}


def resolve_todo_reference(repo_root: "Path | None" = None) -> "Path | None":
    """The TODO detail file (``TODO-REFERENCE.md``), private-first, or ``None``.

    The per-item DETAIL lives in the private sibling (``TODO-REFERENCE.md`` at
    its root); the public ``.working/TODO.md`` is an index-only roadmap.
    Resolution: the private sibling's copy if present, else the legacy public
    ``<repo>/TODO-REFERENCE.md`` (an adopter or older clone), else ``None``. A
    detail-reading backlog gate routes through this and no-ops on the detail
    when it returns ``None`` (public CI / adopter clone), scanning only the
    public index; a run whose private sibling holds a copy reads that copy.
    """
    root = (repo_root or REPO_ROOT).resolve()
    # scope the private-sibling lookup to THIS root (not the global sibling), so an
    # explicit adopter/test root resolves correctly.
    private = root.parent / _SIBLING_REPO_DIRS["private"]
    if private.is_dir():
        cand = private / "TODO-REFERENCE.md"
        if cand.is_file():
            return cand
    pub = root / "TODO-REFERENCE.md"
    return pub if pub.is_file() else None


def has_todo_index_header(text: str) -> bool:
    """True iff the text contains an index TABLE HEADER row (``| ID | Item | Tags |``).

    This is the reliable signal that a backlog file is in INDEX form (versus the
    legacy ``### <id>`` block form). It is STRICTER than "contains a parseable
    index row": a legacy item whose BODY happens to hold a markdown table with a
    backlog-id-shaped first cell has no such header, so it is correctly classified
    as legacy rather than a half-converted index. Conversely a genuine index whose
    only rows are the header + separator (or malformed) still classifies as index.
    """
    in_fence = False
    for line in text.splitlines():
        if is_fence_line(line):   # the shared predicate, not a private copy of it
            in_fence = not in_fence   # skip fenced example tables
            continue
        if in_fence:
            continue
        s = line.strip()
        # A header row STARTS with a pipe; the TERMINAL pipe is not
        # required (a header missing it is still an index header, and
        # find_malformed_index_rows flags the malformation). Requiring it let a
        # malformed header silently misclassify an index file as legacy, hiding
        # its items with no gate firing (a silent-green escape).
        if not s.startswith("|"):
            continue
        cells = split_row(line)
        if tuple(c.strip() for c in cells[:3]) == ("ID", "Item", "Tags"):
            return True
    return False


class PathContainmentError(ValueError):
    """A supplied path segment cannot be safely joined beneath its base."""

    refusal = True


class _JoinSpellingError(ValueError):
    """Keep the offending segment for join_under's existing diagnostic."""

    def __init__(self, reason: str, segment: object):
        super().__init__(reason)
        self.segment = segment


def check_join_spelling(base: Path, *segments: str, check_length: bool = True) -> None:
    """Check raw relative components before a caller can exempt a path.

    The first pass in join_under precedes base resolution; its second pass uses
    the resolved base for PC_NAME_MAX, preserving the original error order.
    """
    if not segments:
        raise _JoinSpellingError("no segments", "<no segments>")
    for segment in segments:
        if not isinstance(segment, str) or not segment or "\0" in segment or "\\" in segment:
            raise _JoinSpellingError(
                "expected a non-empty relative string without NUL or backslash", segment)
        if Path(segment).is_absolute() or PureWindowsPath(segment).drive:
            raise _JoinSpellingError("absolute or drive-qualified segment", segment)
        if ".." in segment.split("/"):
            raise _JoinSpellingError("parent component", segment)
        if any(part in ("", ".") for part in segment.split("/")):
            raise _JoinSpellingError("empty or dot component", segment)
    if not check_length:
        return
    try:
        name_max = os.pathconf(base, "PC_NAME_MAX")
    except (OSError, ValueError):
        name_max = 255
    if name_max <= 0:
        name_max = 255
    for segment in segments:
        try:
            if any(len(os.fsencode(part)) > name_max for part in segment.split("/")):
                raise _JoinSpellingError("name too long", segment)
        except (TypeError, ValueError) as exc:
            if isinstance(exc, _JoinSpellingError):
                raise
            raise _JoinSpellingError(str(exc), segment) from exc


def join_under(base: Path, *segments: str) -> Path:
    """Check containment and return the lexical join, or refuse.

    Segments must be raw relative strings. Empty strings, empty or dot
    components, NUL bytes, backslashes, Windows drives, absolute paths
    and every parent component are refused with PathContainmentError. Existing
    components are resolved strictly, including symlinks; missing suffixes
    with valid component spellings are allowed beneath the last verified
    component. A dangling link targeting outside the base is refused. Only
    ENOENT or ENOTDIR after a verified prefix is a lookup
    failure. Other resolution errors leave containment unverifiable and
    are refusals: symbolic-link loops, unsearchable directories, single names
    too long for the filesystem, and resolved paths too long to resolve.
    A finite internal link chain that resolves successfully stays usable
    through its original lexical spelling, even if native reads reject it.
    A missing base or a base that is a file is refused. A symlinked base
    establishes its resolved target as the base. Refusal messages name the
    resolved base directory when resolution succeeds; otherwise they name
    the supplied base.
    Resolution proves containment only; the returned path preserves the base
    and relative spelling used by native lookups, including internal symlinks.

    This is a point-in-time containment check, not an atomic file operation.
    It does not prevent later symlink replacement, hard-link aliases, mount
    changes, or unsafe interpretation of the returned path by another API.
    It does not check file contents, ownership, permissions or file type.
    """
    segment = "<no segments>"
    message_base = base
    lookup_failure = False
    try:
        check_join_spelling(base, *segments, check_length=False)
        segment = str(base)
        root = Path(base).resolve(strict=True)
        message_base = root
        if not root.is_dir():
            raise ValueError("base is not a directory")
        check_join_spelling(root, *segments)
        joined = root
        for segment in segments:
            for part in Path(segment).parts:
                joined = joined / part
                try:
                    joined.lstat()
                except FileNotFoundError:
                    # The prefix was verified, and nothing can be reached beyond
                    # a missing component. Preserve the caller's native lookup.
                    return Path(base).joinpath(*segments)
                except NotADirectoryError:
                    lookup_failure = True
                    raise
                resolved = joined.resolve(strict=False)
                if not resolved.is_relative_to(root):
                    raise ValueError("resolves outside the base")
                try:
                    joined = joined.resolve(strict=True)
                except (FileNotFoundError, NotADirectoryError):
                    # The non-strict resolution above proved the dangling target
                    # is inside. Retry only the caller's original lexical lookup.
                    lookup_failure = True
                    raise
        return Path(base).joinpath(*segments)
    except (OSError, RuntimeError, TypeError, ValueError) as exc:
        if isinstance(exc, _JoinSpellingError):
            segment = exc.segment
        if message_base is base:
            try:
                message_base = Path(base).resolve(strict=True)
            except (OSError, RuntimeError, TypeError, ValueError):
                pass
        if isinstance(exc, (OSError, RuntimeError)):
            reason = (exc.strerror or "operating-system lookup failed"
                      if lookup_failure else "cannot verify containment")
        else:
            reason = str(exc)
        if not isinstance(segment, str):
            segment = f"<non-string entry: {type(segment).__name__}>"
        if isinstance(segment, str):
            if Path(segment).is_absolute() or PureWindowsPath(segment).drive:
                segment = "<absolute or drive-qualified path>"
            elif ".." in segment.split("/"):
                segment = "<path with parent component>"
        error = PathContainmentError(
            f"refused path {segment!r} under {str(message_base)!r}: {reason}"
        )
        error.refusal = not lookup_failure
        raise error from exc


def is_containment_refusal(exc: PathContainmentError) -> bool:
    """Return whether containment failed, rather than a verified lookup.

    By convention, call sites rely on join_under to mark verified lookup
    failures; the attribute is writable. An arbitrary OSError cause is
    never sufficient evidence to retry an unchecked lexical path.
    """
    return exc.refusal
