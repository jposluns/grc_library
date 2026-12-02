#!/usr/bin/env python3
"""Shared reader for the FR-PIN-1 fleet records (pin plan step H4, build step 1).

This module reads grc's two fleet record files and exposes their contents to
the offline FR-PIN-1 gates that later build steps add. It is not a gate: no
audit runner, pre-commit hook or workflow runs it, and no section 6 row names
it. Its command line exists for the regression tests and for a maintainer who
wants to check the records by hand.

The records live in ``.claude/skills/corpus-management/registers/``:

- ``fleet-inventory.toml``: grc's own file, never a pin record. It holds the
  ``[[freeze]]`` byte binding of a held install, the ``[[out-of-scope]]``
  entries and grc's own list (``[[own]]``). The field lists are stated in the
  comment block at the top of that file and enforced here.
- ``fleet-register-mapping.toml``: the checked-in copy of the FR-PIN-1 r24 §9
  mapping from artefact to register project, with the FR-PIN-1 revision in
  force as a checked-in value (``rule``).

``fleet-pins.toml`` (the §3 pin records) does not exist yet: it is created
with the first pin record. This module carries its schema 10 field list, the
fields schema 10 removed, the five ``disabled.cause`` values and the one
admitted ``acquisition`` value as constants for the gates that check pin
records, and does not read that file.

What the reader checks:

- each record file is reached through real directories and is a regular file,
  classified by ``lstat`` before it is opened, and parses with ``tomllib``;
- each table carries exactly its stated fields, with the stated types and
  value forms, and every path is a clean repository-relative POSIX path (no
  absolute path, backslash, empty, ``.`` or ``..`` component);
- each ``[[freeze]]`` bound file is reached through real directories, is a
  regular file (a symbolic link, a FIFO, a socket or a device is refused by
  ``lstat`` and never opened), and has the SHA-256 the freeze records;
- each excluded path exists as a regular file, and each freeze's
  ``register-project`` is a register project of the §9 copy;
- every path appears in at most one entry of the inventory's three arrays,
  the rule the inventory's own top comment states. A freeze's entry covers
  its whole ``installed-path`` subtree, and an ``[[out-of-scope]]`` path
  ending in ``/**`` covers its whole subtree, so a path that equals or falls
  under such a subtree appears in that entry too: listing it in another
  entry, or nesting one subtree in another, breaks the rule (exit 2), as an
  exact duplicate does.

What it leaves to the gates of later steps: files present under a freeze's
``installed-path`` that the freeze neither binds nor excludes (byte binding),
the inventory completeness check, and every pin-record check.

The reader is offline and deterministic: it reads only the repository's own
files, makes no network request, and uses the standard library alone
(``tomllib``, ``hashlib``). ``--root`` overrides the repository root it reads
from; it exists for the regression tests, which point it at a synthetic tree.
The default is the repository root derived from this file's location.

Exit codes:

    0   the records are well formed and every bound file matches.
    1   one or more findings: a bound file that is missing, a symbolic link, a
        non-regular entry, reached through a symbolic link, or whose SHA-256
        differs from the freeze; a missing excluded path; or a freeze register
        project absent from the §9 copy.
    2   prerequisite failure: a record file is missing, unreadable, a symbolic
        link or not a regular file, is not valid TOML, or breaks its stated
        field list; or the named root is not a directory.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import stat
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]

REGISTERS_REL = ".claude/skills/corpus-management/registers"
INVENTORY_REL = REGISTERS_REL + "/fleet-inventory.toml"
MAPPING_REL = REGISTERS_REL + "/fleet-register-mapping.toml"
# Created with the first pin record; not read by this module.
PINS_REL = REGISTERS_REL + "/fleet-pins.toml"

# Pin record schema 10 (pin plan §5 record block). The gates that check pin
# records use these constants; this step only carries them.
PIN_SCHEMA_VERSION = 10
PIN_RECORD_TOP_FIELDS = ("schema-version", "rule", "record", "pin")
PIN_RECORD_LOCATION_FIELDS = ("location", "location-reports")
PIN_LOCATION_REPORT_FIELDS = ("path", "utc", "channel", "ref")
PIN_FIELDS = (
    "artefact", "state", "written-by", "register-project", "version", "form",
    "commit", "archive-url", "archive-sha256", "repository", "subject-url",
    "acquisition", "licence", "licence-exception", "installed-path",
    "installed-files", "source-map", "pinned-utc", "reference-sha256",
    "reference-date", "disabled",
)
PIN_REVIEW_FIELDS = ("version", "utc-date", "reviewer", "scope", "outcome",
                     "finding", "trigger")
PIN_REJECTION_FIELDS = ("version", "utc", "finding", "reported", "action",
                        "status", "cleared-by-review", "cleared-on-notice")
# Fields schema 10 removed; any of them in a record is a fault.
PIN_REMOVED_FIELDS = ("previous-pin", "review-pending", "pending-latest",
                      "cli-fetched", "owner-exception")
PIN_STATES = ("ordinary", "held-reference", "held-release")
PIN_WRITERS = ("grc", "posluns")
PIN_FORMS = ("commit", "archive")
# The only acquisition the install-route check admits.
ADMITTED_ACQUISITION = "vendored"
REVIEW_OUTCOMES = ("pass", "rejection")
REVIEW_TRIGGERS = ("new release", "restore re-read", "not-credible re-read",
                   "later read")
REJECTION_ACTIONS = ("disabled", "not-pinned")
REJECTION_STATUSES = ("standing", "cleared")

# The disabled table, shared by a pin record and a freeze: an empty cause
# means not disabled; the other four are the causes.
DISABLED_FIELDS = ("cause", "utc", "no-protection-lost")
DISABLED_CAUSES = ("", "withdrawal", "rejection", "urgent-fix", "several")

# fleet-inventory.toml field lists (stated in that file's top comment).
INVENTORY_TOP_FIELDS = ("schema-version", "freeze", "out-of-scope", "own")
INVENTORY_SCHEMA_VERSION = 1
FREEZE_FIELDS = ("artefact", "register-project", "installed-path", "files",
                 "excluded", "disabled")
OUT_OF_SCOPE_FIELDS = ("path", "r24-section", "reason")
OWN_FIELDS = ("path", "reason")

# fleet-register-mapping.toml field lists (stated in that file's top comment).
MAPPING_TOP_FIELDS = ("schema-version", "rule", "source", "mapping", "unmapped")
MAPPING_SCHEMA_VERSION = 1

SHA256_FORM = re.compile(r"[0-9a-f]{64}")
RULE_FORM = re.compile(r"FR-PIN-1 r[0-9]+")
R24_SECTION_FORM = re.compile(r"§[0-9]+[a-z]?")
UTC_FORM = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
SUBTREE_SUFFIX = "/**"


class RecordError(Exception):
    """A missing, unreadable or malformed record: a prerequisite failure
    (exit 2), never a finding (exit 1)."""


def clean_rel(value: object, where: str) -> str:
    """Return ``value`` if it is a clean repository-relative POSIX path.

    Refused: a non-string or empty value, an absolute path, a backslash, a
    trailing slash, and an empty, ``.`` or ``..`` component.
    """
    if not isinstance(value, str) or not value:
        raise RecordError(f"{where}: must be a nonempty path string")
    parts = value.split("/")
    if (value.startswith("/") or "\\" in value
            or any(part in ("", ".", "..") for part in parts)):
        raise RecordError(f"{where}: {value!r} is not a clean "
                          f"repository-relative path")
    return value


def _real_parents(root: Path, rel: str) -> str | None:
    """The first directory on the way to ``rel`` that is a symbolic link or
    not a real directory, or None when every one is real."""
    parts = rel.split("/")
    for depth in range(1, len(parts)):
        dir_rel = "/".join(parts[:depth])
        try:
            mode = (root / dir_rel).lstat().st_mode
        except FileNotFoundError:
            return None
        if not stat.S_ISDIR(mode):
            return dir_rel
    return None


def classify(root: Path, rel: str) -> str:
    """Classify ``rel`` under ``root`` by ``lstat`` without opening it.

    Returns ``"file"``, ``"missing"``, ``"symlink"``, ``"other"`` (a FIFO,
    socket, device or directory) or ``"parent:<dir>"`` when a directory on
    the way is a symbolic link or not a real directory.
    """
    bad = _real_parents(root, rel)
    if bad is not None:
        return "parent:" + bad
    try:
        mode = (root / rel).lstat().st_mode
    except FileNotFoundError:
        return "missing"
    if stat.S_ISLNK(mode):
        return "symlink"
    if not stat.S_ISREG(mode):
        return "other"
    return "file"


def read_record(root: Path, rel: str) -> dict:
    """Parse the record file ``rel`` under ``root`` with ``tomllib``.

    The file must be a regular file reached through real directories; it is
    classified by ``lstat`` before it is opened.
    """
    kind = classify(root, rel)
    if kind == "missing":
        raise RecordError(f"{rel}: missing")
    if kind == "symlink":
        raise RecordError(f"{rel}: symbolic link refused; a record must be a "
                          f"regular file")
    if kind == "other":
        raise RecordError(f"{rel}: not a regular file (refused by lstat, never "
                          f"opened)")
    if kind.startswith("parent:"):
        raise RecordError(f"{kind[len('parent:'):]}: symbolic link or not a "
                          f"real directory on the way to {rel}")
    try:
        raw = (root / rel).read_bytes()
    except OSError as exc:
        raise RecordError(f"{rel}: cannot be read ({exc})") from None
    try:
        return tomllib.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise RecordError(f"{rel}: malformed ({exc})") from None


def _fields(table: object, expected: tuple[str, ...], where: str) -> dict:
    """Require ``table`` to be a table with exactly the ``expected`` keys."""
    if not isinstance(table, dict):
        raise RecordError(f"{where}: must be a table")
    missing = [key for key in expected if key not in table]
    unknown = sorted(key for key in table if key not in expected)
    if missing:
        raise RecordError(f"{where}: missing field(s) {', '.join(missing)}")
    if unknown:
        raise RecordError(f"{where}: unknown field(s) {', '.join(unknown)}")
    return table


def _text(value: object, where: str, *, empty: bool = False) -> str:
    if not isinstance(value, str) or (not empty and not value):
        raise RecordError(f"{where}: must be a {'' if empty else 'nonempty '}"
                          f"string")
    return value


def _array_of_tables(value: object, where: str) -> list:
    if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
        raise RecordError(f"{where}: must be an array of tables")
    return value


def check_disabled(table: object, where: str) -> dict:
    """Validate a ``disabled`` table: cause among the five values; an empty
    cause carries no UTC or record, a set cause carries both."""
    disabled = _fields(table, DISABLED_FIELDS, where)
    cause = _text(disabled["cause"], where + ".cause", empty=True)
    utc = _text(disabled["utc"], where + ".utc", empty=True)
    record = _text(disabled["no-protection-lost"],
                   where + ".no-protection-lost", empty=True)
    if cause not in DISABLED_CAUSES:
        raise RecordError(f"{where}.cause: {cause!r} is not one of "
                          f"{', '.join(repr(c) for c in DISABLED_CAUSES)}")
    if not cause and (utc or record):
        raise RecordError(f"{where}: utc and no-protection-lost must be empty "
                          f"while cause is empty")
    if cause and (not UTC_FORM.fullmatch(utc) or not record):
        raise RecordError(f"{where}: a set cause needs a UTC of the form "
                          f"YYYY-MM-DDTHH:MM:SSZ and a nonempty "
                          f"no-protection-lost record")
    return disabled


def check_freeze(entry: dict, where: str) -> dict:
    freeze = _fields(entry, FREEZE_FIELDS, where)
    _text(freeze["artefact"], where + ".artefact")
    _text(freeze["register-project"], where + ".register-project")
    base = clean_rel(freeze["installed-path"], where + ".installed-path")
    prefix = base + "/"
    files = freeze["files"]
    if not isinstance(files, dict) or not files:
        raise RecordError(f"{where}.files: must be a nonempty table of path to "
                          f"SHA-256")
    for key, digest in files.items():
        clean_rel(key, f"{where}.files key")
        if not key.startswith(prefix):
            raise RecordError(f"{where}.files: {key!r} is outside the "
                              f"installed-path {base}")
        if not isinstance(digest, str) or not SHA256_FORM.fullmatch(digest):
            raise RecordError(f"{where}.files: the value of {key!r} must be a "
                              f"64-character lowercase hexadecimal SHA-256")
    excluded = freeze["excluded"]
    if not isinstance(excluded, dict):
        raise RecordError(f"{where}.excluded: must be a table of path to reason")
    for key, reason in excluded.items():
        clean_rel(key, f"{where}.excluded key")
        if not key.startswith(prefix):
            raise RecordError(f"{where}.excluded: {key!r} is outside the "
                              f"installed-path {base}")
        if key in files:
            raise RecordError(f"{where}: {key!r} is both bound and excluded")
        _text(reason, f"{where}.excluded {key!r}")
    check_disabled(freeze["disabled"], where + ".disabled")
    return freeze


def load_inventory(root: Path) -> dict:
    """Read and validate ``fleet-inventory.toml``; RecordError on any fault."""
    data = _fields(read_record(root, INVENTORY_REL), INVENTORY_TOP_FIELDS,
                   INVENTORY_REL)
    if data["schema-version"] != INVENTORY_SCHEMA_VERSION:
        raise RecordError(f"{INVENTORY_REL}: schema-version must be "
                          f"{INVENTORY_SCHEMA_VERSION}")
    seen: dict[str, str] = {}

    def claim(path: str, where: str) -> None:
        if path in seen:
            raise RecordError(f"{where}: {path!r} is already listed in "
                              f"{seen[path]}")
        seen[path] = where

    freezes = _array_of_tables(data["freeze"], INVENTORY_REL + " [[freeze]]")
    for index, entry in enumerate(freezes):
        where = f"{INVENTORY_REL} [[freeze]] {index + 1}"
        freeze = check_freeze(entry, where)
        claim(freeze["installed-path"] + SUBTREE_SUFFIX, where)
    for index, entry in enumerate(_array_of_tables(
            data["out-of-scope"], INVENTORY_REL + " [[out-of-scope]]")):
        where = f"{INVENTORY_REL} [[out-of-scope]] {index + 1}"
        _fields(entry, OUT_OF_SCOPE_FIELDS, where)
        path = _text(entry["path"], where + ".path")
        clean_rel(path[:-len(SUBTREE_SUFFIX)] if path.endswith(SUBTREE_SUFFIX)
                  else path, where + ".path")
        if not R24_SECTION_FORM.fullmatch(
                _text(entry["r24-section"], where + ".r24-section")):
            raise RecordError(f"{where}.r24-section: must name an r24 section "
                              f"such as §1")
        _text(entry["reason"], where + ".reason")
        claim(path, where)
    for index, entry in enumerate(_array_of_tables(
            data["own"], INVENTORY_REL + " [[own]]")):
        where = f"{INVENTORY_REL} [[own]] {index + 1}"
        _fields(entry, OWN_FIELDS, where)
        claim(clean_rel(entry["path"], where + ".path"), where)
        _text(entry["reason"], where + ".reason")
    check_subtrees(seen)
    return data


def check_subtrees(seen: dict[str, str]) -> None:
    """Refuse a listed path that equals or falls under another entry's
    subtree (a freeze's installed-path or an ``/**`` out-of-scope path), so
    every path appears in at most one entry of the three arrays."""

    def base(path: str) -> str:
        return (path[:-len(SUBTREE_SUFFIX)] if path.endswith(SUBTREE_SUFFIX)
                else path)

    for subtree, owner in seen.items():
        if not subtree.endswith(SUBTREE_SUFFIX):
            continue
        root = base(subtree)
        for path, where in seen.items():
            if path == subtree:
                continue
            inner = base(path)
            if inner == root or inner.startswith(root + "/"):
                raise RecordError(f"{where}: {path!r} falls under {subtree!r}, "
                                  f"already listed in {owner}; every path "
                                  f"appears in at most one entry")


def load_mapping(root: Path) -> dict:
    """Read and validate the checked-in §9 copy; RecordError on any fault."""
    data = _fields(read_record(root, MAPPING_REL), MAPPING_TOP_FIELDS,
                   MAPPING_REL)
    if data["schema-version"] != MAPPING_SCHEMA_VERSION:
        raise RecordError(f"{MAPPING_REL}: schema-version must be "
                          f"{MAPPING_SCHEMA_VERSION}")
    if not RULE_FORM.fullmatch(_text(data["rule"], MAPPING_REL + ".rule")):
        raise RecordError(f"{MAPPING_REL}.rule: must have the form "
                          f"'FR-PIN-1 rN'")
    _text(data["source"], MAPPING_REL + ".source")
    mapping, unmapped = data["mapping"], data["unmapped"]
    if not isinstance(mapping, dict) or not mapping:
        raise RecordError(f"{MAPPING_REL} [mapping]: must be a nonempty table "
                          f"of artefact to register project")
    if not isinstance(unmapped, dict):
        raise RecordError(f"{MAPPING_REL} [unmapped]: must be a table of "
                          f"artefact to reason")
    for table, name in ((mapping, "mapping"), (unmapped, "unmapped")):
        for key, value in table.items():
            _text(value, f"{MAPPING_REL} [{name}] {key!r}")
    both = sorted(set(mapping) & set(unmapped))
    if both:
        raise RecordError(f"{MAPPING_REL}: {', '.join(both)} both mapped and "
                          f"unmapped")
    return data


def freeze_findings(root: Path, freeze: dict, projects: set[str]) -> list[str]:
    """Findings (exit 1) for one validated freeze entry."""
    findings: list[str] = []
    if freeze["register-project"] not in projects:
        findings.append(f"[[freeze]] {freeze['artefact']}: register-project "
                        f"{freeze['register-project']!r} is not a register "
                        f"project of {MAPPING_REL}")
    for rel in sorted(freeze["files"]):
        kind = classify(root, rel)
        if kind == "missing":
            findings.append(f"{rel}: bound by [[freeze]] but missing")
        elif kind == "symlink":
            findings.append(f"{rel}: symbolic link in place of a bound file "
                            f"(refused, never followed)")
        elif kind == "other":
            findings.append(f"{rel}: not a regular file (refused by lstat, "
                            f"never opened)")
        elif kind.startswith("parent:"):
            findings.append(f"{kind[len('parent:'):]}: symbolic link or not a "
                            f"real directory on the way to bound file {rel}")
        else:
            digest = hashlib.sha256((root / rel).read_bytes()).hexdigest()
            if digest != freeze["files"][rel]:
                findings.append(f"{rel}: SHA-256 {digest} does not match the "
                                f"freeze's {freeze['files'][rel]}")
    for rel in sorted(freeze["excluded"]):
        kind = classify(root, rel)
        if kind != "file":
            findings.append(f"{rel}: excluded from [[freeze]] but not a "
                            f"regular file reached through real directories "
                            f"({kind})")
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet record reader (FR-PIN-1; not a gate)."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the fleet records (default: this "
             "repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    try:
        if not root.is_dir():
            raise RecordError(f"--root {args.root!r} is not a directory")
        inventory = load_inventory(root)
        mapping = load_mapping(root)
        projects = set(mapping["mapping"].values())
        findings: list[str] = []
        for freeze in inventory["freeze"]:
            findings.extend(freeze_findings(root, freeze, projects))
    except RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: a bound file cannot be read ({exc})", file=sys.stderr)
        return 2
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} fleet-record finding(s).")
        return 1
    bound = sum(len(freeze["files"]) for freeze in inventory["freeze"])
    print(f"OK: {len(inventory['freeze'])} freeze(s) binding {bound} file(s), "
          f"{len(inventory['out-of-scope'])} out-of-scope and "
          f"{len(inventory['own'])} own entries; {MAPPING_REL} names "
          f"{mapping['rule']}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
