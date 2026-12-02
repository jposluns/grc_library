#!/usr/bin/env python3
"""Fleet review gate (gate 117; FR-PIN-1 gate G8, offline).

A version is relied on only after its passing review is recorded (r24
section 4e). For each record of grc's pin records file,
``.claude/skills/corpus-management/registers/fleet-pins.toml``, the gate
checks what the tree shows about its review and rejection entries. The pin
records file is created with the first pin record; until then the gate tracks
zero pin records, prints that count and passes. It prints the number of pin
records it tracks on every passing run.

A record is in use when it is checked as ordinary (its ``state`` is not
``held-reference`` or ``held-release``; a record with no state, or with any
other state, is checked as ordinary, so a typo cannot hide a record) and it
is not disabled. A record is disabled only when its whole ``disabled`` table
passes the shared reader's ``check_disabled``, the check gate 116 applies
(exactly ``cause``, ``utc`` and ``no-protection-lost``; a set cause with a
UTC and a nonempty no-protection-lost record), and its ``disabled.cause`` is
one of the four set causes (``withdrawal``, ``rejection``, ``urgent-fix``,
``several``); an empty, missing or unknown cause, or a table that fails that
check, counts as not disabled, so a malformed or incomplete disable never
hides a record.
For each record in use, a finding is one of:

- an ``ordinary`` record in use with no passing review for its version: no
  ``[[pin.review]]`` entry whose ``version`` equals the record's ``version``
  and whose ``outcome`` is ``pass``;
- a held record advanced without the advance's review: the same gap in a
  record that the tree shows was a held install advanced to an ordinary pin,
  because it is checked as ordinary yet carries a held install's fields
  (``written-by = "posluns"`` or a nonempty ``reference-sha256``); r24
  section 4e applies the review from the held install's first verified
  advance. A record gets this finding or the one above, never both;
- a version in use under a standing rejection without ``disabled.cause``
  naming it: a ``[[pin.rejection]]`` entry whose ``version`` equals the
  record's ``version`` and whose ``status`` is not ``cleared`` (a missing or
  unknown status counts as standing), on a record whose ``disabled.cause``
  is not set. r24 section 4e: a rejected release is disabled or left at
  once, and a disable for a rejection names it in ``disabled.cause``.

It never fails a held record while it is held (``held-reference`` or
``held-release``; the pin plan's E1 and E8, r24 section 4e: a held pre-rule
install loads without a review entry while it is held), nor a disabled record
(the pin plan's E11, a record whose complete ``disabled`` table sets a cause).

What the gate does not check, printed as its residual on every run: the
comparison against the base branch, which is gate G3 of the pin plan at its
step H5, so a held record advanced without its review is seen only as far as
the tree shows it; whether a doubt pull request is open, so a record whose
doubt pull request is open counts as in use until its disable reaches the
tree; whether a disabled record's cause names every standing rejection; and
the completeness of a review or rejection entry and the rule revision, which
are gate 116's.

The records are read only through the shared reader ``fleet_records.py`` in
this directory, which classifies each file by ``lstat`` before opening it and
carries the schema 10 constants. The gate reads the pin records file, when
present, and the checked-in section 9 copy ``fleet-register-mapping.toml``,
whose ``rule`` value (``FR-PIN-1 r24``) it names on every passing run. It is
offline and deterministic: it makes no network request and uses the standard
library and ``fleet_records.py`` alone. ``--root`` overrides the repository
root; it exists for the gate-36 regression tests, which point it at a
synthetic tree.

Exit codes:

    0   no pin records file, or every record in use has a passing review
        for its version and no standing rejection of it; the run prints the
        number of pin records tracked.
    1   one or more findings, one ``ERROR:`` line each on stdout, then a
        count line.
    2   prerequisite failure: the section 9 copy is missing, unreadable, a
        symbolic link, not a regular file, not valid TOML or breaks its field
        list; the pin records file, when present, is a symbolic link, not a
        regular file, unreadable or not valid TOML, or its ``pin`` value is
        missing or not an array of tables; or the named root is not a
        directory.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)

REPO_ROOT = Path(__file__).resolve().parents[4]

HELD_STATES = ("held-reference", "held-release")
SET_CAUSES = tuple(cause for cause in fleet_records.DISABLED_CAUSES if cause)
PASS = "pass"
CLEARED = "cleared"
HELD_WRITER = "posluns"
RESIDUAL = (
    "residual: the comparison against the base branch is not made here (it "
    "is gate G3 at step H5), so a held record advanced without its review is "
    "seen only as far as the tree shows it, as a record checked as ordinary "
    "that carries a held install's fields; whether a doubt pull request is "
    "open is not seen, so a record whose doubt pull request is open counts "
    "as in use until its disable reaches the tree; a disabled record is never "
    "failed, and whether its disabled.cause names every standing rejection is "
    "not checked; the completeness of review and rejection entries and the "
    "rule revision are checked by gate 116, not here"
)


def _entries(pin: dict, key: str) -> list[dict]:
    """The ``[[pin.<key>]]`` entries of one record; a value that is not an
    array of tables holds no usable entry (gate 116 reports its shape)."""
    value = pin.get(key, [])
    if not isinstance(value, list):
        return []
    return [entry for entry in value if isinstance(entry, dict)]


def is_disabled(pin: dict) -> bool:
    """A record is disabled only when its whole ``disabled`` table passes the
    shared reader's ``check_disabled`` (gate 116's check) and its cause is a
    set cause; a table that fails the check never exempts the record."""
    if "disabled" not in pin:
        return False
    try:
        disabled = fleet_records.check_disabled(pin["disabled"], "disabled")
    except fleet_records.RecordError:
        return False
    return disabled["cause"] in SET_CAUSES


def has_held_fields(pin: dict) -> bool:
    """The tree's only sign that a record checked as ordinary was a held
    install advanced to an ordinary pin: posluns as its writer, or the held
    compare target's ``reference-sha256`` still set."""
    reference = pin.get("reference-sha256")
    return (pin.get("written-by") == HELD_WRITER
            or (isinstance(reference, str) and reference != ""))


def review_findings(pin: dict) -> list[str]:
    """Findings for one record checked as ordinary and not disabled."""
    version = pin.get("version")
    shown = repr(version) if "version" in pin else "(none)"
    findings: list[str] = []
    passing = [entry for entry in _entries(pin, "review")
               if entry.get("outcome") == PASS
               and entry.get("version") == version]
    if not passing:
        if has_held_fields(pin):
            findings.append(
                f"held record advanced without the advance's review: the record "
                f"carries a held install's fields and no passing [[pin.review]] "
                f"for its version {shown}; the review applies from the first "
                f"verified advance (r24 section 4e)")
        else:
            findings.append(
                f"ordinary record in use with no passing [[pin.review]] for its "
                f"version {shown}; a version is relied on only after its passing "
                f"review is recorded (r24 section 4e)")
    standing = [entry for entry in _entries(pin, "rejection")
                if entry.get("version") == version
                and entry.get("status") != CLEARED]
    if standing:
        findings.append(
            f"version {shown} is in use under a standing [[pin.rejection]] "
            f"without disabled.cause naming it; a rejected release is disabled "
            f"or left at once (r24 section 4e)")
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet review gate (gate 117): every ordinary [[pin]] "
                    "record in use has a passing review for its version and "
                    "no standing rejection of it without a disable naming it; "
                    "held records while held and disabled records are never "
                    "failed."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the fleet records (default: this "
             "repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-review: {RESIDUAL}")
    try:
        if not root.is_dir():
            raise fleet_records.RecordError(
                f"--root {args.root!r} is not a directory")
        mapping = fleet_records.load_mapping(root)
        checked_rule = mapping["rule"]
        pins_present = fleet_records.classify(
            root, fleet_records.PINS_REL) != "missing"
        pins: list = []
        if pins_present:
            data = fleet_records.read_record(root, fleet_records.PINS_REL)
            pins = data.get("pin")
            if (not isinstance(pins, list)
                    or not all(isinstance(p, dict) for p in pins)):
                raise fleet_records.RecordError(
                    f"{fleet_records.PINS_REL} [[pin]]: must be an array of "
                    f"tables")
    except fleet_records.RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: an input file cannot be classified or read ({exc})",
              file=sys.stderr)
        return 2
    if not pins_present:
        print(f"OK: 0 pin record(s) tracked; {fleet_records.PINS_REL} is "
              f"absent until the first pin record, so no review is checked; "
              f"the checked-in rule is {checked_rule}.")
        return 0
    findings: list[str] = []
    held = disabled = in_use = 0
    for index, pin in enumerate(pins):
        if pin.get("state") in HELD_STATES:
            held += 1
            continue
        if is_disabled(pin):
            disabled += 1
            continue
        in_use += 1
        label = pin.get("artefact", "?")
        findings.extend(f"{fleet_records.PINS_REL}: [[pin]] {index + 1} "
                        f"({label}): {text}" for text in review_findings(pin))
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} review finding(s).")
        return 1
    print(f"OK: {len(pins)} pin record(s) tracked in {fleet_records.PINS_REL}: "
          f"{in_use} in use with a passing review of its version and no "
          f"standing rejection of it, {disabled} disabled record(s) and {held} "
          f"held record(s) not failed; the checked-in rule is {checked_rule}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
