#!/usr/bin/env python3
"""Fleet N6 dual withdrawal reading gate (gate 120; FR-PIN-1 gate G10, offline).

The build under check, ``fleet_withdrawal.py`` in this directory (pin plan step
H4, build step 8), is grc's withdrawal parser of the FR-PIN-1 pin plan's
section 7.2 (todo-ref-ok: pin plan section). Its step 10 is the N6 reading:
once need N6 lands, a row is withdrawn when its status is ``withdrawn`` or the
step 9 reading of its comment lines reads it so, never by the status alone (r24
section 5c). This gate runs that parser in N6 mode on the checked-in T10
fixture and fails the build on any deviation:

- a T10 row that the parser, in N6 mode, does not read withdrawn: a build
  that reads only the status fails on the row whose status is ``release``
  with a standing withdrawal line, and a build that reads only the comment
  lines fails on the row whose status is ``withdrawn`` with none;
- a T10 row line that the parser returns no row reading for;
- a parser that cannot read a case's group: it raises, finds no group, or
  returns a reading without the fields above.

The fixture is two checked-in files under
``.claude/skills/corpus-management/tests/fixtures/``: ``fleet-hashes-t10.txt``,
a synthetic posluns hashes.txt with one group per case, and
``fleet-hashes-t10.toml``, which names each case's group and the line numbers
of the rows that must read withdrawn. The checked-in cases are the pin plan's
T10: case a, a row whose status is ``withdrawn`` with no withdrawal or restore
line; and case b, a row whose status is ``release`` with a standing
withdrawal line in the row's exact form. T10 requires both to read withdrawn.

The gate runs on every run, not only when the parser changes: the pin plan's
"when the checker changes" cannot be expressed on the runner, the pre-commit
hook and the workflow without a path filter, so the run is unconditional (a
proposal of the build plan). It prints its residual on every run.

The fixture files and the parser are classified by ``lstat`` through the
shared reader ``fleet_records.py`` before they are opened; the expectations
file is parsed by that reader. The parser is loaded from the root's tools
directory, so ``--root`` points the gate at a synthetic tree whose parser may
be a stub; it exists for the gate-36 regression tests. The gate is offline
and deterministic: it makes no network request and writes nothing.

Exit codes:

    0   every T10 row read withdrawn in N6 mode; the run prints the counts it
        checked.
    1   one or more findings, one ``ERROR:`` line each on stdout, then a
        count line.
    2   prerequisite failure: the parser or a fixture file is missing, a
        symbolic link, not a regular file or unreadable; the parser cannot
        be loaded; the fixture text is not UTF-8; the expectations file is
        not valid TOML, breaks its field list, names no case, repeats a case
        name or project, or names a row line that is blank, a comment line
        or a section header; or the named root is not a directory.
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
HASHES_REL = FIXTURE_DIR_REL + "/fleet-hashes-t10.txt"
EXPECT_REL = FIXTURE_DIR_REL + "/fleet-hashes-t10.toml"
EXPECT_SCHEMA_VERSION = 1
EXPECT_TOP_FIELDS = ("schema-version", "case")
CASE_FIELDS = ("name", "project", "summary", "withdrawn-row-lines")
HEADER_PREFIX = "## "
PARSER_MODULE = "fleet_withdrawal_under_gate_120"
RESIDUAL = (
    "residual: the gate runs on every run, since running it only when the "
    "parser changes would need a path filter none of the runner, the "
    "pre-commit hook and the workflow has; it reads the parser only in N6 "
    "mode and only on the checked-in T10 fixture, never on a live "
    "hashes.txt, so a status-only reading of another shape is not seen; "
    "need N6 has not landed, so which mode a live run uses is not checked "
    "here; it checks each row's withdrawn reading only, and the malformed-"
    "line reports, near-miss reports and owner-report events are not "
    "compared here; the gate runs the parser code of the change it checks; "
    "it reads its fixture files at fixed paths and does not check that git "
    "tracks them, so an untracked fixture passes locally and exits 2 in CI"
)


class Case:
    """One checked-in T10 case: a group of the fixture and its rows."""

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


def is_row_shape(text: str) -> bool:
    """A line that is not blank, not a comment line and not a header."""
    return (bool(text.strip(" ")) and not text.startswith("#")
            and not text.startswith(HEADER_PREFIX))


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
        numbers = entry["withdrawn-row-lines"]
        if (not isinstance(numbers, list) or not numbers
                or not all(type(n) is int for n in numbers)
                or len(set(numbers)) != len(numbers)):
            raise fleet_records.RecordError(
                f"{where}: withdrawn-row-lines must be a nonempty list of "
                f"distinct line numbers")
        for number in numbers:
            if not 1 <= number <= len(lines) or not is_row_shape(
                    lines[number - 1]):
                raise fleet_records.RecordError(
                    f"{where}: line {number} of {HASHES_REL} is not a row line")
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


def check_case(parser, text: str, case: Case) -> tuple[list[str], list[str]]:
    """Findings for one case in N6 mode, and the status of each row read
    withdrawn."""
    try:
        reading = parser.read_group(text, case.project, n6_mode=True)
        if reading is None:
            return [f"the parser found no group ## {case.project}; the case "
                    f"cannot be read"], []
        rows = {row.line_no: (str(row.version), str(row.status),
                              bool(row.withdrawn))
                for row in reading.rows}
    except Exception as exc:  # any failure of the build under check
        return [f"the parser cannot read the case group "
                f"({type(exc).__name__}: {exc})"], []
    findings: list[str] = []
    statuses: list[str] = []
    for number in case.lines:
        if number not in rows:
            findings.append(f"line {number} is a T10 row and the parser "
                            f"returns no row reading for it")
            continue
        version, status, withdrawn = rows[number]
        if not withdrawn:
            findings.append(f"row {version} at line {number}, status {status}, "
                            f"reads not withdrawn in N6 mode; T10 requires "
                            f"withdrawn, by its status or by its comment lines")
            continue
        statuses.append(status)
    return findings, statuses


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet N6 dual withdrawal reading gate (gate 120): the "
                    "withdrawal parser, in N6 mode on the checked-in T10 "
                    "fixture, reads every T10 row withdrawn, by its status "
                    "or by its comment lines."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the parser and the T10 fixture "
             "(default: this repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-n6-reading: {RESIDUAL}")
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
    statuses: list[str] = []
    for case in cases:
        case_findings, case_statuses = check_case(build, text, case)
        statuses.extend(case_statuses)
        for finding in case_findings:
            findings.append(f"{HASHES_REL}: case {case.name}, group "
                            f"{case.project}, N6 mode on: {finding}")
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} N6 reading finding(s).")
        return 1
    by_status = sum(1 for status in statuses if status == "withdrawn")
    print(f"OK: {len(cases)} T10 case(s) of {HASHES_REL} read by {PARSER_REL} "
          f"({', '.join(case.name for case in cases)}), in N6 mode: "
          f"{len(statuses)} row(s) read withdrawn, as T10 requires: "
          f"{by_status} with status withdrawn and {len(statuses) - by_status} "
          f"with another status.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
