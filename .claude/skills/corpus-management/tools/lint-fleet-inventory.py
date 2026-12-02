#!/usr/bin/env python3
"""Fleet inventory completeness audit (gate 115; FR-PIN-1 gate G5, offline).

Every tracked file that looks like an installed artefact has an entry in
grc's fleet records. The gate lists the files git tracks (``git ls-files``)
and takes each whose file name is one of these, matched exactly and with
case:

- ``SKILL.md``, ``plugin.json``, ``marketplace.json``, ``PROVENANCE.md``,
  ``PIN.toml``, ``pin.toml`` or ``LICENSE``;
- any name that starts with ``NOTICE`` (``NOTICE``, ``NOTICE.md`` and so on).

Such a file passes when one entry covers it:

- grc's own list, an ``[[own]]`` entry of the fleet inventory naming the
  path;
- a ``[[freeze]]`` entry of the fleet inventory whose ``installed-path``
  holds the path (whether the freeze binds or excludes the file is the
  byte-binding check, gate 113);
- an ``[[out-of-scope]]`` entry naming the path, or a directory entry ending
  in ``/**`` that holds it;
- a ``[[pin]]`` record of the pin records file, when that file exists, whose
  ``installed-path`` holds the path or whose ``installed-files`` table names
  it. Every ``[[pin]]`` record counts, whoever wrote it and whatever its
  state, so a held record written by posluns is never failed here; the
  record's own fields are left to the pin-record schema check.

Any other matched file is a finding: one ``ERROR:`` line on stdout naming
the path, then a count line, exit 1.

The fleet inventory is read only through the shared reader
``fleet_records.py`` in this directory, which validates its field lists; the
pin records file is parsed by the same reader. The file list comes from
``git ls-files`` run in the root, after the repository guard
``lint_common.require_own_git_dir`` confirms git reads the root's own
repository, so an untracked or gitignored file is never seen and git
variables pointing at another repository refuse. The gate reads no matched
file's content. It is offline and deterministic: it reads only the
repository's own files and git index, makes no network request, and uses the
standard library, ``fleet_records.py`` and ``lint_common.py`` alone.
``--root`` overrides the repository root; it exists for the gate-36
regression tests, which point it at a synthetic tree with its own git index.

Exit codes:

    0   every matched tracked file is covered by an entry.
    1   one or more findings, one ``ERROR:`` line each on stdout, then a
        count line.
    2   prerequisite failure: the fleet inventory is missing, a symbolic
        link, not a regular file, unreadable, not valid TOML or breaks its
        field list; the pin records file, when present, is a symbolic link,
        not a regular file, unreadable or not valid TOML, or its ``pin``
        value is not an array of tables; the repository guard refuses; git
        cannot list the tracked files or lists none; or the named root is not
        a directory.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)
import lint_common  # noqa: E402  (this file's own tools directory)

REPO_ROOT = Path(__file__).resolve().parents[4]

ARTEFACT_NAMES = ("SKILL.md", "plugin.json", "marketplace.json",
                  "PROVENANCE.md", "PIN.toml", "pin.toml", "LICENSE")
NOTICE_PREFIX = "NOTICE"
RESIDUAL = (
    "residual: only files git tracks are listed, so an untracked or "
    "gitignored artefact is not seen; names are matched exactly and with "
    "case, so a LICENSE.md, LICENCE, COPYING or lower-case spelling is not "
    "seen; a file covered by a [[freeze]] installed-path is not checked here "
    "for being bound or excluded (gate 113 checks that); a [[pin]] record's "
    "own fields are not checked here"
)


def is_artefact_name(rel: str) -> bool:
    """True when the file name of ``rel`` is one of the G5 names."""
    name = rel.rsplit("/", 1)[-1]
    return name in ARTEFACT_NAMES or name.startswith(NOTICE_PREFIX)


def _under(rel: str, base: str) -> bool:
    return rel.startswith(base + "/")


def tracked_files(root: Path) -> list[str]:
    """The files git tracks in ``root``; RecordError when they cannot be
    listed, when the guard refuses, or when the listing is empty."""
    refusal = lint_common.require_own_git_dir(root)
    if refusal is not None:
        raise fleet_records.RecordError(f"repository guard: {refusal}")
    try:
        proc = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                              capture_output=True, check=False)
    except OSError as exc:
        raise fleet_records.RecordError(
            f"git ls-files could not run: {exc.strerror or exc}") from None
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace").strip()
        raise fleet_records.RecordError(
            f"git ls-files exited {proc.returncode}: {detail}")
    names = proc.stdout.decode("utf-8", errors="surrogateescape").split("\0")
    listed = sorted({name for name in names if name})
    if not listed:
        raise fleet_records.RecordError(
            "git ls-files lists no tracked file, so nothing can be checked")
    return listed


def pin_coverage(data: dict) -> tuple[list[str], set[str]]:
    """The installed paths and installed files the ``[[pin]]`` records name.

    A record whose ``installed-path`` is missing or not a clean path covers
    no directory; one whose ``installed-files`` is not a table covers no
    file. Neither is a finding here: the record's fields belong to the
    pin-record schema check.
    """
    pins = data.get("pin", [])
    if not isinstance(pins, list) or not all(isinstance(p, dict) for p in pins):
        raise fleet_records.RecordError(f"{fleet_records.PINS_REL} [[pin]]: "
                                        f"must be an array of tables")
    paths: list[str] = []
    files: set[str] = set()
    for pin in pins:
        base = pin.get("installed-path")
        if isinstance(base, str) and base:
            try:
                paths.append(fleet_records.clean_rel(base, "installed-path"))
            except fleet_records.RecordError:
                pass
        installed = pin.get("installed-files")
        if isinstance(installed, dict):
            files.update(key for key in installed if isinstance(key, str))
    return paths, files


def classify_coverage(rel: str, inventory: dict, pin_paths: list[str],
                      pin_files: set[str]) -> str | None:
    """The kind of entry that covers ``rel``, or None when none does."""
    if any(entry["path"] == rel for entry in inventory["own"]):
        return "own"
    if any(_under(rel, freeze["installed-path"])
           for freeze in inventory["freeze"]):
        return "freeze"
    for entry in inventory["out-of-scope"]:
        path = entry["path"]
        if path.endswith(fleet_records.SUBTREE_SUFFIX):
            if _under(rel, path[:-len(fleet_records.SUBTREE_SUFFIX)]):
                return "out-of-scope"
        elif path == rel:
            return "out-of-scope"
    if rel in pin_files or any(_under(rel, base) for base in pin_paths):
        return "pin"
    return None


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet inventory completeness audit (gate 115): every "
                    "tracked SKILL.md, plugin.json, marketplace.json, "
                    "PROVENANCE.md, PIN.toml, pin.toml, LICENSE or NOTICE "
                    "file is on grc's own list or has a [[pin]], [[freeze]] "
                    "or [[out-of-scope]] entry."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the fleet records and the git index "
             "(default: this repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-inventory: {RESIDUAL}")
    try:
        if not root.is_dir():
            raise fleet_records.RecordError(
                f"--root {args.root!r} is not a directory")
        inventory = fleet_records.load_inventory(root)
        pins_present = fleet_records.classify(
            root, fleet_records.PINS_REL) != "missing"
        pin_paths: list[str] = []
        pin_files: set[str] = set()
        pin_count = 0
        if pins_present:
            pins = fleet_records.read_record(root, fleet_records.PINS_REL)
            pin_paths, pin_files = pin_coverage(pins)
            pin_count = len(pins.get("pin", []))
        listed = tracked_files(root)
    except fleet_records.RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: an input file cannot be classified or read ({exc})",
              file=sys.stderr)
        return 2
    matched = [rel for rel in listed if is_artefact_name(rel)]
    counts = {"own": 0, "freeze": 0, "out-of-scope": 0, "pin": 0}
    findings: list[str] = []
    for rel in matched:
        kind = classify_coverage(rel, inventory, pin_paths, pin_files)
        if kind is None:
            findings.append(f"{rel}: tracked {rel.rsplit('/', 1)[-1]} is not "
                            f"on grc's own list and has no [[pin]], "
                            f"[[freeze]] or [[out-of-scope]] entry")
        else:
            counts[kind] += 1
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} inventory finding(s).")
        return 1
    pins_text = (f"{fleet_records.PINS_REL} holds {pin_count} [[pin]] "
                 f"record(s)" if pins_present else
                 f"{fleet_records.PINS_REL} is absent, so no [[pin]] record "
                 f"was read")
    print(f"OK: {len(matched)} of {len(listed)} tracked file(s) carry an "
          f"artefact name and each has an entry: {counts['own']} on grc's own "
          f"list, {counts['freeze']} under a [[freeze]], "
          f"{counts['out-of-scope']} out of scope and {counts['pin']} under a "
          f"[[pin]]; {pins_text}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
