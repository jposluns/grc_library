#!/usr/bin/env python3
"""TODO index<->reference bijection audit (a backlog-integrity gate).

The TODO-rework format splits the public backlog into an INDEX
([`.working/TODO.md`](../TODO.md): one ``| ID | Item | Tags |`` row per open
item, under ``## `` bands, e.g. Priority N) and a DETAIL file
(``TODO-REFERENCE.md``, resolved via the companion folder, since no public copy
ships: one ``### <id> <title>`` block per item, under the same bands). The two
surfaces are joined by the stable id, and the format's whole contract is that
they stay in one-to-one correspondence.

Nothing else enforces that correspondence: in the earlier repository, adding
an index row with no detail block (or the reverse, or drifting a title, band,
or the row order between the two files) was shown to leave the full audit
programme green. This gate closes that gap. It fails, fail-loud, when the
index and the reference are not a bijection with matching id, title, band, and
position order:

  - MISSING: an index-row id with no detail block.
  - EXTRA: a detail-block id with no index row.
  - DUPLICATE: an id appearing twice in either file.
  - TITLE DRIFT: a row and its block disagree on the item title.
  - BAND MISMATCH: a row and its block sit under different ``## `` bands.
  - ORDER MISMATCH: the sequence of the ids present in both files differs
    between the two files.
  - INDEX DETAIL LEAK: a ``### id`` detail-block heading appearing in the
    index file ([`.working/TODO.md`](../TODO.md)) instead of only in the reference file.
  - MALFORMED INDEX ROW: a pipe-starting row inside an index table lacks its
    terminal pipe or exactly three cells, or (a separator row excepted) its
    first cell is not a valid backlog id (a row missing its LEADING pipe is
    documented residue).

Adopter-graceful: if the default lookup finds no companion folder (an adopter
clone), the private pair is skipped, the public pair is checked when the root
``TODO-REFERENCE.md`` is present and is otherwise skipped too (a no-op OK when
nothing fails), and the gate prints a ``DEGRADED:`` line naming the skipped
pair or pairs. The line is built only after every input is classified: the
sibling path is examined first (below), the root ``.working/TODO.md`` is probed
and read, and the root ``TODO-REFERENCE.md`` is examined with ``lstat``. The
public pair is named as skipped only when that ``TODO-REFERENCE.md`` is absent
(``lstat`` reports ENOENT) and ``.working/TODO.md`` is either absent or a
readable regular file that decodes as UTF-8, so a present but broken one of
either is never called skipped. The line is printed before the check runs, so
it also precedes a failure the check reports later (a missing
``.working/TODO.md`` fails with exit 2 after it).
The sibling is absent only when nothing is at the path the default lookup
examines (``lstat`` reports ENOENT): the shared lookup reads anything that is
not a usable directory as no sibling, so the gate examines that path itself and
fails with exit 2 naming it when it holds a regular file, a FIFO, a socket or a
device (named with its kind), a link that does not resolve or that loops, an
entry that cannot be examined (a link to a directory under a directory without
search permission), or a directory the lookup did not find (it changed during
the lookup). The path is examined BEFORE the shared lookup runs, which runs
only when the path is absent or a usable directory, and again after it when it
finds no sibling; an error the lookup raises (Python 3.11's ``Path.is_dir()``
raises PermissionError on EACCES) fails with exit 2 naming the path, never a
traceback. Every link test in the gate uses ``lstat`` and reads an entry it
cannot examine as not a link, so none raises either. When the default lookup
does resolve the sibling but it holds neither private backlog file (the index
``PTODO_INDEX_REL`` or the detail file ``PTODO_REFERENCE_REL``), in the earlier
repository the gate passed with no notice, so a mis-resolved or emptied store
read as checked. The sibling is now classified by what it holds: an empty
directory fails with exit 2 naming it, as likely stray, and says to remove it
or pass ``--private-root``; one holding ``TODO-REFERENCE.md`` but no private
backlog file fails with exit 2 and says to restore the pair; one holding other
content and none of the three backlog files is a private store without a
backlog (the README's transitional fallback store for ``.working/`` records),
so it passes with an ``OK:`` line naming it and saying private parity was not
checked, and the message never advises renaming it (the tools reading that
store would break). That pass rests on the store's records tree ``.working/``,
so the tree is walked first, following links that stay inside the store, and
must be readable throughout: in the earlier repository, an unreadable tree read
as an absent backlog. Only a ``.working`` with no entry at all (``lstat``
reports ENOENT) is absent. Each of these fails with exit 2 naming the path: a
``.working`` that is present but not a directory (a regular file, a FIFO, a
socket, a device), named with its kind; an entry in the tree that is neither a
regular file nor a directory (a FIFO, a socket, a device), as an unexpected
entry kind, never opened, since opening a FIFO would block; a link
(``.working`` itself included) that resolves outside the store root, as an
out-of-store link, not followed, whatever its target is (its destination is
checked before its kind); a link whose target does not exist, or that loops, as
a link that does not resolve; an entry listed and then gone, as an entry that
vanished during the walk; and every other failure as an unreadable records
tree: a directory that cannot be listed (a mode-000 directory, or a link to
one), a link that resolves but cannot be reached (its target lies under a
directory without search permission), a regular file that cannot be opened and
read, and an I/O error. A resolved sibling is the private store, whoever's
checkout it is, so no other signal is consulted (in the earlier repository, the
repository origin was consulted and then dropped as unsound). A recognized
legacy ``PTODO_INDEX_REL`` alone is the accepted pre-split layout: it passes
with an ``OK:`` line saying private parity was not checked. CI and most
adopters have no sibling, so they take the ``DEGRADED:`` path above and never
reach this check.

``--root DIR`` names a fixture repository and ``--private-root DIR`` its
private store. Under ``--root`` the gate never resolves the real companion
folder: the private files come from ``--private-root`` when given and
otherwise from the root itself, as gates 78 and 81 read the private backlog file,
and no ``DEGRADED:`` line is printed. An explicit ``--private-root`` declares
the private input, so a directory holding neither private backlog file fails
with exit 2 naming the path (check-fails-closed-on-unreadable: a declared
resource that is absent is a failure). Otherwise, when ``--root`` names the
private directory and it holds no private pair, or either flag names one
holding a legacy ``### ``-block ``PTODO_INDEX_REL`` alone, an informational
``OK:`` line says private parity was not checked, names the flag and directory,
and says why, as gate 81 says the private backlog file is not present. Those
cases pass: ``--root`` names a fixture repository that the private lookup only
defaults to, and a legacy file is the accepted pre-split layout; a broken or
half-converted pair still fails. A private directory that cannot be listed, or
a candidate file in it that cannot be examined or opened, fails with exit 2 and
names the path: an unreadable store is not one without the pair. Every read of
a backlog file is a whole-file read decoded as strict UTF-8; undecodable bytes
fail with exit 2 naming the path; a file that is absent or not a regular file
is not opened. The check (``run()``) reads each private candidate
(``TODO-REFERENCE.md`` and the two private backlog files) once; it then reads
``.working/TODO.md`` once (not at all when a private candidate failed), and the
root ``TODO-REFERENCE.md`` once only when ``.working/TODO.md`` was read and no
private ``TODO-REFERENCE.md`` supplies the reference. On the default lookup
with no companion folder, ``main()`` also reads ``.working/TODO.md`` once before
the check, to build the ``DEGRADED:`` line (it keeps only whether the read
failed, and examines the root ``TODO-REFERENCE.md`` with ``lstat`` alone), so
there ``.working/TODO.md`` is read twice. The records-tree walk opens each
regular file under ``.working/`` and reads one byte, which is not decoded. A
present ``PTODO_INDEX_REL`` must be positively one of the two forms the gate
knows, an index (``| ID | Item | Tags |`` header) or a legacy file with at
least one ``### <id> <title>`` block; an empty file or one in neither form
fails with exit 2 naming the path and the reason, since the gate cannot tell
what it holds. Every file the gate reads (``.working/TODO.md``,
``TODO-REFERENCE.md`` at the root or in the private store, and the private
backlog files) is absent only when ``lstat`` reports ENOENT; one that is
present but cannot be read, a link that does not resolve, or an entry that is
not a regular file (named with its kind) fails with exit 2 naming the path, and
a present ``.working/TODO.md`` that cannot be read is reported as unreadable,
not missing.
Stdlib-only.
"""
from __future__ import annotations

import errno
import os
import re
import stat
import sys
from pathlib import Path

_TOOLS_DIR = str(Path(__file__).resolve().parent)
if _TOOLS_DIR not in sys.path:
    sys.path.insert(0, _TOOLS_DIR)

import aiqt_bootstrap  # noqa: E402,F401  # single shim: AIQT pack .claude/skills/corpus-management/tools/ on sys.path
from aiqt_corpus import split_row, is_separator_row, is_fence_line  # noqa: E402  # generic core (behaviour-identical to lint_common)
from lint_common import REPO_ROOT, TODO_ID_RE, print_degraded, require_dir, resolve_sibling, has_todo_index_header, strict_kind  # noqa: E402  # grc-config/store, stays local
from lint_common import _SIBLING_REPO_DIRS  # noqa: E402  # the sibling directory names resolve_sibling joins to REPO_ROOT.parent

TODO_REL = ".working/TODO.md"
REFERENCE_REL = "TODO-REFERENCE.md"
INDEX_TABLE_HEADER = ("ID", "Item", "Tags")
PTODO_INDEX_REL = "P-TODO.md"           # private backlog index (in the companion folder)
PTODO_REFERENCE_REL = "P-TODO-REFERENCE.md"  # private backlog detail (in the companion folder)
WORKING_REL = ".working"                # the private store's records tree (transitional fallback)

BAND_RE = re.compile(r"^## (.+?)\s*$")  # any H2 section is a band (Priority N, Time-bounded follow-ups, ...)
REF_HEADING_RE = re.compile(
    r"^### (?P<id>P-\d+(?:\.\d+){1,2}[a-z]?|\d+(?:\.\d+)+(?:\.[a-z]|[a-z])?|TF-\d+)"
    r"\s+(?P<title>.*)$"
)


def _non_fence_lines(text: str):
    """Yield ``(line)`` skipping fenced-code-block INTERIORS, so a ``### id`` or
    ``| id |`` example inside a ``` fence is not mistaken for a real item.
    Fence lines are what the shared ``aiqt_corpus.is_fence_line`` recognizes (a
    marker after at most three spaces of indent, the toggle model gate 66
    certifies), so a marker indented four or more columns is content and
    cannot hide the rows after it from this gate."""
    in_fence = False
    for line in text.splitlines():
        if is_fence_line(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield line


def _norm_title(t: str) -> str:
    """Normalize a title for comparison. A literal pipe in a title is NOT
    supported by the index-row format (the row would over-split); such a title
    is rejected loudly by gate 81 (missing tag) / gate 90 (title drift), so
    reword it rather than escaping the pipe."""
    return t.strip()


def parse_index(text: str) -> list[tuple[str, str, str]]:
    """Ordered ``(id, normalized-title, band)`` for each index row in an index file (.working/TODO.md or ``PTODO_INDEX_REL``)."""
    out: list[tuple[str, str, str]] = []
    band = ""
    for line in _non_fence_lines(text):
        m = BAND_RE.match(line)
        if m:
            band = m.group(1).strip()
            continue
        s = line.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = split_row(line)
        if len(cells) < 3 or is_separator_row(cells):
            continue
        item_id = cells[0].strip()
        if not TODO_ID_RE.match(item_id):
            continue
        out.append((item_id, _norm_title(cells[1]), band))
    return out


def parse_reference(text: str) -> list[tuple[str, str, str]]:
    """Ordered ``(id, normalized-title, band)`` for each ``### id`` block."""
    out: list[tuple[str, str, str]] = []
    band = ""
    for line in _non_fence_lines(text):
        m = BAND_RE.match(line)
        if m:
            band = m.group(1).strip()
            continue
        h = REF_HEADING_RE.match(line)
        if h:
            out.append((h.group("id"), _norm_title(h.group("title")), band))
    return out


def _dups(ids: list[str]) -> list[str]:
    seen: set[str] = set()
    dup: list[str] = []
    for i in ids:
        if i in seen and i not in dup:
            dup.append(i)
        seen.add(i)
    return dup


def find_findings(index: list[tuple[str, str, str]],
                  reference: list[tuple[str, str, str]],
                  index_label: str = TODO_REL,
                  reference_label: str = REFERENCE_REL) -> list[str]:
    findings: list[str] = []
    idx_ids = [r[0] for r in index]
    ref_ids = [r[0] for r in reference]
    idx_map = {r[0]: r for r in index}
    ref_map = {r[0]: r for r in reference}

    for d in _dups(idx_ids):
        findings.append(f"DUPLICATE: id {d} appears more than once in {index_label}")
    for d in _dups(ref_ids):
        findings.append(f"DUPLICATE: id {d} appears more than once in {reference_label}")

    for i in idx_ids:
        if i not in ref_map:
            findings.append(f"MISSING: index row {i} in {index_label} has no detail block in {reference_label}")
    for i in ref_ids:
        if i not in idx_map:
            findings.append(f"EXTRA: detail block {i} in {reference_label} has no index row in {index_label}")

    for i in idx_ids:
        if i in ref_map:
            _, it, ib = idx_map[i]
            _, rt, rb = ref_map[i]
            if it != rt:
                findings.append(
                    f"TITLE DRIFT: {i} title differs: {index_label} has {it!r}, {reference_label} has {rt!r}")
            if ib != rb:
                findings.append(
                    f"BAND MISMATCH: {i} is under {ib!r} in {index_label} but {rb!r} in {reference_label}")

    # order: the shared-id sequence must be identical in both files
    shared_idx = [i for i in idx_ids if i in ref_map]
    shared_ref = [i for i in ref_ids if i in idx_map]
    if shared_idx != shared_ref:
        findings.append(
            f"ORDER MISMATCH: the id order in {index_label} ({', '.join(shared_idx)}) "
            f"differs from {reference_label} ({', '.join(shared_ref)})")
    return findings


INDEX_DETAIL_LEAK_RE = re.compile(
    r"^### (?:P-\d+(?:\.\d+){1,2}[a-z]?|\d+(?:\.\d+)+(?:\.[a-z]|[a-z])?|TF-\d+)\b"
)


def find_index_detail_leaks(todo_text: str) -> list[str]:
    """A ``### <id>`` detail block in the INDEX file (.working/TODO.md) is a format break:
    detail blocks belong only in TODO-REFERENCE.md. Left unflagged, it silently
    flips a downstream format heuristic (audit-backlog-actionability) to the
    legacy branch. Return the offending heading lines."""
    return [ln for ln in _non_fence_lines(todo_text) if INDEX_DETAIL_LEAK_RE.match(ln)]


def find_malformed_index_rows(todo_text: str) -> list[str]:
    """Malformed rows in an actual ``| ID | Item | Tags |`` index table.

    Once an index header is seen, every contiguous row that STARTS with a pipe
    (a table row) must also end with a pipe and hold exactly three cells;
    non-separator data rows must additionally carry a valid backlog id in cell
    one. A table's scan ends at the first line that is not a pipe row (a later
    index header starts a new one), so unrelated tables under later H2 sections
    are outside its scope. Return the complete offending row strings.

    RESIDUE: detection is scoped to rows that START with a pipe, so a row
    missing its LEADING pipe (``id | item | tags |``) ends the table scan
    rather than being flagged, the mirror of the terminal-pipe direction this
    catches; and the exact-three-cell rule would flag a future row carrying an
    unescaped ``|`` inside a cell, which ``split_row``/``parse`` tolerate via
    ``cells[:3]``. Neither occurred on the live tree of the earlier repository
    (0 findings); both remain recorded residue to close.

    INDEX-side only: reference-side ``### `` headings are too varied to flag
    without false positives, and catching the index-side defect already breaks
    a vacuous-clean match.
    """
    out: list[str] = []
    in_index_table = False

    for line in _non_fence_lines(todo_text):
        stripped = line.strip()
        starts_with_pipe = stripped.startswith("|")
        ends_with_pipe = stripped.endswith("|")
        cells = split_row(line) if starts_with_pipe else []

        if not in_index_table:
            if (starts_with_pipe
                    and tuple(cells[:3]) == INDEX_TABLE_HEADER):
                in_index_table = True
                if not ends_with_pipe or len(cells) != 3:
                    out.append(stripped)
            continue

        if not starts_with_pipe:
            in_index_table = False
            continue

        exact_shape = ends_with_pipe and len(cells) == 3
        if is_separator_row(cells):
            if not exact_shape:
                out.append(stripped)
            continue

        first = cells[0].strip() if cells else ""
        if (not exact_shape
                or not first
                or first.lower() == "id"
                or not TODO_ID_RE.match(first)):
            out.append(stripped)

    return out


def _check_one(todo_text: str, reference_text: str,
               index_label: str, reference_label: str) -> tuple[list[str], int, int]:
    """Parity + leak + malformed findings for one (index, reference) backlog pair.

    The caller has already read both files, decoded as strict UTF-8 (run() reads each once;
    on the default lookup with no companion folder main() read .working/TODO.md once before). Labels are the
    human-facing relative names used in finding text (they differ per pair:
    TODO.md/TODO-REFERENCE.md vs ``PTODO_INDEX_REL`` and ``PTODO_REFERENCE_REL``)."""
    index = parse_index(todo_text)
    reference = parse_reference(reference_text)
    findings = find_findings(index, reference, index_label, reference_label)
    for leak in find_index_detail_leaks(todo_text):
        findings.append(f"INDEX DETAIL LEAK: {index_label} contains a detail block heading "
                        f"({leak.strip()!r}); detail blocks belong only in {reference_label}")
    for bad in find_malformed_index_rows(todo_text):
        findings.append(
            f"MALFORMED INDEX ROW: {index_label} row {bad!r} must have both bounding "
            "pipes, exactly three cells (`ID`, `Item`, `Tags`), and a valid backlog "
            "id in its first cell"
        )
    return findings, len(index), len(reference)


def _absent(path: Path) -> bool:
    """True only when ``lstat`` reports ENOENT for ``path`` (``strict_kind``).

    In the earlier repository, a preliminary DEGRADED line used ``Path.is_file()``, so a
    present dangling, unreachable or wrong-kind file was first called skipped before the
    gate failed on it. An entry that cannot be examined is present, so it is not absent."""
    try:
        return strict_kind(path) is None
    except OSError:
        return False


def _is_link(path: Path) -> bool:
    """True only when ``lstat`` reports a symbolic link at ``path``; any OSError reads as False.

    In the earlier repository, ``_probe_records``' error handler called ``Path.is_symlink()``,
    which Python 3.11 (CI) raises PermissionError from on EACCES, so an entry under a
    ``.working/sub`` of mode 0600 (listable, not searchable) ended in a traceback, not exit 2.
    Every link test in the gate is this one, so the gate calls no pathlib kind or existence
    method, nor an ``os.path`` one."""
    try:
        return stat.S_ISLNK(os.lstat(path).st_mode)
    except (OSError, ValueError):
        return False


def _default_private_path() -> Path:
    """The path the default ``resolve_sibling("private")`` lookup examines, joined as lint_common
    joins it (``REPO_ROOT.parent / _SIBLING_REPO_DIRS[name]``), so the two never disagree."""
    return REPO_ROOT.parent / _SIBLING_REPO_DIRS["private"]


_SIBLING_TAIL = ("a present but unusable private store is not an absent one; private "
                 "index<->reference parity cannot be checked")


def _probe_default_sibling(path: Path, lookup_found_none: bool = True) -> str | None:
    """None when nothing is at the default companion folder path, else an error naming it.

    The non-strict ``resolve_sibling`` returns None for anything at the sibling path that
    ``Path.is_dir()`` rejects, so in the earlier repository a present but unusable store read as
    no store and the gate passed DEGRADED. Only ENOENT from ``lstat`` (``strict_kind``) is absent.
    Each other case fails with exit 2 naming the path: an entry that is not a directory (a regular
    file, a FIFO, a socket, a device), named with its kind; a link whose target does not exist, or
    that loops, as a link that does not resolve; an entry that cannot be examined (a link to a
    directory under a directory without search permission, a parent without search permission),
    with the error; and a directory found after the lookup found none, as one that changed during
    the lookup. ``main()`` also probes BEFORE the lookup (``lookup_found_none`` False), since
    Python 3.11's ``Path.is_dir()`` raises PermissionError on EACCES; there a usable directory is
    None too."""
    tail = _SIBLING_TAIL
    try:
        kind = strict_kind(path)
    except OSError as exc:
        if _is_link(path) and exc.errno in (errno.ENOENT, errno.ELOOP):
            return f"the companion folder {path} is a link that does not resolve ({exc.strerror}); {tail}"
        return f"cannot examine the companion folder {path} ({exc.strerror}); {tail}"
    if kind is None or (kind == "dir" and not lookup_found_none):
        return None
    if kind != "dir":
        return (f"the companion folder {path} is present but is not a directory "
                f"(it is a {_kind_name(path)}); {tail}")
    return (f"the companion folder {path} is a directory, but the default lookup found no usable "
            f"directory there (it changed during the lookup); {tail}")


def _read_strict(path: Path) -> tuple[str | None, str | None]:
    """``(text, None)`` for a file read once and decoded as strict UTF-8, else ``(None, reason)``.

    In the earlier repository, invalid UTF-8 ended in a UnicodeDecodeError
    traceback (exit 1); it is now a reason naming the path, refused with exit
    2 like an unreadable file. Every consumer splits with ``str.splitlines``,
    so reading bytes (no newline translation) parses as ``read_text`` did."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        return None, f"cannot read {path} ({exc.strerror})"
    try:
        return data.decode("utf-8"), None
    except UnicodeDecodeError as exc:
        return None, f"cannot decode {path} as UTF-8 ({exc.reason} at byte {exc.start})"


_KINDS = ((stat.S_ISDIR, "directory"), (stat.S_ISREG, "regular file"), (stat.S_ISFIFO, "FIFO"),
          (stat.S_ISSOCK, "socket"), (stat.S_ISCHR, "character device"), (stat.S_ISBLK, "block device"))


def _kind_name(path: Path) -> str:
    """The kind of entry ``path`` resolves to, for messages; it stats the entry and never opens it."""
    try:
        mode = os.stat(path).st_mode
    except OSError:
        return "entry that cannot be examined"
    for test, name in _KINDS:
        if test(mode):
            return name
    return "entry of unknown kind"


def _probe_file(path: Path) -> tuple[str | None, str | None]:
    """``(text, None)`` for a readable regular file, ``(None, None)`` when ABSENT, else ``(None, reason)``.

    In the earlier repository, ``Path.is_file()`` read a present but unreadable, dangling or
    wrong-kind file as absent. Only ENOENT from ``lstat`` (``strict_kind``) is absent; a link
    that does not resolve, any other failure to examine the entry, an entry that is not a
    regular file (named with its kind, and never opened) and one that cannot be read or decoded
    are reasons naming the path."""
    try:
        kind = strict_kind(path)
    except OSError as exc:
        if _is_link(path) and exc.errno in (errno.ENOENT, errno.ELOOP):
            return None, f"{path} is a link that does not resolve ({exc.strerror})"
        return None, f"cannot read {path} ({exc.strerror})"
    if kind is None:
        return None, None
    if kind != "file":
        return None, f"{path} is present but is not a regular file (it is a {_kind_name(path)})"
    return _read_strict(path)


def _probe_private(private_dir: Path) -> tuple[dict[str, str | None], list[str]]:
    """The private candidate files' text, telling ABSENT from UNREADABLE.

    ``Path.is_file()`` returns False for a file in a directory without search
    permission, so in the earlier repository a mode-000 ``--private-root``
    read as a directory with no private pair and passed. The directory is
    listed and each candidate probed with ``strict_kind`` (only ENOENT is
    absent) and read, so any other OSError, or bytes that are not UTF-8, is an
    error naming the path (check-fails-closed-on-unreadable). Returns
    ({relative name: text, or None when absent}, errors)."""
    try:
        os.listdir(private_dir)
    except OSError as exc:
        return {}, [f"cannot read the private directory {private_dir} ({exc.strerror}); "
                    "private index<->reference parity cannot be checked"]
    texts: dict[str, str | None] = {}
    errors: list[str] = []
    for rel in (REFERENCE_REL, PTODO_INDEX_REL, PTODO_REFERENCE_REL):
        text, why = _probe_file(private_dir / rel)
        if why is not None:
            errors.append(f"{why}; private index<->reference parity cannot be checked")
            continue
        texts[rel] = text
    return texts, errors


def _probe_records(private_dir: Path) -> str | None:
    """None when the store's ``.working/`` records tree is absent or fully readable, else an error.

    In the earlier repository, the store-without-a-backlog pass rested on the records tree without
    examining it, so a mode-000 ``.working``, or a link to one, passed and an unreadable tree read
    as an absent backlog. The tree is walked, following links that stay inside the store (each
    directory once), and every entry probed with ``strict_kind``: only ENOENT from ``lstat`` on
    ``.working`` itself is absent. A ``.working`` present but not a directory (a regular file, a
    FIFO, a socket, a device) is NOT A DIRECTORY, named with its kind; an entry in the tree that is
    neither a regular file nor a directory is an UNEXPECTED KIND and is never opened (opening a
    FIFO would block); a link (``.working`` included) that resolves outside the store root is OUT
    OF STORE and is not followed, whatever its target is (the destination is checked before the
    kind, so a link out of the store to a file, a FIFO or a missing path is out of store, not a
    wrong kind or an unresolvable link); a link inside the store whose target is missing (ENOENT)
    or that loops (ELOOP) is UNRESOLVABLE; an entry listed and then gone (ENOENT) is VANISHED,
    since the walk is incomplete; every other failure (a directory that cannot be listed, a link
    that resolves but cannot be reached, a regular file that cannot be opened and read, an I/O
    error) is UNREADABLE. Every message names the path."""
    top = private_dir / WORKING_REL
    tree = f"the private store's records tree {top}"
    tail = ("a records tree that cannot be read is not an absent backlog; private "
            "index<->reference parity cannot be checked")
    store = os.path.realpath(private_dir)
    pending = [top]
    seen: set[tuple[int, int]] = set()
    while pending:
        path = pending.pop()
        try:
            # A link's destination is checked before its kind, so a link out of the store fails
            # as such whatever its target is (a file, a FIFO, a missing path).
            if _is_link(path):
                target = os.path.realpath(path)
                if os.path.commonpath([store, target]) != store:
                    return (f"{tree} holds a link that resolves outside the store {store}: {path} "
                            f"-> {target}; the walk does not follow it; {tail}")
            kind = strict_kind(path)
            if kind is None:
                if path == top:
                    return None
                # listed a moment ago, gone now: the walk is incomplete, so it is not absent
                raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), str(path))
            if path == top and kind != "dir":
                return (f"{tree} is present but is not a directory (it is a {_kind_name(path)}); "
                        f"{tail}")
            if kind == "dir":
                st = os.stat(path)
                if (st.st_dev, st.st_ino) in seen:
                    continue
                seen.add((st.st_dev, st.st_ino))
                pending.extend(path / name for name in sorted(os.listdir(path), reverse=True))
            elif kind == "file":
                with open(path, "rb") as fh:
                    fh.read(1)
            else:
                return (f"{tree} holds an entry of unexpected kind: {path} is a {_kind_name(path)}, "
                        f"neither a regular file nor a directory, and was not opened; {tail}")
        except OSError as exc:
            # _is_link, not Path.is_symlink(), which raises on EACCES under Python 3.11, so
            # this handler cannot raise; an entry it cannot examine is not a link.
            if _is_link(path) and exc.errno in (errno.ENOENT, errno.ELOOP):
                return (f"{tree} holds a link that does not resolve: {path} ({exc.strerror}); "
                        f"{tail}")
            if exc.errno == errno.ENOENT:
                return (f"cannot read {tree}: {path} vanished during the walk ({exc.strerror}); "
                        f"{tail}")
            return f"cannot read {tree}: {path} ({exc.strerror}); {tail}"
    return None


def _classify_ptodo(path: Path, text: str) -> tuple[str | None, str | None]:
    """``("index" | "legacy", None)`` for a ``PTODO_INDEX_REL`` the gate recognizes, else ``(None, reason)``.

    In the earlier repository, any ``PTODO_INDEX_REL`` without an index
    header counted as legacy, so a file holding only ``garbage`` passed as a
    legacy ### -block backlog. The form is now established positively: an
    index header (``has_todo_index_header``) or at least one
    ``### <id> <title>`` block that ``parse_reference`` recognizes. Anything
    else is a file the gate cannot read as a backlog, so it is refused
    rather than skipped."""
    if not text.strip():
        return None, (f"{path} is empty; it is neither an index-form nor a legacy "
                      f"### -block {PTODO_INDEX_REL}")
    if has_todo_index_header(text):
        return "index", None
    if parse_reference(text):
        return "legacy", None
    return None, (f"{path} is neither an index-form {PTODO_INDEX_REL} (no `| ID | Item | Tags |` "
                  "header) nor a legacy one (no `### <id> <title>` block the gate recognises)")


def _resolve_pairs(root: Path, private_dir: Path | None) -> tuple[list[tuple[str, str, str, str]], list[str], str | None]:
    """Backlog (index, reference) pairs whose BOTH files currently exist.

    Transitional: the public TODO detail file (TODO-REFERENCE.md) moves into
    the companion folder, and the private backlog file (``PTODO_INDEX_REL``)
    splits into an index plus the private detail file (``PTODO_REFERENCE_REL``).
    This resolver handles BOTH the pre-move layout (public TODO-REFERENCE.md,
    no ``PTODO_REFERENCE_REL``) and the post-move layout (references in the
    companion folder), so the gate is green on either. A pair whose reference
    file is absent is a no-op (the two-file format is not adopted for that
    backlog yet), as the adopter-graceful contract requires, except that an
    index-form ``PTODO_INDEX_REL`` with no ``PTODO_REFERENCE_REL`` is an error
    (half-converted), as is a ``PTODO_INDEX_REL`` in neither form. ``private_dir``
    is the companion folder root (``resolve_sibling('private')`` in production;
    ``--private-root`` or the ``--root`` directory under test); ``None`` means
    no companion folder (an adopter clone). Returns (active_pairs as (index
    text, reference text, labels), errors, the ``PTODO_INDEX_REL`` form:
    ``"index"``, ``"legacy"`` or None when absent)."""
    pairs: list[tuple[str, str, str, str]] = []
    errors: list[str] = []
    texts: dict[str, str | None] = {}
    if private_dir is not None:
        texts, errors = _probe_private(private_dir)
        if errors:
            return pairs, errors, None

    # Pair 1: public TODO. Index is required; reference resolves private-first
    # (post-move) then public (pre-move). Absent reference -> no-op.
    # Both files are probed with _probe_file, so only an lstat ENOENT is absent; a present
    # .working/TODO.md that cannot be read is reported as unreadable, not missing.
    todo_path = root / TODO_REL
    todo_text, why = _probe_file(todo_path)
    if why is not None:
        errors.append(f"{why}; required file {TODO_REL} is present but unreadable, not missing; "
                      "index<->reference parity cannot be checked")
    elif todo_text is None:
        errors.append(f"required file missing: {todo_path}")
    else:
        ref_text = texts.get(REFERENCE_REL)
        if ref_text is None:
            ref_text, why = _probe_file(root / REFERENCE_REL)
            if why is not None:
                errors.append(f"{why}; index<->reference parity cannot be checked")
        if ref_text is not None:
            pairs.append((todo_text, ref_text, TODO_REL, REFERENCE_REL))

    # Pair 2: the private backlog pair. Only when the companion folder exists (adopters lack
    # it). Both index and reference must be present; a pre-restructure PTODO_INDEX_REL is a
    # legacy ### -block file with no PTODO_REFERENCE_REL -> no-op (skipped), which
    # correctly avoids running the index-detail-leak check on it. A PTODO_INDEX_REL in
    # neither form is refused, with or without its reference.
    ptodo_kind: str | None = None
    if private_dir is not None:
        p_index_text = texts[PTODO_INDEX_REL]
        p_ref_text = texts[PTODO_REFERENCE_REL]
        if p_index_text is not None:
            ptodo_kind, why = _classify_ptodo(private_dir / PTODO_INDEX_REL, p_index_text)
            if why is not None:
                errors.append(f"{why}; private index<->reference parity cannot be checked")
                return pairs, errors, None
        if p_index_text is not None and p_ref_text is not None:
            pairs.append((p_index_text, p_ref_text, PTODO_INDEX_REL, PTODO_REFERENCE_REL))
        elif p_ref_text is not None:
            errors.append(f"{PTODO_REFERENCE_REL} is present but {PTODO_INDEX_REL} is "
                          "missing (broken backlog pair)")
        elif ptodo_kind == "index":
            # A legacy ### -block PTODO_INDEX_REL with no reference is a no-op (skipped);
            # but one already in INDEX form with no reference is a half-converted / botched
            # migration -> fail loud rather than skip.
            errors.append(f"{PTODO_INDEX_REL} is in index-row form but "
                          f"{PTODO_REFERENCE_REL} is absent (half-converted backlog; "
                          "every index row would be MISSING its detail block)")

    return pairs, errors, ptodo_kind


def run(root: Path, private_dir: Path | None = None, private_flag: str | None = None) -> int:
    """``private_flag`` is the CLI flag that named ``private_dir`` (``--private-root``
    or ``--root``), or None on the default sibling lookup."""
    pairs, errors, ptodo_kind = _resolve_pairs(root, private_dir)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if private_dir is not None and not any(p[2] == PTODO_INDEX_REL for p in pairs):
        # In the earlier repository, a resolved sibling with no private pair passed with no
        # notice on the default lookup. A resolved sibling is the private store, so one holding
        # neither private backlog file fails (exit 2, as --private-root does); in the earlier
        # repository the repository origin was read to excuse adopters, an unsound signal
        # this gate does not read. CI and most adopters have no sibling, so they take the
        # DEGRADED path in main instead. A sibling holding other content and no backlog file is
        # the README's transitional fallback store for .working/ records, which other tools
        # read; it passes with the not-checked line below. Only an empty sibling (likely stray)
        # or one holding TODO-REFERENCE.md without the private pair fails, and neither message
        # says to rename it; an unlistable sibling and an unreadable records tree fail too.
        if private_flag is None and ptodo_kind is None:
            try:
                entries = os.listdir(private_dir)
            except OSError as exc:
                print(f"ERROR: cannot read the private directory {private_dir} ({exc.strerror}); "
                      "private index<->reference parity cannot be checked", file=sys.stderr)
                return 2
            if not entries:
                print(f"ERROR: the companion folder {private_dir} is an empty directory, so no private "
                      f"store supplies {PTODO_INDEX_REL} and {PTODO_REFERENCE_REL}; it is likely "
                      "stray: remove it, or pass --private-root naming the private store; private "
                      "index<->reference parity cannot be checked", file=sys.stderr)
                return 2
            if REFERENCE_REL in entries:
                print(f"ERROR: no private P-TODO pair was found in the companion folder {private_dir} "
                      f"(it holds {REFERENCE_REL} but neither {PTODO_INDEX_REL} nor "
                      f"{PTODO_REFERENCE_REL}); restore the pair there; private index<->reference "
                      "parity cannot be checked", file=sys.stderr)
                return 2
            # A store without a backlog passes only when its records tree, if present,
            # can be read; an unreadable or unresolvable one fails rather than reading as absent.
            why_records = _probe_records(private_dir)
            if why_records is not None:
                print(f"ERROR: {why_records}", file=sys.stderr)
                return 2
        # --private-root declares the private input, so a directory holding neither private
        # backlog file is an absent declared resource and fails with exit 2
        # (check-fails-closed-on-unreadable). A recognized legacy PTODO_INDEX_REL is not absent:
        # it keeps the not-checked line below. --root only names a fixture repository that the
        # private lookup defaults to, so it keeps the line too.
        if private_flag == "--private-root" and ptodo_kind is None:
            print(f"ERROR: no private P-TODO pair was found in the --private-root directory "
                  f"{private_dir} (it holds neither {PTODO_INDEX_REL} nor {PTODO_REFERENCE_REL}); "
                  "private index<->reference parity cannot be checked", file=sys.stderr)
            return 2
        # Otherwise a named private directory with no private pair says so, as gate 81 says the
        # private backlog file is not present; informational, not DEGRADED, and exit 0 (the
        # explicit-path fixture contract; a broken or half-converted pair already failed above).
        # It keeps the OK: prefix of the gate's other pass lines: the directory was read and
        # holds no pair, so nothing was skipped; an unreadable one failed above, as did a
        # PTODO_INDEX_REL in neither form, so a present one here is a recognized legacy file.
        if ptodo_kind == "legacy":
            why = (f"holds a legacy ### -block {PTODO_INDEX_REL} and no "
                   f"{PTODO_REFERENCE_REL} (backlog not yet split)")
        elif private_flag is None:
            why = (f"holds none of {REFERENCE_REL}, {PTODO_INDEX_REL} or {PTODO_REFERENCE_REL} "
                   "(a private store without a backlog)")
        else:
            why = f"holds neither {PTODO_INDEX_REL} nor {PTODO_REFERENCE_REL}"
        where = f"the {private_flag} directory" if private_flag else "the companion folder"
        print(f"OK: private index<->reference parity not checked: {where} {private_dir} {why}.")
    if not pairs:
        print("OK: no two-file backlog pair present (reference file(s) absent); no-op.")
        return 0

    all_findings: list[str] = []
    summary: list[str] = []
    for index_text, reference_text, index_label, reference_label in pairs:
        findings, n_index, n_ref = _check_one(
            index_text, reference_text, index_label, reference_label)
        all_findings.extend(findings)
        summary.append(f"{index_label}: {n_index} index row(s) / {n_ref} detail block(s)")

    if not all_findings:
        print("OK: index<->reference parity holds for " + "; ".join(summary)
              + " (id, title, band, and order all agree).")
        return 0
    print("=== TODO index<->reference parity findings ===", file=sys.stderr)
    for f in all_findings:
        print(f"  {f}", file=sys.stderr)
    print(
        f"\nFAIL: {len(all_findings)} index<->reference parity finding(s). Every open item "
        f"is exactly one index row plus one detail block, with matching id, title, band, "
        f"and position order. Fix the mismatch; do not weaken this gate.",
        file=sys.stderr,
    )
    return 1


def main(argv: list[str]) -> int:
    root = REPO_ROOT
    private_override: Path | None = None
    have_private_override = False
    args = argv[1:]
    seen: set[str] = set()
    i = 0
    while i < len(args):
        flag, eq, inline = args[i].partition("=")
        if flag in ("--root", "--private-root"):
            if flag in seen:
                print(f"ERROR: {flag} given more than once.", file=sys.stderr)
                return 2
            seen.add(flag)
            # A flag with no value, or with a value that is not a directory, is refused (in
            # the earlier repository, a trailing flag was skipped and a --flag=value form
            # ignored).
            if eq:
                value, step = inline, 1
            elif i + 1 < len(args) and not args[i + 1].startswith("-"):
                value, step = args[i + 1], 2
            else:
                print(f"ERROR: {flag} needs a directory argument.", file=sys.stderr)
                return 2
            if flag == "--root":
                root = require_dir(value, "--root")
            else:
                private_override = require_dir(value, "--private-root")
                have_private_override = True
            i += step
        else:
            # An unknown argument (a typo such as --roott) is refused; in the earlier
            # repository it was skipped, so the gate scanned the default roots and exited 0.
            print(f"ERROR: unrecognized argument {args[i]!r} "
                  f"(usage: [--root DIR] [--private-root DIR]).", file=sys.stderr)
            return 2
    # The private pair comes from --private-root when given; under --root it otherwise comes
    # from the root itself, as gates 78 and 81 read the private backlog file, so a fixture
    # run never reads the real sibling. Only the DEFAULT lookup resolves the companion folder.
    private_flag: str | None = None
    if have_private_override:
        private_dir, private_flag = private_override, "--private-root"
    elif "--root" in seen:
        private_dir, private_flag = root, "--root"
    else:
        # The path is probed BEFORE the non-strict lookup, whose Path.is_dir() raises
        # PermissionError on EACCES under Python 3.11 (CI), so a present but unusable store fails
        # with exit 2 here and the lookup runs only when the path is absent or a usable directory.
        # An OSError the lookup still raises (the path changed after the probe) takes the same
        # exit-2 path, so no Python version turns it into a traceback.
        sibling_path = _default_private_path()
        why_sibling = _probe_default_sibling(sibling_path, lookup_found_none=False)
        if why_sibling is not None:
            print(f"ERROR: {why_sibling}", file=sys.stderr)
            return 2
        try:
            private_dir = resolve_sibling("private")
        except OSError as exc:
            print(f"ERROR: cannot examine the companion folder {sibling_path} ({exc.strerror}); "
                  f"{_SIBLING_TAIL}", file=sys.stderr)
            return 2
        if private_dir is None:
            # The non-strict lookup returns None for anything that is not a usable
            # directory, so the gate examines the same path; only nothing there is absent.
            why_sibling = _probe_default_sibling(sibling_path)
            if why_sibling is not None:
                print(f"ERROR: {why_sibling}", file=sys.stderr)
                return 2
    if private_dir is None:
        # Without the companion folder the private pair (and, once TODO-REFERENCE.md
        # has moved there, the public pair) is skipped (exit 0 unless run() fails); say so. Only on the
        # DEFAULT lookup, as gates 78 and 81: a --root run is a fixture run, not CI.
        # The public pair is called skipped only when its reference is absent; a
        # present but broken one is not skipped, and run() fails on it.
        # The line is built only after .working/TODO.md is classified too, so a present but broken
        # .working/TODO.md (a dangling link, a FIFO) is not called skipped before run() fails on it.
        _, why_todo = _probe_file(root / TODO_REL)
        skipped = [f"the {PTODO_INDEX_REL} pair"]
        if why_todo is None and _absent(root / REFERENCE_REL):
            skipped.insert(0, f"the {TODO_REL} pair")
        print_degraded("gate 90",
                       f"gate 90 skipped the index<->reference parity check of "
                       f"{' and '.join(skipped)} (no private store supplies the reference); "
                       f"this pass attests nothing about it.")
    return run(root, private_dir, private_flag)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
