#!/usr/bin/env python3
"""The FR-PIN-1 owner-report events, their drain and the withdrawal parser's
step 6a (pin plan step H4, build step 11a; the FR-PIN-1 pin plan's section 5
event and drain, and its section 7.2 step 6a; todo-ref-ok: pin plan section).

This module is a library, not a gate: no audit runner, pre-commit hook or
workflow runs it directly, no section 6 row names it, and it has no command
line. Gate 121, the owner-report step G11, runs it: it loads this module,
runs the T14 check below with the stub owner channel and the stub 4g sink,
and checks the events of ``run`` against the case data of the T14 fixture.

What it holds:

- The owner-report event. One event per malformed §5c line the withdrawal
  parser ``fleet_withdrawal.py`` reads, standing or cancelled, and one per
  disable cause as it arrives. Each event holds the register project; the row
  or the release concerned; the line's exact text and line number, or the
  cause and its finding; the hashes.txt fetch UTC and sha256; the event's
  creation UTC; and its delivery state, ``undelivered``, or ``delivered`` with
  its UTC and the owner channel's reference. A line or cause counts as
  reported only once its event is delivered.
- The event log. Events are appended to a JSON Lines log, one JSON object per
  line, and never rewritten: a delivery is a further appended line naming the
  event's sequence number. Lines of other record kinds, which the live log
  also holds, are skipped. The caller names the log path; this module writes
  no other file. In a live run the log is ``fleet-pins.log.jsonl``.
- The record schema. ``EVENT_LINE_FIELDS`` are the fields of an event line,
  the event body's ``EVENT_BODY_FIELDS`` and its log fields, and
  ``DELIVERY_LINE_FIELDS`` those of a delivery line; each is required and no
  other is allowed. ``read_log`` refuses a log with a line outside its kind's
  field set, an event line not recorded undelivered with an empty delivery UTC
  and channel reference, a delivery line without a delivery UTC of the stated
  form or without a channel reference, an event line under a sequence number
  an earlier event line has, a delivery of an unknown event or a second
  delivery of one event. Gate 121 reads every log through this reader and
  checks every field it names.
- The drain. Every undelivered event is offered to the owner channel, oldest
  first (by sequence number, which is creation order), at each run once a
  channel is configured, and each delivery is logged. A failed send stays
  undelivered and is retried at the next run. With no channel configured
  nothing is sent, and events wait undelivered.
- Step 6a. ``malformed_line_events`` turns a group reading of
  ``fleet_withdrawal.py`` into one event per malformed line, standing or
  cancelled; ``disable_cause_events`` gives one event per disable cause. An
  event already in the log is not added again, so a later run over the same
  lines and causes adds none. Each newly added malformed-line event is also
  handed once to the 4g sink.
- The stubs. ``StubOwnerChannel`` and ``Stub4gSink`` stand in for the owner
  channel and posluns's 4g intake. They send nothing anywhere: they record
  what they are given.
- The T14 check, ``t14_findings``, runs test T14 of the FR-PIN-1 pin plan's
  section 8.2 (todo-ref-ok: pin plan section) against a build's step 6a and
  drain with the stubs, in a work directory the caller gives, and returns its
  deviations (a drain not sending oldest first is one); an empty list passes.

What is left to pin plan step H5 [plan assignment]: the real owner channel,
which waits for the owner's answer to OQ-O part (b), and live event writing
into ``fleet-pins.log.jsonl`` from a real run over the groups grc's records
map to. Until then only the stub channel exists and no owner report is sent.

Readings this module fixes because neither r24 nor the pin plan gives them
[inferred, not given by either text]:

- An event's identity, by which each event is added once, is its kind, its
  register project, its row (project, version and digest) or release, and its
  exact line text with its occurrence among the identical lines under that
  row in the group, counted across every block of the row, so a group that
  holds one row's block twice numbers its identical lines 1, 2 and so on, or
  its cause and finding. The line number, the cancelled flag and
  the fetch are recorded but are not part of the identity, so a re-fetch that
  moves the line, or a later restore that cancels it, does not report it
  again.
- A disable-cause event names one arriving cause: ``withdrawal``,
  ``rejection`` or ``urgent-fix``. The record value ``several`` names no
  single cause and is refused, as is the empty value.
- A send fails when the channel raises an exception or returns no reference.
  The drain then goes on with the next event, so one failed send holds no
  other event back; each run still offers events oldest first.
- The 4g sink receives a malformed line at the run that first adds its event.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Iterable, NamedTuple

sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)
import fleet_withdrawal  # noqa: E402  (this file's own tools directory)

LIVE_LOG_NAME = "fleet-pins.log.jsonl"
EVENT_RECORD = "owner-report"
DELIVERY_RECORD = "owner-report-delivery"
MALFORMED_LINE = "malformed-line"
DISABLE_CAUSE = "disable-cause"
UNDELIVERED = "undelivered"
DELIVERED = "delivered"
EVENT_CAUSES = tuple(cause for cause in fleet_records.DISABLED_CAUSES
                     if cause not in ("", "several"))
IDENTITY_FIELDS = ("kind", "register-project", "row", "release", "line",
                   "occurrence", "cause", "finding")
# The event log's record schema: every field is required and no other is
# allowed. An event line holds the event body's fields and its log fields; a
# delivery line names the event's sequence number, the delivery UTC and the
# owner channel's reference.
EVENT_BODY_FIELDS = ("kind", "register-project", "row", "release", "line",
                     "line-no", "occurrence", "cancelled", "reason", "cause",
                     "finding", "fetch-utc", "fetch-sha256")
EVENT_LINE_FIELDS = ("record", "seq", "created-utc", "state", "delivered-utc",
                     "channel-ref") + EVENT_BODY_FIELDS
DELIVERY_LINE_FIELDS = ("record", "seq", "delivered-utc", "channel-ref")
UTC_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


class OwnerReportError(Exception):
    """A prerequisite failure: an unreadable or malformed event log, a log
    path that is not a regular file, or an input outside its stated form."""


class Disable(NamedTuple):
    """One disable cause as it arrives."""

    register_project: str
    release: str
    cause: str
    finding: str


class DrainResult(NamedTuple):
    """What one drain did, by event sequence number."""

    offered: tuple[int, ...]  # in the order offered to the channel
    sent: tuple[int, ...]
    failed: tuple[int, ...]


class RunResult(NamedTuple):
    added: tuple[dict, ...]
    drain: DrainResult


def utc_now() -> str:
    """The current UTC time from the clock, to the second."""
    return datetime.now(timezone.utc).strftime(UTC_FORMAT)


def _check_utc(value: object, what: str) -> str:
    if not isinstance(value, str) or not fleet_records.UTC_FORM.fullmatch(value):
        raise OwnerReportError(f"{what}: not a UTC time of the form "
                               f"YYYY-MM-DDTHH:MM:SSZ: {value!r}")
    return value


def _check_fetch(fetch_utc: object, fetch_sha256: object) -> None:
    _check_utc(fetch_utc, "fetch UTC")
    if not isinstance(fetch_sha256, str) or not fleet_records.SHA256_FORM.fullmatch(
            fetch_sha256):
        raise OwnerReportError(f"fetch sha256: not a 64-hex digest: {fetch_sha256!r}")


def event_identity(event: dict) -> tuple:
    """The fields by which an event is added to the log only once."""
    return tuple(event.get(field) for field in IDENTITY_FIELDS)


def malformed_line_events(reading, *, fetch_utc: str, fetch_sha256: str) -> list[dict]:
    """Step 6a: one event body per malformed line of ``reading``, standing or
    cancelled, in file order."""
    _check_fetch(fetch_utc, fetch_sha256)
    bodies = []
    # A line's occurrence counts the identical lines under the same row
    # across the whole group, not within one block, so two blocks of one
    # row give each of their identical malformed lines its own event.
    seen: Counter = Counter()
    for row in reading.rows:
        label = (f"{row.project} {row.version} "
                 f"{fleet_withdrawal.DIGEST_PREFIX}{row.digest}")
        for line in row.malformed:
            seen[(label, line.text)] += 1
            bodies.append({
                "kind": MALFORMED_LINE,
                "register-project": reading.project,
                "row": label,
                "release": "",
                "line": line.text,
                "line-no": line.line_no,
                "occurrence": seen[(label, line.text)],
                "cancelled": line.cancelled,
                "reason": line.reason,
                "cause": "",
                "finding": "",
                "fetch-utc": fetch_utc,
                "fetch-sha256": fetch_sha256,
            })
    return bodies


def disable_cause_events(disables: Iterable[Disable], *, fetch_utc: str,
                         fetch_sha256: str) -> list[dict]:
    """One event body per disable cause, in the order given."""
    _check_fetch(fetch_utc, fetch_sha256)
    bodies = []
    for disable in disables:
        if disable.cause not in EVENT_CAUSES:
            raise OwnerReportError(f"disable cause {disable.cause!r}: an event names "
                                   f"one of {', '.join(EVENT_CAUSES)}")
        for name in ("register_project", "release", "finding"):
            value = getattr(disable, name)
            if not isinstance(value, str) or not value:
                raise OwnerReportError(f"disable {name}: a nonempty text is required")
        bodies.append({
            "kind": DISABLE_CAUSE,
            "register-project": disable.register_project,
            "row": "",
            "release": disable.release,
            "line": "",
            "line-no": 0,
            "occurrence": 0,
            "cancelled": False,
            "reason": "",
            "cause": disable.cause,
            "finding": disable.finding,
            "fetch-utc": fetch_utc,
            "fetch-sha256": fetch_sha256,
        })
    return bodies


def _log_exists(path: Path) -> bool:
    """Whether the log exists; refuse a symbolic link or non-regular entry."""
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return False
    except OSError as error:
        raise OwnerReportError(f"{path}: cannot be read: {error}") from None
    if stat.S_ISLNK(info.st_mode):
        raise OwnerReportError(f"{path}: symbolic link refused")
    if not stat.S_ISREG(info.st_mode):
        raise OwnerReportError(f"{path}: not a regular file")
    return True


def _schema_breach(entry: dict, fields: tuple[str, ...]) -> str:
    """How ``entry`` breaks the field set ``fields``, or an empty text."""
    missing = [field for field in fields if field not in entry]
    extra = sorted(str(field) for field in entry if field not in fields)
    if not missing and not extra:
        return ""
    return (f"missing {', '.join(missing) or 'none'}; not in the record "
            f"schema {', '.join(extra) or 'none'}")


def read_log(path) -> list[dict]:
    """Every owner-report event of the log at ``path``, oldest first, each with
    its delivery state applied. An absent log holds no event. A line outside
    the record schema of its kind is refused."""
    path = Path(path)
    if not _log_exists(path):
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise OwnerReportError(f"{path}: cannot be read: {error}") from None
    events: dict[int, dict] = {}
    for number, line in enumerate(text.split("\n"), 1):
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            raise OwnerReportError(f"{path}:{number}: not a JSON object") from None
        if not isinstance(entry, dict):
            raise OwnerReportError(f"{path}:{number}: not a JSON object")
        kind = entry.get("record")
        if kind not in (EVENT_RECORD, DELIVERY_RECORD):
            continue
        seq = entry.get("seq")
        if not isinstance(seq, int) or isinstance(seq, bool) or seq < 1:
            raise OwnerReportError(f"{path}:{number}: seq is not a positive integer")
        breach = _schema_breach(entry, EVENT_LINE_FIELDS if kind == EVENT_RECORD
                                else DELIVERY_LINE_FIELDS)
        if breach:
            raise OwnerReportError(f"{path}:{number}: {kind} line of event {seq} "
                                   f"breaks the record schema ({breach})")
        if kind == EVENT_RECORD:
            if seq in events:
                raise OwnerReportError(f"{path}:{number}: event {seq} recorded twice")
            if (entry["state"], entry["delivered-utc"], entry["channel-ref"]) != (
                    UNDELIVERED, "", ""):
                raise OwnerReportError(
                    f"{path}:{number}: event {seq} is not recorded undelivered "
                    f"with an empty delivery UTC and channel reference")
            events[seq] = dict(entry)
            continue
        utc = entry["delivered-utc"]
        if not isinstance(utc, str) or not fleet_records.UTC_FORM.fullmatch(utc):
            raise OwnerReportError(f"{path}:{number}: delivery of event {seq} has no "
                                   f"delivery UTC of the form YYYY-MM-DDTHH:MM:SSZ")
        ref = entry["channel-ref"]
        if not isinstance(ref, str) or not ref:
            raise OwnerReportError(f"{path}:{number}: delivery of event {seq} has no "
                                   f"channel reference")
        event = events.get(seq)
        if event is None:
            raise OwnerReportError(f"{path}:{number}: delivery of unknown event {seq}")
        if event.get("state") == DELIVERED:
            raise OwnerReportError(f"{path}:{number}: event {seq} delivered twice")
        event.update({"state": DELIVERED, "delivered-utc": utc, "channel-ref": ref})
    return sorted(events.values(), key=lambda event: event["seq"])


def pending(path) -> list[dict]:
    """The undelivered events of the log, oldest first."""
    return [event for event in read_log(path) if event.get("state") == UNDELIVERED]


def _append(path: Path, entries: list[dict]) -> None:
    if not entries:
        return
    _log_exists(path)
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags, 0o644)
    except OSError as error:
        raise OwnerReportError(f"{path}: cannot be written: {error}") from None
    with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
        for entry in entries:
            handle.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")


def record_events(path, bodies: Iterable[dict], *, clock: Callable[[], str] = utc_now,
                  sink=None) -> tuple[dict, ...]:
    """Append each body not already in the log as an undelivered event, and
    hand each newly added malformed-line event to the 4g ``sink``."""
    path = Path(path)
    existing = read_log(path)
    known = {event_identity(event) for event in existing}
    next_seq = max((event["seq"] for event in existing), default=0) + 1
    added = []
    for body in bodies:
        key = event_identity(body)
        if key in known:
            continue
        known.add(key)
        event = dict(body)
        event.update({"record": EVENT_RECORD, "seq": next_seq,
                      "created-utc": _check_utc(clock(), "creation UTC"),
                      "state": UNDELIVERED, "delivered-utc": "", "channel-ref": ""})
        next_seq += 1
        added.append(event)
    _append(path, added)
    if sink is not None:
        for event in added:
            if event["kind"] == MALFORMED_LINE:
                sink.report(dict(event))
    return tuple(added)


def drain(path, channel, *, clock: Callable[[], str] = utc_now) -> DrainResult:
    """Offer every undelivered event to ``channel``, oldest first, and log each
    delivery. With no channel, nothing is sent."""
    if channel is None:
        return DrainResult((), (), ())
    path = Path(path)
    offered, sent, failed = [], [], []
    for event in pending(path):
        seq = event["seq"]
        offered.append(seq)
        try:
            ref = channel.send(dict(event))
        except Exception:  # any channel failure leaves the event undelivered
            ref = None
        if not isinstance(ref, str) or not ref:
            failed.append(seq)
            continue
        _append(path, [{"record": DELIVERY_RECORD, "seq": seq,
                        "delivered-utc": _check_utc(clock(), "delivery UTC"),
                        "channel-ref": ref}])
        sent.append(seq)
    return DrainResult(tuple(offered), tuple(sent), tuple(failed))


def run(hashes: bytes, project: str, *, log_path, fetch_utc: str,
        disables: Iterable[Disable] = (), channel=None, sink=None,
        clock: Callable[[], str] = utc_now, n6_mode: bool = False,
        step6a=malformed_line_events, drain_fn=drain) -> RunResult:
    """One owner-report run: read ``project``'s group of the fetched hashes.txt
    bytes, record the step 6a and disable-cause events, then drain."""
    if not isinstance(hashes, bytes):
        raise OwnerReportError("hashes.txt: the fetched bytes are required")
    try:
        text = hashes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise OwnerReportError(f"hashes.txt: not UTF-8: {error}") from None
    fetch_sha256 = hashlib.sha256(hashes).hexdigest()
    reading = fleet_withdrawal.read_group(text, project, n6_mode=n6_mode)
    bodies = []
    if reading is not None:
        bodies.extend(step6a(reading, fetch_utc=fetch_utc, fetch_sha256=fetch_sha256))
    bodies.extend(disable_cause_events(disables, fetch_utc=fetch_utc,
                                       fetch_sha256=fetch_sha256))
    added = record_events(log_path, bodies, clock=clock, sink=sink)
    return RunResult(added, drain_fn(log_path, channel, clock=clock))


class StubOwnerChannel:
    """A stub owner channel. It sends nothing anywhere: it records the
    sequence number of each event offered and returns a reference, except for
    the offers whose one-based numbers are in ``fail_on``, which raise."""

    def __init__(self, fail_on: Iterable[int] = ()) -> None:
        self.fail_on = frozenset(fail_on)
        self.offered: list[int] = []
        self.delivered: list[int] = []

    def send(self, event: dict) -> str:
        self.offered.append(event["seq"])
        if len(self.offered) in self.fail_on:
            raise ConnectionError("stub owner channel: send refused")
        self.delivered.append(event["seq"])
        return f"stub-owner-{event['seq']}"


class Stub4gSink:
    """A stub 4g sink. It records the sequence number of each report."""

    def __init__(self) -> None:
        self.reports: list[int] = []

    def report(self, event: dict) -> None:
        self.reports.append(event["seq"])


def ticking_clock(start: str) -> Callable[[], str]:
    """A deterministic clock for the T14 check: ``start``, then one second
    later at each call."""
    moment = datetime.strptime(_check_utc(start, "clock start"),
                               UTC_FORMAT).replace(tzinfo=timezone.utc)
    calls = [0]

    def clock() -> str:
        calls[0] += 1
        return (moment + timedelta(seconds=calls[0])).strftime(UTC_FORMAT)

    return clock


def t14_findings(hashes: bytes, project: str, disables: Iterable[Disable], *,
                 workdir, fetch_utc: str, step6a=malformed_line_events,
                 drain_fn=drain) -> list[str]:  # todo-ref-ok: pin plan section
    """Run T14 (FR-PIN-1 pin plan section 8.2) on ``step6a`` and ``drain_fn``
    with the stub owner channel and the stub 4g sink, writing only two event
    logs in ``workdir``, an existing directory, and return its deviations.

    The expected events are one per malformed line the withdrawal parser
    reads, standing or cancelled, plus one per disable cause. Runs: (a) with
    no owner channel, every event undelivered and each malformed line handed
    to the 4g sink once; (b) again, none added; (c) with a stub channel, all
    sent, oldest first; (d) again, none sent; (e) on a fresh log, with one
    send failing, that event left undelivered, then sent at the next run.
    """
    disables = tuple(disables)
    workdir = Path(workdir)
    if not workdir.is_dir() or workdir.is_symlink():
        raise OwnerReportError(f"{workdir}: not a directory")
    log, log_e = workdir / "t14-a-d.log.jsonl", workdir / "t14-e.log.jsonl"
    for path in (log, log_e):
        if os.path.lexists(path):
            raise OwnerReportError(f"{path}: exists; the T14 check needs fresh logs")
    reading = fleet_withdrawal.read_group(hashes.decode("utf-8"), project, n6_mode=False)
    lines = len(reading.malformed) if reading is not None else 0
    expected = lines + len(disables)
    clock = ticking_clock(fetch_utc)
    common = dict(fetch_utc=fetch_utc, disables=disables, clock=clock,
                  step6a=step6a, drain_fn=drain_fn)
    findings = []

    sink = Stub4gSink()
    result = run(hashes, project, log_path=log, channel=None, sink=sink, **common)
    events = read_log(log)
    kinds = Counter(event.get("kind") for event in events)
    if (len(events), kinds[MALFORMED_LINE], kinds[DISABLE_CAUSE]) != (
            expected, lines, len(disables)):
        findings.append(
            f"T14 (a): {len(events)} owner-report events, {kinds[MALFORMED_LINE]} for "
            f"malformed lines and {kinds[DISABLE_CAUSE]} for disable causes; expected "
            f"{expected}: one per malformed line, standing or cancelled ({lines}), "
            f"and one per disable cause ({len(disables)})")
    if any(event.get("state") != UNDELIVERED for event in events) or result.drain.offered:
        findings.append("T14 (a): with no owner channel an event was sent or is "
                        "not undelivered")
    if len(sink.reports) != lines:
        findings.append(f"T14 (a): the 4g sink received {len(sink.reports)} "
                        f"reports; expected one per malformed line ({lines})")

    sink = Stub4gSink()
    result = run(hashes, project, log_path=log, channel=None, sink=sink, **common)
    if result.added or len(read_log(log)) != len(events) or sink.reports:
        findings.append("T14 (b): a second run with no owner channel added "
                        f"{len(result.added)} events or reported again; expected none")

    order = [event["seq"] for event in events]
    channel = StubOwnerChannel()
    run(hashes, project, log_path=log, channel=channel, **common)
    if sorted(channel.delivered) != order or pending(log):
        findings.append(f"T14 (c): with a stub owner channel {len(channel.delivered)} "
                        f"of {len(order)} undelivered events were sent and logged "
                        "delivered; expected all")
    elif channel.offered != order:
        findings.append(f"T14 (c): the drain sent the events in the order "
                        f"{channel.offered}, not oldest first {order}")

    channel = StubOwnerChannel()
    result = run(hashes, project, log_path=log, channel=channel, **common)
    if channel.offered or result.added:
        findings.append(f"T14 (d): a run after a full drain sent {len(channel.offered)} "
                        f"events and added {len(result.added)}; expected none")

    run(hashes, project, log_path=log_e, channel=None, **common)
    channel = StubOwnerChannel(fail_on={2})
    run(hashes, project, log_path=log_e, channel=channel, **common)
    if len(channel.offered) < 2:
        findings.append("T14 (e): fewer than two events were offered, so no send "
                        "could fail")
        return findings
    failed = channel.offered[1]
    if failed not in [event["seq"] for event in pending(log_e)]:
        findings.append(f"T14 (e): event {failed}, whose send failed, is not left "
                        "undelivered")
    retry = StubOwnerChannel()
    run(hashes, project, log_path=log_e, channel=retry, **common)
    if failed not in retry.delivered or pending(log_e):
        findings.append(f"T14 (e): event {failed}, whose send failed, was not sent "
                        "at the next run")
    return findings
