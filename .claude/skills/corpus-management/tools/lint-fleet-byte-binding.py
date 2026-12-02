#!/usr/bin/env python3
"""Fleet byte-binding audit (gate 114; FR-PIN-1 gate G2, offline).

Binds the bytes of every ``[[freeze]]`` entry of
``.claude/skills/corpus-management/registers/fleet-inventory.toml`` and, when
the pin records file ``fleet-pins.toml`` beside it exists, of every ordinary
``[[pin]]`` record in that file, read only through the shared reader
``fleet_records.py`` in this directory. For each freeze it compares the files
present under the freeze's ``installed-path`` in the working tree with the
freeze's ``files`` table, and for each ordinary pin record it compares the
files present under the record's ``installed-path`` with the record's
``installed-files`` table, both ways:

- a bound file whose SHA-256 differs from the value the record holds is a
  finding;
- a bound file that is missing from the tree is a finding (recorded on one
  side only);
- a file under the installed-path that the record does not bind (and, for a
  freeze, does not exclude) is a finding (present on one side only);
- a symbolic link or a non-regular entry (a FIFO, a socket, a device) under
  the installed-path is refused by ``lstat``, never followed or opened, and is
  a finding; so is an installed-path, or a directory on the way to it, that is
  a symbolic link or not a real directory.

These are the F33: cases of the pin plan. A path in a freeze's ``excluded``
table is accounted for: it is never an extra file and its bytes are never
compared (the grc-authored ``PROVENANCE.md`` of the vendored cleanlanguage
copy is excluded this way). A pin record has no excluded table, so every file
under its installed-path must be named in its ``installed-files``.

A pin record is bound when it is checked as ordinary, as gate 117 reads it:
its ``state`` is not ``held-reference`` or ``held-release``, so a record with
no state, or with any other state, is bound and a typo cannot hide a record.
A held-install record written by posluns under r24 section 8c is not bound
here; its record fields are a report under F30:, never a finding here. The
pin plan's E7 has G2 compare a held record's reference SHA-256, or the held
version's verified bytes, with the freeze and report a difference under
F30:, and the gate does so, report-only. It pairs each held record with the
freeze whose installed-path equals the record's, or else whose artefact
equals the record's, and compares the record's ``installed-files``, when it
is a nonempty table, which stand for the held version's verified bytes,
with the freeze's ``files``, path by path, both ways. The gate does not
verify those bytes against the register, which this offline gate does not
fetch. The record's ``reference-sha256`` is not comparable: neither r24 nor
the pin plan states the form of a reference SHA-256 (a digest of a
manifest, of an archive or of something else), so the gate computes no
reference SHA-256 of the freeze, reports the field as not comparable (form
not stated) when it is a nonempty string, and decides match or difference
on ``installed-files`` alone; a record whose bytes match the freeze is
reported as matching whatever its ``reference-sha256`` holds.

It prints one ``F30:`` line on standard output per held record: that the
record matches its freeze, each difference, or why nothing was compared (no
freeze pairs with it, or its ``installed-files`` holds no value to compare). A
difference never fails the record, never changes the exit code and is
never a prerequisite failure, since no gate fails on posluns's record.
The gate never fails on any other pin-record field, which gate 117 checks;
but an ordinary record whose ``installed-path`` is not a clean
repository-relative path, or whose ``installed-files`` is not a table of
paths under that installed-path to 64-character lowercase hexadecimal
SHA-256 values, cannot be bound, and that is a prerequisite failure (exit 2).
While the pin records file is absent, the gate binds the freeze entries only
and its passing line says so.

It has no environment, repository or private-store guard: a change to bound
bytes alone fails it in every checkout and on every surface (the G2 half of
the pin plan's T15 test). It is offline and deterministic: it reads only the
repository's own files, makes no network request, and uses the standard
library and ``fleet_records.py`` alone. It prints its stated residual on
every run. ``--root`` overrides the repository root it reads from; it exists for the gate-36 regression tests, which point it
at a synthetic tree.

Its reads of the files a freeze binds take their names from the register's
``[freeze.files]`` data, so no load-map declaration can cite them; its
``[[dynamic]]`` note in the cross-destination load map and the residual of
``lint-cross-destination-loads.py`` record them as undeclarable
register-data reads.

Exit codes:

    0   every bound file matches and no other file sits under an
        installed-path, with or without a pin records file; an F30: report
        on a held-install record does not change this.
    1   one or more findings, one ``ERROR:`` line each on stdout, then a
        count line.
    2   prerequisite failure: the inventory record is missing, unreadable, a
        symbolic link, not a regular file, not valid TOML or breaks its field
        list (the reader's checks); the pin records file, when present, is a
        symbolic link, not a regular file, unreadable or not valid TOML, or
        its ``pin`` value is missing or not an array of tables; an ordinary
        record's ``installed-path`` or ``installed-files`` cannot be bound;
        the named root is not a directory; or an entry under an
        installed-path cannot be listed or read.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import stat
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)

REPO_ROOT = Path(__file__).resolve().parents[4]

HELD_STATES = ("held-reference", "held-release")
RESIDUAL = (
    "residual: a held-install record is not bound; under F30: it is "
    "compared with the freeze of its installed-path, or of its artefact, "
    "by its installed-files alone, and a difference is reported and never "
    "failed; its reference-sha256 is not comparable and is not compared, "
    "since neither r24 nor the pin plan states the form of a reference "
    "SHA-256 (form not stated); its installed-files stand for the held "
    "version's verified bytes, which this offline gate does not verify "
    "against the register, since it does not fetch it"
)


def walk_installed(root: Path, base: str) -> dict[str, str]:
    """Every entry under ``base`` that is not a real directory, mapped to its
    ``lstat`` kind: ``"file"``, ``"symlink"`` or ``"other"``. Real
    directories are descended into; nothing is followed or opened."""
    entries: dict[str, str] = {}
    pending = [base]
    while pending:
        current = pending.pop()
        with os.scandir(root / current) as listing:
            names = sorted(entry.name for entry in listing)
        for name in names:
            rel = current + "/" + name
            mode = (root / rel).lstat().st_mode
            if stat.S_ISLNK(mode):
                entries[rel] = "symlink"
            elif stat.S_ISDIR(mode):
                pending.append(rel)
            elif stat.S_ISREG(mode):
                entries[rel] = "file"
            else:
                entries[rel] = "other"
    return entries


def tree_findings(root: Path, base: str, bound: dict[str, str],
                  excluded: dict[str, str] | None, label: str) -> list[str]:
    """The byte-binding findings for one installed-path ``base``: ``bound``
    maps each bound file to its recorded SHA-256, ``excluded`` holds the
    paths a freeze excludes (None for a pin record, which excludes nothing),
    and ``label`` names the record in each finding."""
    kind = fleet_records.classify(root, base)
    if kind.startswith("parent:"):
        return [f"{kind[len('parent:'):]}: symbolic link or not a real "
                f"directory on the way to installed-path {base} (refused, "
                f"never followed)"]
    if kind == "symlink":
        return [f"{base}: installed-path is a symbolic link (refused, never "
                f"followed)"]
    if kind == "missing":
        entries: dict[str, str] = {}
    elif stat.S_ISDIR((root / base).lstat().st_mode):
        entries = walk_installed(root, base)
    else:
        return [f"{base}: installed-path is not a real directory"]
    findings: list[str] = []
    for rel in sorted(set(bound) | set(entries)):
        entry = entries.get(rel)
        if entry == "symlink":
            findings.append(f"{rel}: symbolic link under installed-path {base} "
                            f"(refused, never followed)")
        elif entry == "other":
            findings.append(f"{rel}: not a regular file under installed-path "
                            f"{base} (refused by lstat, never opened)")
        elif rel not in bound:
            if excluded is None:
                findings.append(f"{rel}: under installed-path {base} but "
                                f"not bound by {label}")
            elif rel not in excluded:
                findings.append(f"{rel}: under installed-path {base} but "
                                f"neither bound nor excluded by {label}")
        elif entry is None:
            findings.append(f"{rel}: bound by {label} but missing")
        else:
            digest = hashlib.sha256((root / rel).read_bytes()).hexdigest()
            if digest != bound[rel]:
                findings.append(f"{rel}: SHA-256 {digest} differs from the "
                                f"{label} record {bound[rel]}")
    return findings


def freeze_findings(root: Path, freeze: dict) -> list[str]:
    """The byte-binding findings for one freeze the reader validated."""
    return tree_findings(root, freeze["installed-path"], freeze["files"],
                         freeze["excluded"], "[[freeze]]")


def held_report(number: int, pin: dict, freezes: list[dict]) -> tuple[str, str]:
    """The F30: report on one held-install record, the pin plan's E7: the
    record compared with the freeze it pairs with. Returns the report line
    and its outcome, ``match``, ``differ`` or ``none`` (nothing compared).
    It reads every record field by its type first and never raises, since
    no gate fails on posluns's record."""
    artefact = pin.get("artefact")
    name = artefact if isinstance(artefact, str) else "?"
    label = f"held-install record [[pin]] {number} ({name})"
    base = pin.get("installed-path")
    freeze = next((entry for entry in freezes if isinstance(base, str)
                   and entry["installed-path"] == base), None)
    if freeze is None:
        freeze = next((entry for entry in freezes if isinstance(artefact, str)
                       and entry["artefact"] == artefact), None)
    if freeze is None:
        return (f"F30: {label}: no [[freeze]] has its installed-path or its "
                f"artefact, so nothing is compared; reported only, never a "
                f"finding", "none")
    target = f"[[freeze]] {freeze['artefact']}"
    differences: list[str] = []
    reference = pin.get("reference-sha256")
    # Neither r24 nor the pin plan states the form of a reference SHA-256,
    # so the field is never compared and never decides the outcome.
    note = ("; reference-sha256 not comparable, form not stated"
            if isinstance(reference, str) and reference else "")
    installed = pin.get("installed-files")
    if not isinstance(installed, dict) or not installed:
        if note:
            return (f"F30: {label}: its installed-files holds no value to "
                    f"compare with {target}, and its reference-sha256 is not "
                    f"comparable, its form not stated, so nothing is "
                    f"compared; reported only, never a finding", "none")
        return (f"F30: {label}: neither its reference-sha256 nor its "
                f"installed-files holds a value to compare with {target}, so "
                f"nothing is compared; reported only, never a finding", "none")
    bound = freeze["files"]
    for rel in sorted(set(installed) | set(bound)):
        if rel not in installed:
            differences.append(f"{rel} is bound by the freeze and absent "
                               f"from its installed-files")
        elif rel not in bound:
            differences.append(f"{rel} is in its installed-files and not "
                               f"bound by the freeze")
        elif installed[rel] != bound[rel]:
            differences.append(f"{rel}: its installed-files SHA-256 "
                               f"{installed[rel]!r} differs from the "
                               f"freeze's {bound[rel]}")
    what = "installed-files compared" + note
    if differences:
        return (f"F30: {label} differs from {target} ({what}): "
                f"{'; '.join(differences)}; reported only, never a finding",
                "differ")
    return (f"F30: {label} matches {target} ({what}); reported only, "
            f"never a finding", "match")


def ordinary_pin_bindings(
        root: Path) -> tuple[bool, list[tuple[str, str, dict[str, str]]],
                             list[tuple[int, dict]]]:
    """Read the pin records file, when present, through the shared reader.

    Returns whether the file is present, the binding of each record checked
    as ordinary as (label, installed-path, installed-files), and each
    held-install record, which is not bound, with its one-based number.
    RecordError when the file or an ordinary record's binding fields cannot
    be read as a binding."""
    rel = fleet_records.PINS_REL
    if fleet_records.classify(root, rel) == "missing":
        return False, [], []
    data = fleet_records.read_record(root, rel)
    pins = data.get("pin")
    if not isinstance(pins, list) or not all(isinstance(p, dict) for p in pins):
        raise fleet_records.RecordError(f"{rel} [[pin]]: must be an array of "
                                        f"tables")
    bindings: list[tuple[str, str, dict[str, str]]] = []
    held: list[tuple[int, dict]] = []
    for index, pin in enumerate(pins):
        if pin.get("state") in HELD_STATES:
            held.append((index + 1, pin))
            continue
        where = f"{rel} [[pin]] {index + 1}"
        base = fleet_records.clean_rel(pin.get("installed-path"),
                                       where + ".installed-path")
        bound = pin.get("installed-files")
        if not isinstance(bound, dict):
            raise fleet_records.RecordError(
                f"{where}.installed-files: must be a table of path to "
                f"SHA-256; the record cannot be bound")
        for key, digest in bound.items():
            fleet_records.clean_rel(key, f"{where}.installed-files key")
            if not key.startswith(base + "/"):
                raise fleet_records.RecordError(
                    f"{where}.installed-files: {key!r} is outside the "
                    f"installed-path {base}")
            if (not isinstance(digest, str)
                    or not fleet_records.SHA256_FORM.fullmatch(digest)):
                raise fleet_records.RecordError(
                    f"{where}.installed-files: the value of {key!r} must be "
                    f"a 64-character lowercase hexadecimal SHA-256")
        label = (f"[[pin]] {index + 1} ({pin.get('artefact', '?')}) "
                 f"installed-files")
        bindings.append((label, base, bound))
    return True, bindings, held


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet byte-binding audit (gate 114): every [[freeze]] "
                    "and ordinary [[pin]] bound file matches its recorded "
                    "SHA-256 and no other file sits under an installed-path."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the fleet records (default: this "
             "repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-byte-binding: {RESIDUAL}")
    try:
        if not root.is_dir():
            raise fleet_records.RecordError(
                f"--root {args.root!r} is not a directory")
        inventory = fleet_records.load_inventory(root)
        pins_present, bindings, held = ordinary_pin_bindings(root)
        findings: list[str] = []
        for freeze in inventory["freeze"]:
            findings.extend(freeze_findings(root, freeze))
        for label, base, pin_bound in bindings:
            findings.extend(tree_findings(root, base, pin_bound, None, label))
        reports = [held_report(number, pin, inventory["freeze"])
                   for number, pin in held]
    except fleet_records.RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: an entry under an installed-path cannot be listed or "
              f"read ({exc})", file=sys.stderr)
        return 2
    for line, _ in reports:
        print(line)
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} byte-binding finding(s).")
        return 1
    bound = sum(len(freeze["files"]) for freeze in inventory["freeze"])
    excluded = sum(len(freeze["excluded"]) for freeze in inventory["freeze"])
    if pins_present:
        pin_files = sum(len(pin_bound) for _, _, pin_bound in bindings)
        compared = sum(1 for _, outcome in reports if outcome != "none")
        differ = sum(1 for _, outcome in reports if outcome == "differ")
        pins_text = (f"{len(bindings)} ordinary pin record(s) in "
                     f"{fleet_records.PINS_REL} binding {pin_files} file(s) "
                     f"and {len(held)} held-install record(s) not bound, "
                     f"{compared} of them compared with a freeze under F30: "
                     f"and {differ} with a difference reported")
    else:
        pins_text = (f"{fleet_records.PINS_REL} is absent, so no pin record "
                     f"is bound")
    print(f"OK: {len(inventory['freeze'])} freeze(s) binding {bound} file(s) "
          f"with {excluded} excluded path(s); {pins_text}; every bound file "
          f"matches and no other file sits under an installed-path.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
