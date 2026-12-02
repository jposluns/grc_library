#!/usr/bin/env python3
"""Fleet owner-report step gate (gate 121; FR-PIN-1 gate G11, offline).

The build under check is grc's owner-report step: the owner-report events,
their drain and the withdrawal parser's step 6a in the library
``fleet_owner_report.py`` in this directory (pin plan step H4, build step
11a), over the withdrawal parser ``fleet_withdrawal.py``. The pin plan's gate
table fails a build that, on T14, does not produce one owner-report event per
malformed line and per disable cause, or does not drain. This gate runs the
library's T14 check, ``t14_findings``, on the checked-in T14 fixture with the
library's stub owner channel and stub 4g sink, offline, in a temporary
directory that it creates and removes, and fails the build on any deviation:

- a T14 deviation that the library's check reports for the build: T14 (a),
  with no owner channel, one event per malformed line, standing or cancelled,
  and one per disable cause, every event undelivered and each malformed line
  handed to the 4g sink once; (b) a second run adds none; (c) with a stub
  channel all are sent, oldest first; (d) a further run sends none; (e) with
  one send failing, that event stays undelivered and is sent at the next run;
- a T14 check that cannot run on the build: the library's step 6a, drain or
  check raises, or the check returns no list of deviations;
- a parser reading of the T14 group that differs from the fixture's case
  data: the malformed lines read, with their cancelled flags, are not the
  lines the case data names, or the parser finds no group or raises. The
  library's check counts the events it expects from the parser's own reading,
  so this pins that count to the fixture;
- an event set unlike the case data's own statement of the events T14
  expects, the gate's independent oracle: the gate runs the library's
  ``run`` itself, with its own stub owner channel and stub 4g sink and its
  own clock, on a fresh log in a second temporary directory, and compares
  the malformed-line events its sink receives at the first run, with no
  owner channel, and the events its channel is offered at the next run, in
  order and oldest first, with the ``[[expected-event]]`` list of the case
  data; a further run must offer none. It covers T14 (b) and (e) itself
  too: a second run with no owner channel must hand its sink nothing and
  leave the number of events in the log unchanged, and each failure mode
  runs on its own fresh log in the same directory, with one failing send
  each: on the first, the gate's own failing channel raises on the third
  event offered, the disable-cause event; on the second, it returns no
  reference on the second event offered; the library counts both as
  failed sends. A drain that stops at its failed send, leaving the later
  events undelivered for the next run, meets T14 (e) as well as one that
  goes on past it, since each log has one failing send, so gate 121 does
  not check the library's reading that the drain goes on past a failed
  send; the library's own regression test
  ``test_t14_e_failed_send_sent_at_next_run`` checks it.

  After run (d) the gate runs the library once more on the first log, with
  no owner channel, over a re-fetch of the fixture that it builds itself: a
  comment line inserted first, which moves every malformed line down one, a
  restore line of its row inserted after each standing malformed line,
  which cancels it, and the fetch UTC a day later, so the fetch SHA-256
  changes too. The parser must read the moved lines, each cancelled, and,
  since the library's event identity leaves out the line number, the
  cancelled flag and the fetch, that run must hand the sink nothing and add
  no event to the log. The run is left out when the parser misreads the
  fixture itself, which is already a finding. No other change of the
  fetched file is checked against the identity.

  After every run the gate reads the oracle's log through the reader of
  the library checked in beside this gate, ``read_log``, and a log that
  reader refuses is a finding: a log the library calls malformed, an event
  line under a sequence number an earlier event line has, a delivery of an
  unknown event, a second delivery, or a line outside the library's record
  schema. The gate then scans the log's lines itself, independent of any
  library's reader and of the record kinds any library names: it ignores
  empty lines and refuses a non-empty line that is not a JSON object, a
  line whose record kind is not one of the two the gate fixes,
  ``owner-report`` and ``owner-report-delivery``, since an oracle log holds
  only the library's own event and delivery lines, a line whose sequence
  number is not a positive integer, an event line under a sequence number
  an earlier event line has, a delivery line of an event no earlier event
  line records, and a second delivery line of one event; and it refuses a
  log whose event lines' sequence numbers are not exactly those of the
  events the reader returns: an event line whose sequence number the
  reader does not return, an event the reader returns under a sequence
  number no event line holds, or one the reader returns twice. So an
  event recorded again under a new sequence number and hidden by the
  reader is a finding. It also refuses a log with an event line whose
  delivery state, UTC or reference, ``state``, ``delivered-utc`` and
  ``channel-ref``, is missing or is not the library's ``UNDELIVERED``,
  an empty text and an empty text, checked from the log's lines alone,
  whatever the reader returns, since a delivery is recorded only on its
  delivery line, a delivered event's event line included; and a log in
  which an event the reader returns differs from its event line in a
  field other than those three, by JSON value and type or by a field
  one holds and the other lacks, or from the log's lines in those
  three, which must be delivered with the delivery line's UTC and
  reference exactly when a delivery line delivers it and undelivered
  otherwise; each finding names the line and the field. So, within the
  three boundaries that follow, an event line rewritten on disk under a
  reader that returns remembered bodies is a finding, a delivered
  event's included, and so is a delivery the reader reports that no
  delivery line records, one folded into its event line with its
  delivery line removed included, or one a delivery line records that
  the reader does not report. The three boundaries: a delivery line's
  fields other than record, seq, delivered-utc and channel-ref are not
  compared; the library's reader runs before the gate's scan, so a
  reader that rewrites the log is compared against bytes it chose; and
  equivalent JSON rewrites (whitespace, key order or another encoding
  of the same value) are not byte-level append-only violations. In this
  repository the library beside the gate is
  the library under check, so a change that loosens its reader can widen
  what the gate accepts in the other ways that reader refuses, though not
  past the gate's own scan.
  Each event the reader returns must hold every field of the library's
  record schema, ``EVENT_LINE_FIELDS``, with the value the schema requires
  of it, its ``record`` field the gate's own ``owner-report``, not a kind
  the library names; the gate has one rule per field and exits 2 when a
  field of that
  schema has no rule. Each event logged delivered must carry the reference
  that a send of the gate's own channel on that log returned for it, and
  each event such a send returned a reference for must be logged
  delivered, so delivered means sent, event by event; a run after the
  first must add no event to the log. Every event a reading of a log held
  must be in the next reading under its sequence number, with every field
  as it was, its delivery state, UTC and reference set once from
  undelivered: the log is append-only, so a run that removes an event's
  lines or rewrites its body, a retried event's included, is a finding.
  Each run with a gate channel must
  offer the log's undelivered events oldest first, each once and each
  unchanged from the log, and a working channel all of them, so a
  duplicate or an extra copy of an event is a finding. The event whose
  send failed must carry a case-defined payload the case data states, and
  must be undelivered in the log with the same sequence number and
  case-defined payload; the next run must offer it again to a working
  channel of the gate, and the log must then hold no undelivered event.
  The case-defined payload of an event is its kind's ``[[expected-event]]``
  fields, among them a disable cause's finding, the case data's fetch UTC
  and the SHA-256 of the fixture bytes; the sequence number is the log's
  own. The expected count and identities come from the checked-in case
  data, never from the library under check, so a library whose drain or
  step 6a drifts together with its own T14 check still fails, and so does
  a library, with its own check reporting nothing, whose drain drops a
  failed send, logs a send that returned no reference as delivered, offers
  a failed event again with another payload, the disable cause's finding
  included, offers a corrupted or a second copy of it, logs as delivered
  an event it never sent, removes or rewrites an event it logged, or adds
  an event again for a moved, cancelled or re-fetched line.

The fixture is two checked-in files under
``.claude/skills/corpus-management/tests/fixtures/``: ``fleet-hashes-t14.txt``,
a synthetic posluns hashes.txt with hash-shaped digests, and
``fleet-hashes-t14.toml``, the case data: the group, the fetch UTC, the line
numbers of the malformed lines and of the cancelled ones, the disables, and
the expected events: their count and, in creation order, each event's kind,
register project and identity (for a malformed line its row, line number,
exact text and cancelled flag; for a disable cause its release, cause and
finding).

The gate runs on every run, not only when the library changes: the pin plan's
"when the checker changes" cannot be expressed on the runner, the pre-commit
hook and the workflow without a path filter, so the run is unconditional (a
proposal of the build plan). It prints its residual on every run.

The gate reads its two fixture files at fixed paths under the root and does
not ask git whether they are tracked: an untracked fixture passes locally
and, absent from a fresh checkout, exits 2 in CI. That is a residual.

The library, the parser and the fixture files are classified by ``lstat``
through the shared reader ``fleet_records.py`` before they are opened; the
case data is parsed by that reader. The library is loaded from the root's
tools directory, and the parser it imports from that directory too, so
``--root`` points the gate at a synthetic tree whose library or parser may be
a stub; it exists for the gate-36 regression tests. The gate is offline and
deterministic: it makes no network request and writes only the event logs of
the T14 check and of its oracle, each in its own temporary directory, which
it removes; the oracle writes three logs in its directory, one for runs (a)
to (d) and a fresh one for each failure mode of run (e).

Exit codes:

    0   the T14 check reports no deviation and the parser reads the
        malformed lines the case data names; the run prints the counts it
        checked.
    1   one or more findings, one ``ERROR:`` line each on stdout, then a
        count line.
    2   prerequisite failure: the library, the parser or a fixture file is
        missing, a symbolic link, not a regular file or unreadable; the
        library cannot be loaded or lacks a name the gate calls; the fixture
        text is not UTF-8; the case data is not valid TOML, breaks its field
        list, names a malformed line outside the fixture or a cancelled line
        that is not a malformed line, names a disable cause that is not
        one arriving cause, states an expected-event count other than the
        number of its expected events, or holds an expected event whose
        ``kind`` is not one of its two kind strings (an array or a table
        included) or that is outside its kind's field list; the library's
        record schema names a field the gate has no rule for, or the gate
        has a rule for a field outside that schema; or the named root is
        not a directory.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

# The gate writes no bytecode cache for the reader, the library or the parser.
sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)
# The library's own event-log reader and record schema, from the library
# checked in beside this gate, not the build under check: the gate reads
# every oracle log through this reader alone. In this repository's root it
# is the root's library itself.
import fleet_owner_report as log_library  # noqa: E402  (same directory)

REPO_ROOT = Path(__file__).resolve().parents[4]

TOOLS_REL = ".claude/skills/corpus-management/tools"
LIBRARY_REL = TOOLS_REL + "/fleet_owner_report.py"
PARSER_REL = TOOLS_REL + "/fleet_withdrawal.py"
PARSER_MODULE = "fleet_withdrawal"
FIXTURE_DIR_REL = ".claude/skills/corpus-management/tests/fixtures"
HASHES_REL = FIXTURE_DIR_REL + "/fleet-hashes-t14.txt"
CASE_REL = FIXTURE_DIR_REL + "/fleet-hashes-t14.toml"
CASE_SCHEMA_VERSION = 3
CASE_FIELDS = ("schema-version", "project", "fetch-utc", "malformed-lines",
               "cancelled-lines", "disable", "expected-events", "expected-event")
DISABLE_FIELDS = ("register-project", "release", "cause", "finding")
# The fields of each expected event of the case data, by kind: the gate's
# oracle compares exactly these fields of each event the library produces.
EXPECTED_FIELDS = {
    "malformed-line": ("kind", "register-project", "row", "line-no", "line",
                       "cancelled"),
    "disable-cause": ("kind", "register-project", "release", "cause",
                      "finding"),
}
UTC_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
ORACLE_LOG = "gate-121-oracle.log.jsonl"
ORACLE_LOG_RAISE = "gate-121-oracle-e-raise.log.jsonl"
ORACLE_LOG_NO_REF = "gate-121-oracle-e-no-reference.log.jsonl"
# The one-based offer the gate's failing channel fails in each T14 (e) run,
# each on its own fresh log with one failing send: it raises on the third
# offer, the disable-cause event, and returns no reference on the second.
# The library counts both as a failed send.
ORACLE_FAIL_ON = 3
ORACLE_NO_REF_ON = 2
# The gate's own re-fetch of the fixture: this comment line goes first, and
# a restore line, this prefix and the row, goes after each standing
# malformed line; the re-fetch is fetched a day after the case data's fetch.
REFETCH_COMMENT = "# gate 121 re-fetch: every later line moves down one"
RESTORE_PREFIX = "# restored "
REFETCH_DELAY = timedelta(days=1)
# The record kinds of the event log, fixed here and not taken from any
# library: the gate's own scan of each oracle log refuses a line of any
# other kind, and the record rule requires EVENT_LINE of each event.
EVENT_LINE = "owner-report"
DELIVERY_LINE = "owner-report-delivery"
# The fields of an event that a delivery sets once; every other field of an
# event stays as it was written.
DELIVERY_STATE_FIELDS = ("state", "delivered-utc", "channel-ref")
# The event fields, besides its kind's expected fields, whose values the case
# data defines: the fetch UTC it states and the SHA-256 of the fixture bytes.
FETCH_FIELDS = ("fetch-utc", "fetch-sha256")
EVENT_CAUSES = tuple(cause for cause in fleet_records.DISABLED_CAUSES
                     if cause not in ("", "several"))
LIBRARY_MODULE = "fleet_owner_report_under_gate_120"
LIBRARY_NAMES = ("t14_findings", "malformed_line_events", "drain", "read_log",
                 "run", "Disable", "StubOwnerChannel", "Stub4gSink")
RESIDUAL = (
    "residual: G11 ships as a stub; it runs only the T14 check on the "
    "checked-in fixture, with the stub owner channel and the stub 4g sink, "
    "offline, in a temporary directory; no owner report is sent or "
    "delivered and nothing writes the live log fleet-pins.log.jsonl, so "
    "residual OR stays unmet until H5, which brings the real owner channel "
    "once the owner answers OQ-O part (b) and live event writing from a "
    "real run; the gate runs on every run, since running it only when the "
    "library changes would need a path filter none of the runner, the "
    "pre-commit hook and the workflow has; four of the library's readings "
    "are inferred, given by neither r24 nor the pin plan; gate 121 checks "
    "three of them: the event identity by which each event is added once, "
    "a disable-cause event naming one arriving cause, and the 4g sink "
    "receiving a malformed line at the run that first adds its event; of "
    "the identity it checks only that a second run over the same fetch "
    "adds no event and that one run over the gate's own re-fetch, which "
    "moves every malformed line, cancels each standing one and changes the "
    "fetch UTC and SHA-256, adds none, and no other change of the fetched "
    "file; the fourth, the drain going on past a failed send, gate 121 "
    "does not check, since each failure mode runs on its own log with one "
    "failing send and a drain that stops at its failed send passes, and "
    "only the library's own regression test "
    "test_t14_e_failed_send_sent_at_next_run checks it; the value rules of "
    "the library's record schema, which the gate checks, are inferred too: "
    "an empty delivery UTC and channel reference while an event is "
    "undelivered, line-no and occurrence 0, cancelled false and an empty "
    "row, line and reason for a disable-cause event, and an empty release, "
    "cause and finding for a malformed-line event; the check runs the "
    "library code of the change it checks, and the gate's oracle checks "
    "that code against the events the case data states and against the "
    "library's record schema, reading each log through the reader of the "
    "library checked in beside the gate, which in this repository is the "
    "library under check, so a change that loosens that reader can widen "
    "what the gate accepts, except what the gate's own scan of each log's "
    "lines refuses whatever record kinds the library names: the scan "
    "ignores empty lines and refuses a non-empty line that is not a JSON "
    "object, a line whose record kind is not one of the two the gate fixes "
    "or whose sequence number is not a positive integer, an event line "
    "under a sequence number an earlier event line has, a delivery of an "
    "unknown event, a second delivery, and a log whose event lines' "
    "sequence numbers are not exactly those of the events the reader "
    "returns, so an event recorded again under a new sequence number and "
    "hidden by the reader fails, a log with an event line whose state, "
    "delivered-utc or channel-ref is missing or is not undelivered, an "
    "empty text and an empty text, checked from the log's lines alone, "
    "since a delivery is recorded only on its delivery line, a delivered "
    "event's event line included, and a log in which an event the reader "
    "returns differs from its event line in a field other than its "
    "delivery state, UTC and reference, or from the log's lines in those "
    "three, which must be delivered with the delivery line's UTC and "
    "reference exactly when a delivery line delivers it and undelivered "
    "otherwise, so, within the three boundaries that follow, an event "
    "line rewritten on disk under a reader that returns remembered "
    "bodies fails, a delivered event's included, and so does a delivery "
    "the reader reports that no delivery line records, one folded into "
    "its event line with its delivery line removed included, or one a "
    "delivery line records that the reader does not report; the three "
    "boundaries: a delivery line's fields other than record, seq, "
    "delivered-utc and channel-ref are not compared; the library's "
    "reader runs before the gate's scan, so a reader that rewrites the "
    "log is compared against bytes it chose; and equivalent JSON "
    "rewrites (whitespace, key order or another encoding of the same "
    "value) are not byte-level append-only violations; it "
    "reads its fixture files at fixed "
    "paths and does not check that git tracks them, so an untracked fixture "
    "passes locally and exits 2 in CI"
)


class Case:
    """The checked-in T14 case data."""

    def __init__(self, project: str, fetch_utc: str, malformed: tuple[int, ...],
                 cancelled: frozenset, disables: tuple[tuple[str, ...], ...],
                 expected: tuple[dict, ...]) -> None:
        self.project = project
        self.fetch_utc = fetch_utc
        self.malformed = malformed
        self.cancelled = cancelled
        self.disables = disables
        self.expected = expected


def _read_bytes(root: Path, rel: str) -> bytes:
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
        return (root / rel).read_bytes()
    except OSError as exc:
        raise fleet_records.RecordError(f"{rel}: cannot be read ({exc})") from None


def _read_text(root: Path, rel: str) -> str:
    raw = _read_bytes(root, rel)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise fleet_records.RecordError(f"{rel}: not UTF-8 ({exc})") from None


def _nonempty_text(value: object, where: str) -> str:
    if not isinstance(value, str) or not value:
        raise fleet_records.RecordError(f"{where}: must be a nonempty string")
    return value


def _line_numbers(value: object, where: str, count: int) -> tuple[int, ...]:
    if (not isinstance(value, list)
            or not all(type(number) is int for number in value)
            or len(set(value)) != len(value)):
        raise fleet_records.RecordError(
            f"{where}: must be a list of distinct line numbers")
    for number in value:
        if not 1 <= number <= count:
            raise fleet_records.RecordError(
                f"{where}: line {number} is not a line of {HASHES_REL}")
    return tuple(sorted(value))


def load_case(root: Path, count: int) -> Case:
    """Read and check the T14 case data against the fixture's line count."""
    data = fleet_records.read_record(root, CASE_REL)
    if set(data) != set(CASE_FIELDS):
        raise fleet_records.RecordError(
            f"{CASE_REL}: top-level fields must be exactly {', '.join(CASE_FIELDS)}")
    if data["schema-version"] != CASE_SCHEMA_VERSION:
        raise fleet_records.RecordError(
            f"{CASE_REL}: schema-version must be {CASE_SCHEMA_VERSION}")
    project = _nonempty_text(data["project"], f"{CASE_REL} project")
    fetch_utc = _nonempty_text(data["fetch-utc"], f"{CASE_REL} fetch-utc")
    if not fleet_records.UTC_FORM.fullmatch(fetch_utc):
        raise fleet_records.RecordError(
            f"{CASE_REL} fetch-utc: not a UTC time of the form YYYY-MM-DDTHH:MM:SSZ")
    malformed = _line_numbers(data["malformed-lines"], f"{CASE_REL} malformed-lines",
                              count)
    cancelled = _line_numbers(data["cancelled-lines"], f"{CASE_REL} cancelled-lines",
                              count)
    if not set(cancelled) <= set(malformed):
        raise fleet_records.RecordError(
            f"{CASE_REL} cancelled-lines: every cancelled line must be one of "
            f"the malformed-lines")
    entries = data["disable"]
    if not isinstance(entries, list) or not all(isinstance(entry, dict)
                                                for entry in entries):
        raise fleet_records.RecordError(
            f"{CASE_REL}: [[disable]] must be an array of tables")
    disables = []
    for index, entry in enumerate(entries, start=1):
        where = f"{CASE_REL} [[disable]] {index}"
        if set(entry) != set(DISABLE_FIELDS):
            raise fleet_records.RecordError(
                f"{where}: fields must be exactly {', '.join(DISABLE_FIELDS)}")
        values = tuple(_nonempty_text(entry[key], f"{where} {key}")
                       for key in DISABLE_FIELDS)
        if values[2] not in EVENT_CAUSES:
            raise fleet_records.RecordError(
                f"{where} cause: must be one of {', '.join(EVENT_CAUSES)}")
        disables.append(values)
    expected = _expected_events(data, count)
    return Case(project, fetch_utc, malformed, frozenset(cancelled), tuple(disables),
                expected)


def _expected_events(data: dict, count: int) -> tuple[dict, ...]:
    """The case data's expected events, the gate's oracle, checked against
    their stated count and their kind's field list."""
    stated = data["expected-events"]
    if type(stated) is not int or stated < 0:
        raise fleet_records.RecordError(
            f"{CASE_REL} expected-events: must be a non-negative integer")
    entries = data["expected-event"]
    if not isinstance(entries, list) or not all(isinstance(entry, dict)
                                                for entry in entries):
        raise fleet_records.RecordError(
            f"{CASE_REL}: [[expected-event]] must be an array of tables")
    if len(entries) != stated:
        raise fleet_records.RecordError(
            f"{CASE_REL} expected-events: {stated} is not the number of "
            f"[[expected-event]] entries ({len(entries)})")
    expected = []
    for index, entry in enumerate(entries, start=1):
        where = f"{CASE_REL} [[expected-event]] {index}"
        kind = entry.get("kind")
        # The kind is read as a string before the table lookup, so an array
        # or a table there is this prerequisite failure and not a traceback.
        fields = EXPECTED_FIELDS.get(kind) if isinstance(kind, str) else None
        if fields is None:
            raise fleet_records.RecordError(
                f"{where} kind: must be one of {', '.join(EXPECTED_FIELDS)}")
        if set(entry) != set(fields):
            raise fleet_records.RecordError(
                f"{where}: fields must be exactly {', '.join(fields)}")
        for key in fields:
            value = entry[key]
            if key == "line-no":
                if type(value) is not int or not 1 <= value <= count:
                    raise fleet_records.RecordError(
                        f"{where} line-no: must be a line number of {HASHES_REL}")
            elif key == "cancelled":
                if type(value) is not bool:
                    raise fleet_records.RecordError(
                        f"{where} cancelled: must be true or false")
            else:
                _nonempty_text(value, f"{where} {key}")
        if entry["kind"] == "disable-cause" and entry["cause"] not in EVENT_CAUSES:
            raise fleet_records.RecordError(
                f"{where} cause: must be one of {', '.join(EVENT_CAUSES)}")
        expected.append(dict(entry))
    return tuple(expected)


def _load(root: Path, rel: str, name: str):
    """Load the root's file at ``rel`` as the fresh module ``name``, entered
    in ``sys.modules`` so that an import of that name finds it."""
    sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location(name, root / rel)
    if spec is None or spec.loader is None:
        raise fleet_records.RecordError(f"{rel}: cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # the build under check failed to load
        sys.modules.pop(name, None)
        raise fleet_records.RecordError(
            f"{rel}: cannot be loaded ({type(exc).__name__}: {exc})") from None
    return module


def load_library(root: Path):
    """Load the root's parser, then the root's library, which imports that
    parser, as fresh modules after an lstat check of both."""
    _read_bytes(root, PARSER_REL)
    _read_bytes(root, LIBRARY_REL)
    _load(root, PARSER_REL, PARSER_MODULE)
    module = _load(root, LIBRARY_REL, LIBRARY_MODULE)
    for name in LIBRARY_NAMES:
        if getattr(module, name, None) is None:
            raise fleet_records.RecordError(f"{LIBRARY_REL}: has no {name}")
    parser = getattr(module, PARSER_MODULE, None)
    if not callable(getattr(parser, "read_group", None)):
        raise fleet_records.RecordError(
            f"{LIBRARY_REL}: its {PARSER_MODULE} has no read_group")
    return module


def _describe(lines: list[tuple[int, bool]]) -> str:
    if not lines:
        return "none"
    return ", ".join(f"{number} (cancelled)" if cancelled else str(number)
                     for number, cancelled in lines)


def parser_findings(library, text: str, case: Case) -> list[str]:
    """The parser's malformed-line reading of the T14 group, compared with
    the case data."""
    try:
        reading = library.fleet_withdrawal.read_group(text, case.project,
                                                      n6_mode=False)
        if reading is None:
            return [f"the parser found no group ## {case.project}; the T14 "
                    f"group cannot be read"]
        read = [(int(line.line_no), bool(line.cancelled))
                for line in reading.malformed]
    except Exception as exc:  # any failure of the build under check
        return [f"the parser cannot read the T14 group "
                f"({type(exc).__name__}: {exc})"]
    expected = [(number, number in case.cancelled) for number in case.malformed]
    if read != expected:
        return [f"the parser reads the malformed lines {_describe(read)}, and "
                f"the T14 case data names {_describe(expected)}; T14 expects one "
                f"owner-report event for each named line"]
    return []


def t14_run(library, hashes: bytes, case: Case) -> tuple[list[str], list[tuple[int, int]]]:
    """Run the library's T14 check in a temporary directory that is removed
    afterwards; return its deviations and, per event log it wrote, the
    number of events and of delivered events."""
    with tempfile.TemporaryDirectory(prefix="lint-fleet-owner-report-") as work:
        workdir = Path(work)
        try:
            disables = tuple(library.Disable(*values) for values in case.disables)
            deviations = library.t14_findings(
                hashes, case.project, disables, workdir=workdir,
                fetch_utc=case.fetch_utc, step6a=library.malformed_line_events,
                drain_fn=library.drain)
            if not isinstance(deviations, list) or not all(
                    isinstance(item, str) for item in deviations):
                return ["the T14 check returned no list of deviations"], []
            logs = []
            for path in sorted(workdir.iterdir()):
                events = library.read_log(path)
                logs.append((len(events), sum(1 for event in events
                                              if event.get("state") == "delivered")))
        except Exception as exc:  # any failure of the build under check
            return [f"the T14 check cannot run on the build "
                    f"({type(exc).__name__}: {exc})"], []
    return list(deviations), logs


class OracleChannel:
    """The gate's own stub owner channel: it sends nothing anywhere, records
    a copy of each event offered, and returns a reference naming its
    ``tag`` and the offer's number, so each reference is the gate's own and
    names the send that returned it."""

    def __init__(self, tag: str) -> None:
        self.tag = tag
        self.offered: list[dict] = []
        self.sends: list[tuple[dict, str]] = []

    def _reference(self) -> str:
        ref = f"gate-121-{self.tag}-{len(self.offered)}"
        self.sends.append((self.offered[-1], ref))
        return ref

    def send(self, event: dict) -> str:
        self.offered.append(dict(event))
        return self._reference()


class OracleFailingChannel(OracleChannel):
    """The gate's own failing stub owner channel: it records a copy of each
    event offered and fails the one offer whose one-based number is
    ``fail_on``, by raising when ``raises`` is true and else by returning
    no reference; either is a failed send."""

    def __init__(self, tag: str, fail_on: int, raises: bool) -> None:
        super().__init__(tag)
        self.fail_on = fail_on
        self.raises = raises

    def send(self, event: dict) -> str | None:
        self.offered.append(dict(event))
        if len(self.offered) == self.fail_on:
            if self.raises:
                raise ConnectionError("gate 121 oracle channel: send refused")
            return None
        return self._reference()


def _is_utc(value: object) -> bool:
    return isinstance(value, str) and bool(fleet_records.UTC_FORM.fullmatch(value))


def _is_text(value: object) -> bool:
    return isinstance(value, str) and bool(value)


def _is_number(value: object, least: int) -> bool:
    return type(value) is int and value >= least


def _by_kind(malformed: tuple, disable: tuple):
    """A field rule that depends on the event's kind: each side is a test
    of the value and the requirement it states."""
    def rule(value: object, record: dict, fetch: dict) -> str | None:
        test, need = (malformed if record.get("kind") == "malformed-line"
                      else disable)
        return None if test(value) else need
    return rule


def _by_state(delivered: tuple, undelivered: tuple):
    """A field rule that depends on the event's delivery state."""
    def rule(value: object, record: dict, fetch: dict) -> str | None:
        test, need = (delivered if record.get("state") == log_library.DELIVERED
                      else undelivered)
        return None if test(value) else need
    return rule


def _fixed(key: str, what: str):
    """A field rule: the value is the fetch field ``key`` of one of the
    oracle's fetches, the case data's first, then the gate's re-fetch once
    it has run; ``fetch`` maps each key to that tuple of values."""
    def rule(value: object, record: dict, fetch: dict) -> str | None:
        wants = fetch[key]
        if isinstance(value, str) and value in wants:
            return None
        need = f"{what} {wants[0]!r}"
        if len(wants) > 1:
            need += f" or the gate's re-fetch value {wants[1]!r}"
        return need
    return rule


UTC_NEED = "a UTC time of the form YYYY-MM-DDTHH:MM:SSZ"
TEXT = (_is_text, "a nonempty text")
EMPTY = (lambda value: value == "", "'' for its kind or state")
# What the library's record schema requires of each field of an event as
# the library's reader returns it, the delivery state applied: each rule
# takes the value, the event and the case data's fetch fields, and returns
# the requirement the value breaks, or None. The gate checks every field of
# the library's EVENT_LINE_FIELDS by its rule and refuses to run (exit 2)
# when a field of that schema has no rule here or a rule names no field of
# it, so no field of the schema goes unchecked.
FIELD_RULES = {
    "record": lambda value, record, fetch: (
        None if value == EVENT_LINE else repr(EVENT_LINE)),
    "seq": lambda value, record, fetch: (
        None if _is_number(value, 1) else "a positive integer"),
    "created-utc": lambda value, record, fetch: (
        None if _is_utc(value) else UTC_NEED),
    "state": lambda value, record, fetch: (
        None if value in (log_library.UNDELIVERED, log_library.DELIVERED)
        else "'undelivered' or 'delivered'"),
    "delivered-utc": _by_state((_is_utc, UTC_NEED + " once delivered"), EMPTY),
    "channel-ref": _by_state((_is_text, "a nonempty reference once delivered"),
                             EMPTY),
    "kind": lambda value, record, fetch: (
        None if isinstance(value, str) and value in EXPECTED_FIELDS
        else "one of malformed-line, disable-cause"),
    "register-project": lambda value, record, fetch: (
        None if _is_text(value) else "a nonempty text"),
    "row": _by_kind(TEXT, EMPTY),
    "release": _by_kind(EMPTY, TEXT),
    "line": _by_kind(TEXT, EMPTY),
    "line-no": _by_kind((lambda value: _is_number(value, 1), "a line number"),
                        (lambda value: type(value) is int and value == 0,
                         "0 for its kind")),
    "occurrence": _by_kind((lambda value: _is_number(value, 1),
                            "a positive integer"),
                           (lambda value: type(value) is int and value == 0,
                            "0 for its kind")),
    "cancelled": _by_kind((lambda value: type(value) is bool, "true or false"),
                          (lambda value: value is False, "false for its kind")),
    "reason": _by_kind(TEXT, EMPTY),
    "cause": _by_kind(EMPTY, (lambda value: isinstance(value, str)
                              and value in EVENT_CAUSES,
                              "one of " + ", ".join(EVENT_CAUSES))),
    "finding": _by_kind(EMPTY, TEXT),
    "fetch-utc": _fixed("fetch-utc", "the case data's fetch UTC"),
    "fetch-sha256": _fixed("fetch-sha256", "the SHA-256 of the fixture bytes"),
}


def schema_gaps() -> str:
    """How the gate's field rules and the library's record schema differ,
    or an empty text when each field of the schema has one rule."""
    schema = tuple(log_library.EVENT_LINE_FIELDS)
    unchecked = [field for field in schema if field not in FIELD_RULES]
    stray = [field for field in FIELD_RULES if field not in schema]
    if not unchecked and not stray:
        return ""
    return (f"{LIBRARY_REL}: the record schema EVENT_LINE_FIELDS and the "
            f"gate's field rules differ: no rule for "
            f"{', '.join(unchecked) or 'none'}; a rule outside the schema for "
            f"{', '.join(stray) or 'none'}")


def _record_problem(record: dict, fetch: dict) -> str:
    """How ``record`` breaks the library's record schema, or an empty
    text: the first field missing, not in the schema, or whose value the
    schema does not allow."""
    schema = tuple(log_library.EVENT_LINE_FIELDS)
    missing = [field for field in schema if field not in record]
    extra = sorted(str(field) for field in record if field not in schema)
    if missing or extra:
        return (f"fields outside the library's record schema (missing "
                f"{', '.join(missing) or 'none'}; not in the schema "
                f"{', '.join(extra) or 'none'})")
    for field in schema:
        need = FIELD_RULES[field](record[field], record, fetch)
        if need is not None:
            return (f"{field} {record[field]!r}, where the library's record "
                    f"schema requires {need}")
    return ""


class LogRefused(Exception):
    """The library's reader refuses an oracle log."""


def _key(seq: object) -> str:
    """A sequence number as a hashable key, whatever its JSON type."""
    return json.dumps(seq, sort_keys=True, default=repr)


def scan_lines(path: Path) -> str:
    """The gate's own scan of the log's lines, independent of any library's
    reader: empty lines are ignored; the first non-empty line that is not a
    JSON object, whose record kind is neither EVENT_LINE nor DELIVERY_LINE,
    whatever kinds the library names, or whose sequence number is not a
    positive integer, an event line under a sequence number an earlier
    event line has, a delivery line of an event no earlier event line
    records, or a second delivery line of one event; or an empty text. A
    log that is absent holds no line. An oracle log holds only the lines
    the library's event log writes, so a line of any other kind is refused,
    not skipped."""
    return _scan(path)[0]


def _scan(path: Path) -> tuple[str, dict[str, tuple[int, int]],
                               dict[str, tuple[int, dict, int, dict | None]]]:
    """The scan of ``scan_lines``, with, when the scan refuses nothing,
    the line number and sequence number of each event line, by
    sequence-number key, and, by the same key, the line number and
    fields of each event line with the line number and fields of the
    delivery line that delivers its event, or 0 and None when no
    delivery line does; empty mappings when the scan refuses the log.
    Each event line's fields are kept whole, so ``reader_field_mismatch``
    checks its delivery state, UTC and reference from these lines alone;
    of a delivery line only ``record`` and ``seq`` are checked here and
    only ``delivered-utc`` and ``channel-ref`` are compared there, so its
    other fields are not compared. Each line is read as JSON, so an
    equivalent JSON rewrite of a line (whitespace, key order or another
    encoding of the same value) is not seen. ``LogBook.read`` scans the
    log after the library's reader has read it, so a reader that rewrites
    the log is compared against bytes it chose."""
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return "", {}, {}
    if not stat.S_ISREG(info.st_mode):
        return "the log is not a regular file", {}, {}
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return f"the log cannot be read ({type(exc).__name__})", {}, {}
    events: dict[str, tuple[int, int]] = {}
    bodies: dict[str, tuple[int, dict]] = {}
    deliveries: dict[str, tuple[int, dict]] = {}
    for number, line in enumerate(text.split("\n"), start=1):
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            entry = None
        if not isinstance(entry, dict):
            return f"line {number} is not a JSON object", {}, {}
        kind = entry.get("record")
        if kind not in (EVENT_LINE, DELIVERY_LINE):
            return (f"line {number} has record kind {kind!r}, which is "
                    f"neither {EVENT_LINE!r} nor {DELIVERY_LINE!r}"), {}, {}
        seq = entry.get("seq")
        if type(seq) is not int or seq < 1:
            return (f"line {number} has sequence number {seq!r}, which "
                    f"is not a positive integer"), {}, {}
        if kind == EVENT_LINE:
            if _key(seq) in events:
                return (f"line {number} records event {seq!r} a second "
                        f"time"), {}, {}
            events[_key(seq)] = (number, seq)
            bodies[_key(seq)] = (number, entry)
        else:
            if _key(seq) not in events:
                return (f"line {number} delivers event {seq!r}, which no "
                        f"earlier event line records"), {}, {}
            if _key(seq) in deliveries:
                return (f"line {number} delivers event {seq!r} a second "
                        f"time"), {}, {}
            deliveries[_key(seq)] = (number, entry)
    lines = {key: (number, entry) + deliveries.get(key, (0, None))
             for key, (number, entry) in bodies.items()}
    return "", events, lines


def reader_mismatch(event_lines: dict[str, tuple[int, int]],
                    records: list[dict]) -> str:
    """The first way the events the library's reader returns differ, by
    sequence number, from the log's event lines as ``_scan`` found them:
    an event the reader returns twice, an event it returns under a
    sequence number no event line holds, or an event line whose sequence
    number it does not return; or an empty text. So an event recorded
    again under a new sequence number, which a reader hides, is refused.
    It compares sequence numbers only; ``reader_field_mismatch``, which
    ``LogBook.read`` runs after it, compares each returned event's
    fields with its event line and delivery line."""
    returned: set[str] = set()
    for record in records:
        seq = record.get("seq")
        if _key(seq) in returned:
            return f"the library's reader returns event {seq!r} twice"
        if _key(seq) not in event_lines:
            return (f"the library's reader returns an event under sequence "
                    f"number {seq!r}, which no event line of the log holds")
        returned.add(_key(seq))
    for key, (number, seq) in sorted(event_lines.items(),
                                     key=lambda item: item[1][0]):
        if key not in returned:
            return (f"line {number} records event {seq}, which the library's "
                    f"reader does not return")
    return ""


def _shown(entry: dict, field: str) -> str:
    """A field of a line or of a returned event, as a finding names it."""
    if field in entry:
        return f"{field} {entry[field]!r}"
    return f"no {field}"


def _same(left: dict, right: dict, field: str) -> bool:
    """Whether two mappings hold ``field`` alike: both lack it, or both
    hold it with the same JSON value of the same JSON type."""
    if (field in left) != (field in right):
        return False
    return field not in left or _key(left[field]) == _key(right[field])


def reader_field_mismatch(
        lines: dict[str, tuple[int, dict, int, dict | None]],
        records: list[dict]) -> str:
    """The first way the log's lines as ``_scan`` found them break the
    delivery record, or an event the library's reader returns differs
    from them. First, from the lines alone and whatever the reader
    returns, in line order: an event line whose ``DELIVERY_STATE_FIELDS``,
    its delivery state, UTC and reference, are not the library's
    ``UNDELIVERED``, an empty text and an empty text, by JSON value and
    type, a missing field included, since a delivery is recorded only on
    its delivery line, a delivered event's event line included. Then the
    events in the reader's order and the fields of each in sorted order:
    a field other than those three that the event line and the event do
    not hold alike, by JSON value and type or because one holds it and
    the other lacks it; then, when a delivery line delivers the event, a
    state other than the library's ``DELIVERED`` or a delivery UTC or
    reference other than that line's, and, when none does, a delivery
    state, UTC or reference other than the event line's own, which the
    first check holds undelivered and empty; or an empty text. Each
    finding names the line, the event line or the delivery line, and the
    field. ``LogBook.read`` runs it after ``reader_mismatch``, so an
    event under a sequence number no event line holds is that check's
    finding and is skipped here. So a reader that returns remembered
    bodies for an event line rewritten on disk, a delivered event's
    included, reports a delivery that no delivery line records, one
    folded into its event line with its delivery line removed included,
    or does not report one that a delivery line records is refused. A
    delivery line's fields other than ``record``, ``seq``,
    ``delivered-utc`` and ``channel-ref`` are not compared; the lines
    are those ``_scan`` read after the reader ran, so a reader that
    rewrites the log is compared against bytes it chose; and fields are
    compared by JSON value, so an equivalent JSON rewrite is not
    refused."""
    blank = {"state": log_library.UNDELIVERED, "delivered-utc": "",
             "channel-ref": ""}
    for number, entry, _, _ in sorted(lines.values(),
                                      key=lambda item: item[0]):
        for field in DELIVERY_STATE_FIELDS:
            if not _same(blank, entry, field):
                return (f"line {number} records {_shown(entry, field)} of "
                        f"event {entry.get('seq')!r}, where an event line "
                        f"records {_shown(blank, field)}, a delivery being "
                        f"recorded only on its delivery line")
    for record in records:
        seq = record.get("seq")
        found = lines.get(_key(seq))
        if found is None:
            continue
        number, entry, delivery_number, delivery = found
        fields = (set(entry) | set(record)) - set(DELIVERY_STATE_FIELDS)
        for field in sorted(fields, key=str):
            if not _same(entry, record, field):
                return (f"line {number} records {_shown(entry, field)} of "
                        f"event {seq!r}, where the library's reader returns "
                        f"{_shown(record, field)}")
        if delivery is None:
            for field in DELIVERY_STATE_FIELDS:
                if not _same(entry, record, field):
                    return (f"line {number} records {_shown(entry, field)} "
                            f"of event {seq!r} and no line delivers it, "
                            f"where the library's reader returns "
                            f"{_shown(record, field)}")
            continue
        want = {"state": log_library.DELIVERED}
        want.update({field: delivery[field]
                     for field in ("delivered-utc", "channel-ref")
                     if field in delivery})
        for field in DELIVERY_STATE_FIELDS:
            if not _same(want, record, field):
                what = (f", so its state is {want[field]!r}"
                        if field == "state"
                        else f" with {_shown(want, field)}")
                return (f"line {delivery_number} delivers event {seq!r}"
                        f"{what}, where the library's reader returns "
                        f"{_shown(record, field)}")
    return ""


def _read_log(path: Path) -> list[dict]:
    """The log at ``path`` as the library's own reader reads it, and only
    so: LogRefused when that reader refuses it, named by its file name."""
    try:
        records = log_library.read_log(path)
    except Exception as exc:  # the reader's refusal is its own decision
        raise LogRefused(f"{type(exc).__name__}: "
                         f"{str(exc).replace(str(path), path.name)}") from None
    return [dict(record) for record in records]


class LogBook:
    """One oracle log, read after each run through the library's reader
    alone, with the references the gate's channels returned for each
    sequence number on it. Each finding is reported once per log."""

    def __init__(self, path: Path, fetch: dict) -> None:
        self.path = path
        self.fetch = {key: (value,) for key, value in fetch.items()}
        self.sent: dict[int, set[str]] = {}
        self.records: list[dict] | None = []
        self.reported: set[str] = set()

    def note(self, channel: OracleChannel) -> None:
        """Record the references the channel's sends returned."""
        for event, ref in channel.sends:
            seq = event.get("seq")
            if type(seq) is int:
                self.sent.setdefault(seq, set()).add(ref)

    def allow(self, fetch: dict) -> None:
        """Allow the fetch fields of a further fetch, the gate's re-fetch."""
        self.fetch = {key: self.fetch[key] + (fetch[key],) for key in self.fetch}

    def undelivered(self) -> list[dict] | None:
        """The undelivered events of the last reading, None if refused."""
        if self.records is None:
            return None
        return [record for record in self.records
                if record.get("state") == log_library.UNDELIVERED]

    def _report(self, stage: str, text: str, findings: list[str]) -> None:
        if text not in self.reported:
            self.reported.add(text)
            findings.append(f"oracle T14 {stage}: {text}")

    def read(self, stage: str, findings: list[str], *,
             adds: bool = False) -> list[dict] | None:
        """Read the log through the library's reader and check it: the
        gate's own scan of its lines, the sequence numbers of the events the
        reader returns against those of its event lines
        (``reader_mismatch``), each event line's delivery state, UTC and
        reference against undelivered and empty, from the lines alone,
        each event the reader returns against its event line, field by
        field, and its delivery state, UTC and reference against its
        delivery line, or its event line when no delivery line delivers
        it (``reader_field_mismatch``), each event against the record
        schema,
        each delivery against the gate's sends, every event of the last
        reading kept unchanged but for its delivery and, unless ``adds``, no
        event added since the last reading. Return its events, or None when
        the reader or the scan refuses it. The reader runs before the scan,
        so a reader that rewrites the log is compared against bytes it
        chose; a delivery line's fields other than ``record``, ``seq``,
        ``delivered-utc`` and ``channel-ref`` are not compared; and lines
        are compared by JSON value, so equivalent JSON rewrites are not
        byte-level append-only violations."""
        before = self.records
        try:
            records = _read_log(self.path)
        except LogRefused as exc:
            self._report(stage, f"the library's reader refuses the log the "
                         f"run left ({exc})", findings)
            self.records = None
            return None
        scanned, event_lines, lines = _scan(self.path)
        if not scanned:
            scanned = reader_mismatch(event_lines, records)
        if not scanned:
            scanned = reader_field_mismatch(lines, records)
        if scanned:
            self._report(stage, f"the gate's own scan of the log's lines, "
                         f"independent of the library's reader, refuses the "
                         f"log the run left: {scanned}", findings)
            self.records = None
            return None
        for record in records:
            problem = _record_problem(record, self.fetch)
            seq = record.get("seq")
            if problem:
                self._report(stage, f"the log's {_label(record)}, sequence "
                             f"number {seq!r}, has {problem}", findings)
            elif (record["state"] == log_library.DELIVERED
                  and record["channel-ref"] not in self.sent.get(seq, ())):
                self._report(stage, f"the log holds {_label(record)}, sequence "
                             f"number {seq}, delivered with channel reference "
                             f"{record['channel-ref']!r}, which no send of the "
                             f"gate's channel returned for it; delivered "
                             f"means sent", findings)
            elif record["state"] == log_library.UNDELIVERED and seq in self.sent:
                self._report(stage, f"the log holds {_label(record)}, sequence "
                             f"number {seq}, undelivered, though a send of the "
                             f"gate's channel returned "
                             f"{', '.join(sorted(self.sent[seq]))} for it",
                             findings)
        if before is not None:
            for text in _history_problems(before, records):
                self._report(stage, text, findings)
        if before is not None and not adds:
            known = {record.get("seq") for record in before}
            new = [record for record in records if record.get("seq") not in known]
            if new:
                self._report(stage, f"the run added {_labels(new)} to the log; "
                             f"the case data expects none added", findings)
        self.records = records
        return records


def _history_problems(before: list[dict], records: list[dict]) -> list[str]:
    """How ``records`` fail to keep each event of ``before``: an event
    removed, or a field changed other than its delivery state, UTC and
    reference set once from undelivered. The log is append-only."""
    now = {_key(record.get("seq")): record for record in records}
    problems = []
    for old in before:
        seq = old.get("seq")
        new = now.get(_key(seq))
        if new is None:
            problems.append(f"the run removed {_label(old)}, sequence number "
                            f"{seq!r}, from the log; the log is append-only "
                            f"and keeps every event")
            continue
        for key in sorted(set(old) | set(new), key=str):
            if (key in DELIVERY_STATE_FIELDS
                    and old.get("state") == log_library.UNDELIVERED):
                continue
            if old.get(key) != new.get(key):
                problems.append(f"the run changed {key} of {_label(old)}, "
                                f"sequence number {seq!r}, from "
                                f"{old.get(key)!r} to {new.get(key)!r}; the "
                                f"log is append-only and keeps each event "
                                f"as it was written")
                break
    return problems


def _offer_findings(stage: str, offered: list[dict], before: list[dict],
                    full: bool) -> list[str]:
    """One finding when a run's offers to a gate channel are not the log's
    undelivered events ``before`` the run, oldest first, each once and each
    unchanged, or, with ``full`` (a working channel), not all of them."""
    for index, offer in enumerate(offered, start=1):
        seq = offer.get("seq")
        if index > len(before):
            return [f"oracle T14 {stage}: offer {index} to the gate's channel, "
                    f"{_label(offer)} with sequence number {seq!r}, is an extra "
                    f"offer: the log held {len(before)} undelivered event(s) "
                    f"before the run, each to be offered once"]
        want = before[index - 1]
        if seq != want["seq"]:
            return [f"oracle T14 {stage}: offer {index} to the gate's channel "
                    f"has sequence number {seq!r}, where the next undelivered "
                    f"event, oldest first, is {_label(want)} with sequence "
                    f"number {want['seq']}"]
        for key in sorted(set(want) | set(offer), key=str):
            if offer.get(key) != want.get(key):
                return [f"oracle T14 {stage}: offer {index} to the gate's "
                        f"channel, sequence number {seq}, has {key} "
                        f"{offer.get(key)!r}, where the log holds "
                        f"{want.get(key)!r}"]
    if full and len(offered) < len(before):
        return [f"oracle T14 {stage}: the gate's working channel was offered "
                f"{len(offered)} of the {len(before)} undelivered event(s) in "
                f"the log"]
    return []


class OracleSink:
    """The gate's own stub 4g sink: it records a copy of each report."""

    def __init__(self) -> None:
        self.reports: list[dict] = []

    def report(self, event: dict) -> None:
        self.reports.append(dict(event))


def oracle_clock(start: str):
    """The gate's own deterministic clock: ``start``, then one second later
    at each call."""
    moment = datetime.strptime(start, UTC_FORMAT).replace(tzinfo=timezone.utc)
    calls = [0]

    def clock() -> str:
        calls[0] += 1
        return (moment + timedelta(seconds=calls[0])).strftime(UTC_FORMAT)

    return clock


def _label(event: dict) -> str:
    kind = event.get("kind")
    if kind == "malformed-line":
        cancelled = " (cancelled)" if event.get("cancelled") is True else ""
        return f"line {event.get('line-no')}{cancelled}"
    if kind == "disable-cause":
        return f"disable {event.get('cause')} {event.get('release')}"
    return f"an event of kind {kind!r}"


def _labels(events: list[dict]) -> str:
    return ", ".join(_label(event) for event in events) or "none"


def _compare(stage: str, what: str, events: list[dict],
             expected: list[dict]) -> list[str]:
    """One finding when ``events`` differ from ``expected`` in number,
    order or any field the case data states, else none."""
    if [_label(event) for event in events] != [_label(event) for event in expected]:
        return [f"oracle T14 {stage}: {what} {_labels(events)}; the case data "
                f"expects {_labels(expected)}"]
    for index, (event, want) in enumerate(zip(events, expected), start=1):
        for key in sorted(want):
            if event.get(key) != want[key]:
                return [f"oracle T14 {stage}: event {index} ({_label(want)}) has "
                        f"{key} {event.get(key)!r}; the case data expects "
                        f"{want[key]!r}"]
    return []


def oracle_findings(library, hashes: bytes, case: Case) -> list[str]:
    """The gate's independent oracle: run the library's ``run`` with the
    gate's own stubs and clock on a fresh log in a temporary directory that
    is removed afterwards, and compare what the stubs receive, and each log
    as the library's own reader reads it, with the expected events of the
    case data and the library's record schema."""
    expected = list(case.expected)
    malformed = [event for event in expected if event["kind"] == "malformed-line"]
    fetch = {"fetch-utc": case.fetch_utc,
             "fetch-sha256": hashlib.sha256(hashes).hexdigest()}
    findings: list[str] = []
    with tempfile.TemporaryDirectory(prefix="lint-fleet-owner-report-oracle-") as work:
        try:
            disables = tuple(library.Disable(*values) for values in case.disables)
            common = dict(log_path=Path(work) / ORACLE_LOG, fetch_utc=case.fetch_utc,
                          disables=disables, clock=oracle_clock(case.fetch_utc),
                          step6a=library.malformed_line_events,
                          drain_fn=library.drain)
            book = LogBook(Path(work) / ORACLE_LOG, fetch)
            sink = OracleSink()
            library.run(hashes, case.project, channel=None, sink=sink, **common)
            findings.extend(_compare("(a)", "with no owner channel the 4g sink "
                                     "received", sink.reports, malformed))
            first = book.read("(a)", findings, adds=True)
            if first is not None:
                findings.extend(_compare(
                    "(a) log", "the log holds, in sequence order,", first,
                    [dict(want, **fetch) for want in expected]))
            sink = OracleSink()
            library.run(hashes, case.project, channel=None, sink=sink, **common)
            again = book.read("(b)", findings, adds=True)
            held = "an unreadable number of" if first is None else len(first)
            now = "an unreadable number of" if again is None else len(again)
            if sink.reports or held != now:
                findings.append(f"oracle T14 (b): a second run with no owner "
                                f"channel handed the 4g sink "
                                f"{_labels(sink.reports)} and left {now} "
                                f"event(s) in the log, where the first left "
                                f"{held}; the case data expects nothing added")
            before = book.undelivered()
            channel = OracleChannel("c")
            library.run(hashes, case.project, channel=channel, **common)
            book.note(channel)
            offered = _compare("(c)", "the owner channel was offered, in this "
                               "order,", channel.offered, expected)
            numbers = [event.get("seq") for event in channel.offered]
            if not offered and numbers != sorted(numbers):
                offered = [f"oracle T14 (c): the owner channel was offered the "
                           f"events with sequence numbers {numbers}, not oldest "
                           f"first"]
            if not offered and before is not None:
                offered = _offer_findings("(c)", channel.offered, before, True)
            findings.extend(offered)
            book.read("(c)", findings)
            channel = OracleChannel("d")
            library.run(hashes, case.project, channel=channel, **common)
            book.note(channel)
            if channel.offered:
                findings.append(f"oracle T14 (d): a run after a full drain "
                                f"offered {_labels(channel.offered)}; the case "
                                f"data expects none")
            book.read("(d)", findings)
            findings.extend(_refetch_findings(library, hashes, case, common, book))
            for tag, fail_on, raises, name in (
                    ("e-raise", ORACLE_FAIL_ON, True, ORACLE_LOG_RAISE),
                    ("e-no-reference", ORACLE_NO_REF_ON, False, ORACLE_LOG_NO_REF)):
                findings.extend(_oracle_retry(
                    library, hashes, case, dict(common, log_path=Path(work) / name),
                    fail_on, raises, LogBook(Path(work) / name, fetch), tag, first))
        except Exception as exc:  # any failure of the build under check
            # The temporary directory's own path is left out, so the
            # finding names a log by its file name alone.
            text = str(exc).replace(str(Path(work)) + "/", "")
            findings.append(f"oracle: the library's run cannot run on the build "
                            f"({type(exc).__name__}: {text})")
    return findings


def refetch(hashes: bytes, case: Case) -> tuple[bytes, str, list[tuple[int, bool]]]:
    """The gate's own re-fetch of the fixture, which changes no event's
    identity: ``REFETCH_COMMENT`` inserted first, which moves every line
    down one, a restore line of its row inserted after each standing
    malformed line, which cancels it, and a fetch UTC a day later. Return
    its bytes, its fetch UTC and the malformed lines it then holds, by line
    number and cancelled flag."""
    rows = {event["line-no"]: event["row"] for event in case.expected
            if event["kind"] == "malformed-line"}
    restored = {number for number in case.malformed
                if number not in case.cancelled and number in rows}
    lines = [REFETCH_COMMENT]
    for number, line in enumerate(hashes.decode("utf-8").split("\n"), start=1):
        lines.append(line)
        if number in restored:
            lines.append(RESTORE_PREFIX + rows[number])
    moved = []
    shift = 1
    for number in case.malformed:
        moved.append((number + shift, number in case.cancelled or number in restored))
        if number in restored:
            shift += 1
    fetched = datetime.strptime(case.fetch_utc, UTC_FORMAT) + REFETCH_DELAY
    return ("\n".join(lines).encode("utf-8"), fetched.strftime(UTC_FORMAT), moved)


def _refetch_findings(library, hashes: bytes, case: Case, common: dict,
                      book: LogBook) -> list[str]:
    """One run more on the first log, with no owner channel, over the
    gate's re-fetch: the parser must read the moved lines, each cancelled,
    and the run must hand the sink nothing and add no event, since the
    library's event identity leaves out the line number, the cancelled flag
    and the fetch. The log is then read as ``LogBook.read`` states. It
    runs only when the parser reads the fixture's malformed lines as the
    case data names them."""
    if parser_findings(library, hashes.decode("utf-8"), case):
        # The parser misreads the fixture itself, which parser_findings
        # reports; the re-fetch would only repeat it.
        return []
    variant, fetch_utc, moved = refetch(hashes, case)
    reading = library.fleet_withdrawal.read_group(variant.decode("utf-8"),
                                                  case.project, n6_mode=False)
    read = [] if reading is None else [(int(line.line_no), bool(line.cancelled))
                                       for line in reading.malformed]
    if read != moved:
        return [f"oracle T14 (re-fetch): the parser reads the malformed lines "
                f"{_describe(read)} of the gate's re-fetch, which moves every "
                f"malformed line down and cancels each standing one, where the "
                f"gate expects {_describe(moved)}; so the identity check cannot run"]
    held = book.records
    book.allow({"fetch-utc": fetch_utc,
                "fetch-sha256": hashlib.sha256(variant).hexdigest()})
    sink = OracleSink()
    library.run(variant, case.project, channel=None, sink=sink,
                **dict(common, fetch_utc=fetch_utc))
    findings: list[str] = []
    after = book.read("(re-fetch)", findings, adds=True)
    added = []
    if held is not None and after is not None:
        known = {_key(record.get("seq")) for record in held}
        added = [record for record in after if _key(record.get("seq")) not in known]
    if sink.reports or added:
        findings.append(f"oracle T14 (re-fetch): a run with no owner channel "
                        f"over the gate's re-fetch of the fixture, every "
                        f"malformed line moved down, each standing one "
                        f"cancelled and the fetch UTC a day later, handed the "
                        f"4g sink {_labels(sink.reports)} and added "
                        f"{_labels(added)} to the log; the event identity "
                        f"leaves out the line number, the cancelled flag and "
                        f"the fetch, so the case data expects nothing added")
    return findings


def _payload(event: dict) -> tuple:
    """An event's case-defined payload: its kind, the fields the case data
    states for that kind, and the fetch fields the case data defines."""
    kind = event.get("kind")
    fields = EXPECTED_FIELDS.get(kind, ("kind",)) if isinstance(kind, str) \
        else ("kind",)
    return tuple((key, event.get(key)) for key in fields + FETCH_FIELDS)


def _identity(event: dict) -> tuple:
    """An event's sequence identity and case-defined payload, by which the
    oracle tells the failed event itself from another with its label."""
    return (event.get("seq"),) + _payload(event)


def _oracle_retry(library, hashes: bytes, case: Case, common: dict,
                  fail_on: int, raises: bool, book: LogBook, tag: str,
                  first: list[dict] | None) -> list[str]:
    """T14 (e) through the gate's own failing channel, on a fresh log with
    one failing send: the fresh log must hold the events of the first log;
    the failing run must offer the undelivered events oldest first, each
    once and unchanged; the event offered ``fail_on``-th, whose send fails
    by a raise or by no reference, must hold a payload the case data
    states and stay undelivered in the log as the library's reader reads
    it, with the same sequence number and case-defined payload; the next
    run must offer every undelivered event, that one included, each once
    and unchanged, and the log must then hold no undelivered event. Each
    reading of the log is checked as ``LogBook.read`` states."""
    how = "failed by raising" if raises else "answered with no reference"
    way = "by raising" if raises else "by returning no reference"
    # The stage of the findings on this log's runs names its failure mode.
    stage = "(e, raising)" if raises else "(e, no reference)"
    findings: list[str] = []
    library.run(hashes, case.project, channel=None, **common)
    fresh = book.read(stage, findings, adds=True)
    if (fresh is not None and first is not None
            and [_identity(event) for event in fresh]
            != [_identity(event) for event in first]):
        findings.append(f"oracle T14 {stage}: the fresh log holds {_labels(fresh)} "
                        f"after its first run, where the first log held "
                        f"{_labels(first)}; the case data expects the same events")
    before = book.undelivered()
    failing = OracleFailingChannel(tag + "-failing", fail_on, raises)
    library.run(hashes, case.project, channel=failing, **common)
    book.note(failing)
    if len(failing.offered) < fail_on:
        return findings + [
            f"oracle T14 (e): the owner channel was offered "
            f"{_labels(failing.offered)}, fewer than {fail_on} events, so "
            f"the gate's channel could not fail offer {fail_on} {way}; the "
            f"case data expects {_labels(list(case.expected))}"]
    if before is not None:
        findings.extend(_offer_findings(stage, failing.offered, before, False))
    fetch = {"fetch-utc": case.fetch_utc,
             "fetch-sha256": hashlib.sha256(hashes).hexdigest()}
    stated = [_payload(dict(want, **fetch)) for want in case.expected]
    event = failing.offered[fail_on - 1]
    if _payload(event) not in stated:
        findings.append(f"oracle T14 (e): {_label(event)}, whose send the "
                        f"gate's channel {how}, was offered with a "
                        f"case-defined payload the case data does not state")
    records = book.read(stage, findings)
    if records is not None:
        waiting = [other for other in records
                   if other.get("state") == log_library.UNDELIVERED]
        if _identity(event) not in [_identity(other) for other in waiting]:
            findings.append(f"oracle T14 (e): {_label(event)}, whose send the "
                            f"gate's channel {how}, is not undelivered in the "
                            f"log with its sequence number and case-defined "
                            f"payload; the log holds undelivered "
                            f"{_labels(waiting)}")
    before = book.undelivered()
    retry = OracleChannel(tag + "-retry")
    library.run(hashes, case.project, channel=retry, **common)
    book.note(retry)
    if before is not None:
        findings.extend(_offer_findings(stage, retry.offered, before, True))
    after = book.read(stage, findings)
    left = [] if after is None else [other for other in after
                                     if other.get("state") == log_library.UNDELIVERED]
    if event.get("seq") not in [other.get("seq") for other in retry.offered] or left:
        findings.append(f"oracle T14 (e): after the gate's channel {how}, the "
                        f"next run offered {_labels(retry.offered)} and left "
                        f"undelivered {_labels(left)}; the case data expects "
                        f"{_label(event)}, whose send failed, sent with its "
                        f"sequence number and case-defined payload unchanged "
                        f"and none left undelivered")
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet owner-report step gate (gate 121): the owner-report "
                    "library's T14 check, run on the checked-in T14 fixture "
                    "with the stub owner channel and the stub 4g sink, "
                    "offline, in a temporary directory, reports no deviation."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the library, the parser and the T14 "
             "fixture (default: this repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-owner-report: {RESIDUAL}")
    try:
        gaps = schema_gaps()
        if gaps:
            raise fleet_records.RecordError(gaps)
        if not root.is_dir():
            raise fleet_records.RecordError(
                f"--root {args.root!r} is not a directory")
        hashes = _read_bytes(root, HASHES_REL)
        text = _read_text(root, HASHES_REL)
        case = load_case(root, len(text.split("\n")))
        library = load_library(root)
    except fleet_records.RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: an input file cannot be classified or read ({exc})",
              file=sys.stderr)
        return 2
    findings = parser_findings(library, text, case)
    deviations, logs = t14_run(library, hashes, case)
    findings.extend(deviations)
    findings.extend(oracle_findings(library, hashes, case))
    if findings:
        for finding in findings:
            print(f"ERROR: {HASHES_REL}: group {case.project}: {finding}")
        print(f"{len(findings)} owner-report finding(s).")
        return 1
    held = ", ".join(f"{events} event(s), {delivered} delivered"
                     for events, delivered in logs) or "none"
    print(f"OK: T14 (a) to (e) on group {case.project} of {HASHES_REL}, run by "
          f"{LIBRARY_REL} with the stub owner channel and the stub 4g sink, "
          f"offline, in a temporary directory: {len(case.malformed)} malformed "
          f"line(s), {len(case.cancelled)} of them cancelled, and "
          f"{len(case.disables)} disable cause(s), and {len(case.expected)} "
          f"owner-report event(s) the case data states; the parser reads the "
          f"malformed lines the case data names; {len(logs)} event log(s) "
          f"written and removed, holding {held}; the gate's own stub owner "
          f"channel and stub 4g sink received the events the case data "
          f"states, oldest first, a second run added none, and a run over "
          f"the gate's re-fetch, every malformed line moved and cancelled and "
          f"the fetch a day later, added none; the library's own reader and "
          f"the gate's own scan of its lines accepted every log the oracle "
          f"read, no run removed or changed an event a log held, every "
          f"event held each "
          f"of the {len(log_library.EVENT_LINE_FIELDS)} fields of the "
          f"library's record schema as the schema requires, every delivered "
          f"event carried the reference a send of the gate's own channel "
          f"returned for it, and each run offered the log's undelivered "
          f"events oldest first, each once and unchanged; and the two "
          f"events whose sends the gate's own channel failed, one by raising "
          f"and one by returning no reference, each on its own fresh log, "
          f"stayed undelivered in the log and were sent at the next run with "
          f"their sequence numbers and case-defined payloads unchanged; no "
          f"T14 deviation.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
