#!/usr/bin/env python3
"""Fleet near-miss report gate (gate 119; FR-PIN-1 gate G9, offline).

The build under check, ``fleet_withdrawal.py`` in this directory (pin plan step
H4, build step 8), is grc's withdrawal parser of the FR-PIN-1 pin plan's
section 7.2 (todo-ref-ok: pin plan section). Its step 11 reports, as F5b, every
comment line of a group that holds "withdrawn" or "restored" in any letter case
and that it read as neither a valid nor a malformed line; the report changes no
decision (pin plan F5b row, a reading the plan marks inferred). This gate runs
that parser on the checked-in T9 fixture and fails the build on any deviation:

- a near-miss line of a case with no F5b report;
- a near-miss line with more than one F5b report (one report per distinct
  line, a line being told apart by its line number);
- an F5b report of a line that is not a near-miss line of the case;
- a near-miss line that changes a decision: the reading of the case's group
  differs from the reading of the same text with every near-miss line of
  the case blanked, where a reading's decisions are each row's withdrawn
  reading and the latest release (the r24 section 5b last-row reading);
- a parser that cannot read a case's group: it raises, finds no group,
  returns a reading without the fields above, or gives a near-miss line
  number that is not an integer.

Each case is read twice, with the parser's N6 mode off and on; a finding
seen in both modes is one line. The fixture is two checked-in files under
``.claude/skills/corpus-management/tests/fixtures/``: ``fleet-hashes-t9.txt``,
a synthetic posluns hashes.txt with one group per case, and
``fleet-hashes-t9.toml``, which names each case's group and the line numbers
of its near-miss lines. The checked-in cases are the pin plan's T9 (a), (b)
and (c): a ``# Withdrawn`` line with a capital W in a row's block; a
``# withdrawn`` line after the group's last row; and a ``RESTORED`` line
that names no row, after a valid withdrawal line it must not cancel.

The gate runs on every run, not only when the parser changes: the pin
plan's "when the checker changes" cannot be expressed on the runner, the
pre-commit hook and the workflow without a path filter, so the run is
unconditional (a proposal of the build plan). It prints its residual on
every run.

The gate reads its two fixture files at fixed paths under the root and does
not ask git whether they are tracked: an untracked fixture passes locally
and, absent from a fresh checkout, exits 2 in CI. That is a residual.

The fixture files and the parser are classified by ``lstat`` through the
shared reader ``fleet_records.py`` before they are opened; the expectations
file is parsed by that reader. The parser is loaded from the root's tools
directory, so ``--root`` points the gate at a synthetic tree whose parser
may be a stub; it exists for the gate-36 regression tests. The gate is
offline and deterministic: it makes no network request and writes nothing.

Exit codes:

    0   every case: each near-miss line reported exactly once, no other line
        reported, and no decision changed, in both N6 modes; the run prints
        the counts it checked.
    1   one or more findings, one ``ERROR:`` line each on stdout, then a
        count line.
    2   prerequisite failure: the parser or a fixture file is missing, a
        symbolic link, not a regular file or unreadable; the parser cannot
        be loaded; the fixture text is not UTF-8; the expectations file is
        not valid TOML, breaks its field list, names no case, repeats a case
        name or project, or names a near-miss line that is not a comment
        line holding one of the two words; or the named root is not a
        directory.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

# The gate writes nothing, so no bytecode cache is written for the reader or
# for the parser it loads.
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)

REPO_ROOT = Path(__file__).resolve().parents[4]

PARSER_REL = ".claude/skills/corpus-management/tools/fleet_withdrawal.py"
FIXTURE_DIR_REL = ".claude/skills/corpus-management/tests/fixtures"
HASHES_REL = FIXTURE_DIR_REL + "/fleet-hashes-t9.txt"
EXPECT_REL = FIXTURE_DIR_REL + "/fleet-hashes-t9.toml"
EXPECT_SCHEMA_VERSION = 1
EXPECT_TOP_FIELDS = ("schema-version", "case")
CASE_FIELDS = ("name", "project", "summary", "near-miss-lines")
NEAR_MISS_WORDS = ("withdrawn", "restored")
MODES = (False, True)
PARSER_MODULE = "fleet_withdrawal_under_gate_119"
RESIDUAL = (
    "residual: the gate runs on every run, since running it only when the "
    "parser changes would need a path filter none of the runner, the "
    "pre-commit hook and the workflow has; it reads the parser only on the "
    "checked-in T9 fixture, never on a live hashes.txt, so a near miss of "
    "another shape is not seen; an F5b report is read from the parser's "
    "near-miss list, which stands in for the stub 4g sink, and the delivery "
    "of a report is not checked; a distinct line is told apart by its line "
    "number, so two lines with the same text are two lines; a decision is "
    "each row's withdrawn reading and the latest release, and the "
    "malformed-line reports and owner-report events are not compared here; "
    "the gate runs the parser code of the change it checks; it reads its "
    "fixture files at fixed paths and does not check that git tracks them, "
    "so an untracked fixture passes locally and exits 2 in CI"
)


class Case:
    """One checked-in T9 case: a group of the fixture and its near misses."""

    def __init__(self, name: str, project: str, summary: str,
                 lines: tuple[int, ...]) -> None:
        self.name = name
        self.project = project
        self.summary = summary
        self.lines = lines


def _read_text(root: Path, rel: str) -> str:
    kind = fleet_records.classify(root, rel)
    if kind == "missing":
        raise fleet_records.RecordError(f"{rel}: missing")
    if kind == "symlink":
        raise fleet_records.RecordError(f"{rel}: symbolic link refused")
    if kind == "other":
        raise fleet_records.RecordError(
            f"{rel}: not a regular file (refused by lstat, never opened)")
    if kind.startswith("parent:"):
        raise fleet_records.RecordError(
            f"{kind[len('parent:'):]}: symbolic link or not a real directory "
            f"on the way to {rel}")
    try:
        raw = (root / rel).read_bytes()
    except OSError as exc:
        raise fleet_records.RecordError(f"{rel}: cannot be read ({exc})") from None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise fleet_records.RecordError(f"{rel}: not UTF-8 ({exc})") from None


def is_near_miss_shape(text: str) -> bool:
    """A comment line holding one of the two words in any letter case."""
    folded = text.casefold()
    return text.startswith("#") and any(word in folded for word in NEAR_MISS_WORDS)


def load_cases(root: Path, lines: list[str]) -> list[Case]:
    """Read and check the expectations file against the fixture's lines."""
    data = fleet_records.read_record(root, EXPECT_REL)
    if set(data) != set(EXPECT_TOP_FIELDS):
        raise fleet_records.RecordError(
            f"{EXPECT_REL}: top-level fields must be exactly "
            f"{', '.join(EXPECT_TOP_FIELDS)}")
    if data["schema-version"] != EXPECT_SCHEMA_VERSION:
        raise fleet_records.RecordError(
            f"{EXPECT_REL}: schema-version must be {EXPECT_SCHEMA_VERSION}")
    entries = data["case"]
    if (not isinstance(entries, list) or not entries
            or not all(isinstance(entry, dict) for entry in entries)):
        raise fleet_records.RecordError(
            f"{EXPECT_REL}: [[case]] must be a nonempty array of tables")
    cases: list[Case] = []
    for index, entry in enumerate(entries, start=1):
        where = f"{EXPECT_REL} [[case]] {index}"
        if set(entry) != set(CASE_FIELDS):
            raise fleet_records.RecordError(
                f"{where}: fields must be exactly {', '.join(CASE_FIELDS)}")
        for key in ("name", "project", "summary"):
            if not isinstance(entry[key], str) or not entry[key]:
                raise fleet_records.RecordError(
                    f"{where}: {key} must be a nonempty string")
        numbers = entry["near-miss-lines"]
        if (not isinstance(numbers, list) or not numbers
                or not all(type(n) is int for n in numbers)
                or len(set(numbers)) != len(numbers)):
            raise fleet_records.RecordError(
                f"{where}: near-miss-lines must be a nonempty list of distinct "
                f"line numbers")
        for number in numbers:
            if not 1 <= number <= len(lines) or not is_near_miss_shape(
                    lines[number - 1]):
                raise fleet_records.RecordError(
                    f"{where}: line {number} of {HASHES_REL} is not a comment "
                    f"line holding withdrawn or restored")
        cases.append(Case(entry["name"], entry["project"], entry["summary"],
                          tuple(sorted(numbers))))
    for key in ("name", "project"):
        values = [getattr(case, key) for case in cases]
        if len(set(values)) != len(values):
            raise fleet_records.RecordError(
                f"{EXPECT_REL}: two cases share a {key}")
    return cases


def load_parser(root: Path):
    """Load the root's parser as a fresh module, after an lstat check."""
    _read_text(root, PARSER_REL)
    sys.modules.pop(PARSER_MODULE, None)
    spec = importlib.util.spec_from_file_location(PARSER_MODULE, root / PARSER_REL)
    if spec is None or spec.loader is None:
        raise fleet_records.RecordError(f"{PARSER_REL}: cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # the build under check failed to load
        raise fleet_records.RecordError(
            f"{PARSER_REL}: cannot be loaded ({type(exc).__name__}: {exc})"
        ) from None
    if not callable(getattr(module, "read_group", None)):
        raise fleet_records.RecordError(f"{PARSER_REL}: has no read_group")
    return module


def decisions(reading) -> tuple:
    """Each row's withdrawn reading and the latest release of a reading."""
    rows = tuple((row.line_no, row.version, bool(row.withdrawn))
                 for row in reading.rows)
    latest = reading.latest
    return rows, (None if latest is None else (latest.line_no, latest.version))


def _show_latest(latest) -> str:
    return "none" if latest is None else f"{latest[1]} at line {latest[0]}"


def check_case(parser, text: str, lines: list[str], case: Case,
               n6_mode: bool) -> tuple[list[str], int]:
    """Findings for one case in one N6 mode, and the rows compared."""
    blanked = list(lines)
    for number in case.lines:
        blanked[number - 1] = ""
    try:
        reading = parser.read_group(text, case.project, n6_mode=n6_mode)
        control = parser.read_group("\n".join(blanked), case.project,
                                    n6_mode=n6_mode)
        if reading is None or control is None:
            return [f"the parser found no group ## {case.project}; the case "
                    f"cannot be read"], 0
        reports = [(miss.line_no, miss.text) for miss in reading.near_misses]
        # The line numbers are the parser's output, not validated input: each
        # must be an int before the set and the dict lookup below hash it, so
        # a parser reading of another type is this finding, not a traceback.
        for number, _ in reports:
            if type(number) is not int:
                return [f"the parser gives the near-miss line number "
                        f"{number!r}, of type {type(number).__name__} and not "
                        f"an integer; the case cannot be read"], 0
        seen, unchanged = decisions(reading), decisions(control)
    except Exception as exc:  # any failure of the build under check
        return [f"the parser cannot read the case group "
                f"({type(exc).__name__}: {exc})"], 0
    findings: list[str] = []
    expected = {number: lines[number - 1] for number in case.lines}
    for number, line in expected.items():
        count = reports.count((number, line))
        if count == 0:
            findings.append(f"line {number} is a near-miss line and has no "
                            f"F5b report: {line!r}")
        elif count > 1:
            findings.append(f"line {number} has {count} F5b reports; exactly "
                            f"one per distinct line is required")
    unexpected = sorted({number for number, line in reports
                         if expected.get(number) != line})
    for number in unexpected:
        findings.append(f"an F5b report names line {number}, which is not a "
                        f"near-miss line of the case")
    if seen != unchanged:
        changed = [f"row {version} at line {line_no} reads "
                   f"{'withdrawn' if now else 'not withdrawn'} with the "
                   f"near-miss lines and "
                   f"{'withdrawn' if before else 'not withdrawn'} without them"
                   for (line_no, version, now), (_, _, before)
                   in zip(seen[0], unchanged[0]) if now != before]
        if len(seen[0]) != len(unchanged[0]):
            changed.append(f"{len(seen[0])} row(s) are read with the near-miss "
                           f"lines and {len(unchanged[0])} without them")
        if seen[1] != unchanged[1]:
            changed.append(f"the latest is {_show_latest(seen[1])} with the "
                           f"near-miss lines and {_show_latest(unchanged[1])} "
                           f"without them")
        findings.append("a near-miss line changes a decision: "
                        + "; ".join(changed))
    return findings, len(seen[0])


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet near-miss report gate (gate 119): the withdrawal "
                    "parser, on the checked-in T9 fixture, reports each "
                    "near-miss line exactly once as F5b and lets none of them "
                    "change a decision."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the parser and the T9 fixture "
             "(default: this repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-near-miss: {RESIDUAL}")
    try:
        if not root.is_dir():
            raise fleet_records.RecordError(
                f"--root {args.root!r} is not a directory")
        text = _read_text(root, HASHES_REL)
        lines = text.split("\n")
        cases = load_cases(root, lines)
        build = load_parser(root)
    except fleet_records.RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: an input file cannot be classified or read ({exc})",
              file=sys.stderr)
        return 2
    findings: list[str] = []
    rows = 0
    for case in cases:
        modes: dict[str, list[str]] = {}
        for n6_mode in MODES:
            case_findings, case_rows = check_case(build, text, lines, case,
                                                  n6_mode)
            rows += case_rows
            for finding in case_findings:
                modes.setdefault(finding, []).append("on" if n6_mode else "off")
        for finding, seen_in in modes.items():
            findings.append(f"{HASHES_REL}: case {case.name}, group "
                            f"{case.project}, N6 mode {' and '.join(seen_in)}: "
                            f"{finding}")
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} near-miss finding(s).")
        return 1
    near = sum(len(case.lines) for case in cases)
    print(f"OK: {len(cases)} T9 case(s) of {HASHES_REL} read by {PARSER_REL} "
          f"({', '.join(case.name for case in cases)}), in N6 mode off and on: "
          f"{near} near-miss line(s), each with exactly one F5b report and no "
          f"other line reported; {rows} row reading(s) and {2 * len(cases)} "
          f"latest reading(s) unchanged with the near-miss lines blanked.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
