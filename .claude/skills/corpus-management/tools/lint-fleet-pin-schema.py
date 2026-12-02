#!/usr/bin/env python3
"""Fleet pin-record schema audit (gate 116; FR-PIN-1 gate G1, offline).

Every ``ordinary`` record of grc's pin records file carries the schema 10
fields in the stated forms. The pin records file,
``.claude/skills/corpus-management/registers/fleet-pins.toml``, is created
with the first pin record; until then the gate tracks zero pin records,
prints that count and passes. It prints the number of pin records it tracks
on every passing run.

For each ``[[pin]]`` record whose ``state`` is not ``held-reference`` or
``held-release`` (a record with no state, or with any other state, is checked
as an ordinary record, so a typo cannot hide a record), a finding is one of:

- a missing field: a schema 10 ``[[pin]]`` field absent from the record, or
  the file's top-level ``schema-version`` or ``rule`` absent;
- a ``state`` other than ``ordinary``, ``held-reference`` or ``held-release``;
- the file's ``schema-version`` other than 10;
- ``rule`` wrong: the file's top-level ``rule`` differs from the FR-PIN-1
  revision checked in as ``rule`` in the section 9 copy
  ``fleet-register-mapping.toml`` (``FR-PIN-1 r24`` today), so the other
  revision is refused;
- a bad commit or SHA-256 form: a ``form`` that is not one of the strings
  ``commit`` or ``archive`` (a ``form`` that is an array or a table is this
  finding too, read before ``form`` is used for any lookup); a nonempty
  ``commit`` that is not a full 40-character
  lowercase hexadecimal id (r24 section 3 (a)); a nonempty
  ``archive-sha256`` that is not a 64-character lowercase hexadecimal
  SHA-256 (r24 section 3 (b)); and a nonempty ``reference-sha256`` or an
  ``installed-files`` value that is not in its form;
- under the ``archive`` form, an ``archive-url`` that is not a string, or a
  nonblank string that is not an admitted archive URL: r24 section 3 (b)
  names the bytes by a release archive URL plus that archive's SHA-256, so
  the record carries both. The admitted form is an absolute ``https`` URL
  with a host and a path, no user name or password, and no whitespace or
  control character; r24 section 3 gives an archive URL of this form for
  auditthis, and the narrowing to it is the build's reading. A blank or
  whitespace-only ``archive-url`` is the tag-only finding below;
- an empty or ``unreleased`` ``version``, or a tag-only pin: r24 section 3
  says a pin names a formal release version with its bytes named as (a) the
  full commit id or (b) an archive URL plus that archive's SHA-256, and a
  tag is never the pin, only a fetch ref. Whether a pin is tag-only is
  decided from those byte-identity fields: a record is tag-only when, under
  the ``commit`` form, its ``commit`` is empty, or, under the ``archive``
  form, its ``archive-url`` or ``archive-sha256`` is empty or only
  whitespace, so the record names a version and no bytes. A ``version``
  that starts with ``refs/`` is a git ref name, a fetch ref, and is
  tag-only whatever the binding fields hold. Otherwise the version's
  spelling decides nothing: a ``v``-prefixed formal version such as
  ``v1.1.1`` with a valid commit or archive binding passes;
- no licence: an empty or non-string ``licence``;
- a ``register-project`` that is not a register project of the section 9
  copy;
- a ``disabled`` table that fails the shared reader's ``check_disabled``,
  the same check a freeze's table passes: a table that is not a table or
  misses or adds a field (it holds exactly ``cause``, ``utc`` and
  ``no-protection-lost``), a ``disabled.cause`` outside its five values
  (``""``, ``withdrawal``, ``rejection``, ``urgent-fix``, ``several``), an
  empty cause with a UTC or a no-protection-lost record, or a set cause
  without a UTC of the form YYYY-MM-DDTHH:MM:SSZ and a nonempty
  no-protection-lost record (r24 section 8a);
- any field schema 10 removed (``previous-pin``, ``review-pending``,
  ``pending-latest``, ``cli-fetched``, ``owner-exception``) in the record or
  at the file's top level.

The gate's second part adds, for the same records:

- an incomplete review entry: a ``[[pin.review]]`` entry (r24 section 4e)
  missing a field, or with an empty ``version`` or ``reviewer``, a
  ``utc-date`` not of the form YYYY-MM-DD, a ``scope`` that does not hold
  both statements of the schema, an ``outcome`` other than ``pass`` or
  ``rejection``, a ``finding`` that is not a string or is empty on a
  rejection, or a ``trigger`` outside its four values; or a ``review`` value
  that is not an array of tables;
- an incomplete rejection entry: a ``[[pin.rejection]]`` entry (r24 section
  4e) missing a field, or with an empty ``version`` or ``finding``, a ``utc``
  not of the form YYYY-MM-DDTHH:MM:SSZ, a ``reported`` that is not a table
  naming both the ``producer`` and the ``posluns`` report, an ``action``
  other than ``disabled`` or ``not-pinned``, a ``status`` other than
  ``standing`` or ``cleared``, or a ``cleared-by-review`` or
  ``cleared-on-notice`` that is set while the rejection stands or empty once
  it is cleared; or a ``rejection`` value that is not an array of tables;
- an unreported location (r24 section 3, the location duty): the file's
  ``[record]`` table missing, its ``location`` or ``location-reports``
  missing, a ``location`` that is not the record's path, an empty or
  malformed ``location-reports``, or a last ``location-reports`` entry that
  does not name the record's path, or lacks a UTC of the form
  YYYY-MM-DDTHH:MM:SSZ, a channel or a reference;
- duplicate pins: an artefact named by more than one ``[[pin]]`` record, at
  least one of them checked as ordinary, reported once per artefact.

A held-install record (``held-reference`` or ``held-release``, written by
posluns under r24 section 8c) is never failed: the pin plan's E7. Its own
review and rejection entries are not checked, two held records of one
artefact are not a duplicate, and a file that holds only held records is not
held to the location duty, because posluns enters its own record in its
index of record locations (r24 section 8c). The top-level fields and the
location are checked when the file holds at least one record checked as
ordinary. The stated residual line names what the gate does not check on
every run.

The records are read only through the shared reader ``fleet_records.py`` in
this directory, which classifies each file by ``lstat`` before opening it and
carries the schema 10 constants. The gate is offline and deterministic: it
reads only the pin records file and the section 9 copy, makes no network
request, and uses the standard library and ``fleet_records.py`` alone.
``--root`` overrides the repository root; it exists for the gate-36
regression tests, which point it at a synthetic tree.

Exit codes:

    0   no pin records file, or every ordinary record passes; the run prints
        the number of pin records tracked.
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
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)

REPO_ROOT = Path(__file__).resolve().parents[4]

HELD_STATES = ("held-reference", "held-release")
COMMIT_FORM = re.compile(r"[0-9a-f]{40}")
UNRELEASED = "unreleased"
REF_PREFIX = "refs/"
RESIDUAL = (
    "residual: a held-install record is never failed, and its own review "
    "and rejection entries are not checked; the location check reads only "
    "the record's own location reports and cannot see whether a report "
    "reached posluns; whether a version is a formal release listed in the "
    "register is not checked offline, so tag-only is decided from the "
    "byte-identity fields and a refs/ version, and a v-prefixed version "
    "passes when the record names its bytes; an archive URL is checked for "
    "its form only and is never fetched; whether an ordinary record holds "
    "a passing review for its version is not checked here"
)
# The two statements a review entry's scope holds (pin plan schema 10,
# r24 section 4e: each review entry names both statements' scope).
REVIEW_SCOPE = (
    "read in full; breaks nothing per proper change management",
    "read to ensure nothing malicious or wrong in it",
)
DATE_FORM = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
REPORTED_FIELDS = ("producer", "posluns")


def _sha256_ok(value: object) -> bool:
    return isinstance(value, str) and bool(
        fleet_records.SHA256_FORM.fullmatch(value))


def _commit_ok(value: object) -> bool:
    return isinstance(value, str) and bool(COMMIT_FORM.fullmatch(value))


def _form_ok(form: object) -> bool:
    """Whether ``form`` is one of the admitted form strings; read before
    ``form`` is used for any lookup, so an array or a table is refused as a
    form rather than raising."""
    return isinstance(form, str) and form in fleet_records.PIN_FORMS


def _blank(value: object) -> bool:
    return isinstance(value, str) and not value.strip()


def tag_only_gaps(pin: dict) -> list[str]:
    """The empty or whitespace-only byte-identity fields of a record's form:
    under ``commit`` the ``commit``, under ``archive`` the ``archive-url``
    and ``archive-sha256``. A nonempty list means the record names a version
    and no bytes, so it is tag-only (r24 section 3). An absent field is a
    missing-field finding instead, and a form that is not admitted has its
    own finding."""
    form = pin.get("form")
    if not _form_ok(form):
        return []
    keys = {"commit": ("commit",),
            "archive": ("archive-url", "archive-sha256")}[form]
    return [key for key in keys if key in pin and _blank(pin[key])]


def archive_url_ok(value: str) -> bool:
    """Whether ``value`` is an admitted archive URL: an absolute ``https``
    URL with a host and a path, no user name or password, and no
    whitespace or control character."""
    if any(char.isspace() or ord(char) < 0x20 or ord(char) == 0x7F
           for char in value):
        return False
    try:
        parts = urlsplit(value)
        host = parts.hostname
    except ValueError:
        return False
    return (parts.scheme == "https" and bool(host) and "@" not in parts.netloc
            and parts.path not in ("", "/"))


def top_findings(data: dict, checked_rule: str) -> list[str]:
    """Findings on the file's top-level fields, for a file that holds at
    least one record checked as ordinary."""
    findings: list[str] = []
    for key in ("schema-version", "rule"):
        if key not in data:
            findings.append(f"missing top-level field {key}")
    if ("schema-version" in data
            and data["schema-version"] != fleet_records.PIN_SCHEMA_VERSION):
        findings.append(f"schema-version {data['schema-version']!r} is not "
                        f"{fleet_records.PIN_SCHEMA_VERSION}")
    if "rule" in data and data["rule"] != checked_rule:
        findings.append(f"rule {data['rule']!r} is not the FR-PIN-1 revision "
                        f"checked in at {fleet_records.MAPPING_REL}, "
                        f"{checked_rule!r}")
    for key in fleet_records.PIN_REMOVED_FIELDS:
        if key in data:
            findings.append(f"top-level field {key} was removed by schema "
                            f"{fleet_records.PIN_SCHEMA_VERSION}")
    return findings


def pin_findings(pin: dict, projects: set[str]) -> list[str]:
    """Findings for one ``[[pin]]`` record checked as ordinary."""
    findings: list[str] = []
    missing = [key for key in fleet_records.PIN_FIELDS if key not in pin]
    if missing:
        findings.append(f"missing field(s) {', '.join(missing)}")
    state = pin.get("state")
    if "state" in pin and state not in fleet_records.PIN_STATES:
        findings.append(f"state {state!r} is not one of "
                        f"{', '.join(fleet_records.PIN_STATES)}")
    removed = [key for key in fleet_records.PIN_REMOVED_FIELDS if key in pin]
    if removed:
        findings.append(f"field(s) {', '.join(removed)} removed by schema "
                        f"{fleet_records.PIN_SCHEMA_VERSION}")
    if "version" in pin:
        version = pin["version"]
        if not isinstance(version, str) or not version.strip():
            findings.append("version is empty; a pin names a formal release")
        elif version.strip().lower() == UNRELEASED:
            findings.append(f"version {version!r} is not a formal release")
        elif version.strip().startswith(REF_PREFIX):
            findings.append(f"version {version!r} is tag-only: a {REF_PREFIX} "
                            f"name is a git ref, a fetch ref and never the pin "
                            f"(r24 section 3)")
    gaps = tag_only_gaps(pin)
    if gaps:
        findings.append(f"version {pin.get('version', '?')!r} is tag-only: "
                        f"the {pin['form']} form's {' and '.join(gaps)} "
                        f"{'is' if len(gaps) == 1 else 'are'} empty, so the "
                        f"record names no bytes; a tag is never the pin, only "
                        f"a fetch ref (r24 section 3)")
    if "licence" in pin:
        licence = pin["licence"]
        if not isinstance(licence, str) or not licence.strip():
            findings.append("licence is empty; the record carries the "
                            "release's licence (r24 section 6)")
    if "register-project" in pin:
        # Read as a string before the set lookup, so an array or a table is
        # this finding with the normal count and not a traceback.
        project = pin["register-project"]
        if not isinstance(project, str) or project not in projects:
            findings.append(f"register-project {project!r} is not a register "
                            f"project of {fleet_records.MAPPING_REL}")
    if "form" in pin:
        form = pin["form"]
        if not _form_ok(form):
            findings.append(f"form {form!r} is not one of "
                            f"{', '.join(fleet_records.PIN_FORMS)}")
        elif form == "archive" and "archive-url" in pin:
            url = pin["archive-url"]
            if not isinstance(url, str):
                findings.append(f"archive-url {url!r} is not a string; the "
                                f"archive form names its bytes by a release "
                                f"archive URL plus that archive's SHA-256 "
                                f"(r24 section 3)")
            elif url.strip() and not archive_url_ok(url):
                findings.append(f"archive-url {url!r} is not an admitted "
                                f"archive URL: an absolute https URL with a "
                                f"host and a path, no user name or password, "
                                f"and no whitespace")
        if "commit" in pin and pin["commit"] != "":
            if not _commit_ok(pin["commit"]):
                findings.append(f"commit {pin['commit']!r} is not a full "
                                f"40-character lowercase hexadecimal id")
        if "archive-sha256" in pin and pin["archive-sha256"] != "":
            if not _sha256_ok(pin["archive-sha256"]):
                findings.append(f"archive-sha256 {pin['archive-sha256']!r} is "
                                f"not a 64-character lowercase hexadecimal "
                                f"SHA-256")
    if "reference-sha256" in pin and pin["reference-sha256"] != "":
        if not _sha256_ok(pin["reference-sha256"]):
            findings.append(f"reference-sha256 {pin['reference-sha256']!r} is "
                            f"not a 64-character lowercase hexadecimal SHA-256")
    if "installed-files" in pin:
        installed = pin["installed-files"]
        if not isinstance(installed, dict):
            findings.append("installed-files is not a table of path to SHA-256")
        else:
            bad = sorted(key for key, value in installed.items()
                         if not _sha256_ok(value))
            if bad:
                findings.append(f"installed-files value(s) for "
                                f"{', '.join(bad)} not a 64-character "
                                f"lowercase hexadecimal SHA-256")
    if "disabled" in pin:
        try:
            fleet_records.check_disabled(pin["disabled"], "disabled")
        except fleet_records.RecordError as exc:
            findings.append(f"disabled table refused by the shared reader: "
                            f"{exc}")
    return findings


def _text_ok(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _entries(pin: dict, key: str) -> tuple[list[dict], list[str]]:
    """The ``[[pin.<key>]]`` entries of one record, or a finding when the
    value is not an array of tables."""
    if key not in pin:
        return [], []
    value = pin[key]
    if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
        return [], [f"[[pin.{key}]] is not an array of tables"]
    return value, []


def review_findings(review: dict) -> list[str]:
    """Findings for one ``[[pin.review]]`` entry (r24 section 4e)."""
    findings: list[str] = []
    missing = [key for key in fleet_records.PIN_REVIEW_FIELDS
               if key not in review]
    if missing:
        findings.append(f"missing field(s) {', '.join(missing)}")
    for key in ("version", "reviewer"):
        if key in review and not _text_ok(review[key]):
            findings.append(f"{key} is empty")
    if "utc-date" in review and not (isinstance(review["utc-date"], str)
                                     and DATE_FORM.fullmatch(review["utc-date"])):
        findings.append(f"utc-date {review['utc-date']!r} is not of the form "
                        f"YYYY-MM-DD")
    if "scope" in review:
        scope = review["scope"]
        if (not isinstance(scope, list)
                or not all(isinstance(item, str) for item in scope)
                or any(statement not in scope for statement in REVIEW_SCOPE)):
            findings.append("scope does not hold both statements of r24 "
                            "section 4e")
    outcome = review.get("outcome")
    if "outcome" in review and outcome not in fleet_records.REVIEW_OUTCOMES:
        findings.append(f"outcome {outcome!r} is not one of "
                        f"{', '.join(fleet_records.REVIEW_OUTCOMES)}")
    if "finding" in review:
        if not isinstance(review["finding"], str):
            findings.append("finding is not a string")
        elif outcome == "rejection" and not review["finding"].strip():
            findings.append("finding is empty on a rejection")
    if ("trigger" in review
            and review["trigger"] not in fleet_records.REVIEW_TRIGGERS):
        findings.append(f"trigger {review['trigger']!r} is not one of "
                        f"{', '.join(fleet_records.REVIEW_TRIGGERS)}")
    return findings


def rejection_findings(rejection: dict) -> list[str]:
    """Findings for one ``[[pin.rejection]]`` entry (r24 section 4e)."""
    findings: list[str] = []
    missing = [key for key in fleet_records.PIN_REJECTION_FIELDS
               if key not in rejection]
    if missing:
        findings.append(f"missing field(s) {', '.join(missing)}")
    for key in ("version", "finding"):
        if key in rejection and not _text_ok(rejection[key]):
            findings.append(f"{key} is empty")
    if "utc" in rejection and not (
            isinstance(rejection["utc"], str)
            and fleet_records.UTC_FORM.fullmatch(rejection["utc"])):
        findings.append(f"utc {rejection['utc']!r} is not of the form "
                        f"YYYY-MM-DDTHH:MM:SSZ")
    if "reported" in rejection:
        reported = rejection["reported"]
        if (not isinstance(reported, dict)
                or sorted(reported) != sorted(REPORTED_FIELDS)
                or not all(_text_ok(reported[key]) for key in REPORTED_FIELDS)):
            findings.append("reported does not name both the producer and the "
                            "posluns report (r24 section 4e)")
    if ("action" in rejection
            and rejection["action"] not in fleet_records.REJECTION_ACTIONS):
        findings.append(f"action {rejection['action']!r} is not one of "
                        f"{', '.join(fleet_records.REJECTION_ACTIONS)}")
    status = rejection.get("status")
    if "status" in rejection and status not in fleet_records.REJECTION_STATUSES:
        findings.append(f"status {status!r} is not one of "
                        f"{', '.join(fleet_records.REJECTION_STATUSES)}")
    for key in ("cleared-by-review", "cleared-on-notice"):
        if key not in rejection:
            continue
        value = rejection[key]
        if not isinstance(value, str):
            findings.append(f"{key} is not a string")
        elif status == "standing" and value != "":
            findings.append(f"{key} is set while the rejection stands")
        elif status == "cleared" and not value.strip():
            findings.append(f"{key} is empty on a cleared rejection")
    return findings


def entry_findings(pin: dict) -> list[str]:
    """Findings for the review and rejection entries of one record checked
    as ordinary."""
    findings: list[str] = []
    for key, check in (("review", review_findings),
                       ("rejection", rejection_findings)):
        entries, shape = _entries(pin, key)
        findings.extend(shape)
        for number, entry in enumerate(entries, start=1):
            findings.extend(f"[[pin.{key}]] {number}: {text}"
                            for text in check(entry))
    return findings


def location_findings(data: dict) -> list[str]:
    """Findings on the file's ``[record]`` table: the location duty (r24
    section 3). The last ``location-reports`` entry names the record's
    path."""
    path = fleet_records.PINS_REL
    record = data.get("record")
    if not isinstance(record, dict):
        return [f"unreported location: no [record] table; the last "
                f"location-reports entry must name the record's path {path} "
                f"(r24 section 3)"]
    findings: list[str] = []
    missing = [key for key in fleet_records.PIN_RECORD_LOCATION_FIELDS
               if key not in record]
    if missing:
        findings.append(f"[record] missing field(s) {', '.join(missing)}")
    if "location" in record and record["location"] != path:
        findings.append(f"[record] location {record['location']!r} is not the "
                        f"record's path {path}")
    if "location-reports" not in record:
        return findings
    reports = record["location-reports"]
    if (not isinstance(reports, list)
            or not all(isinstance(entry, dict) for entry in reports)):
        findings.append("[record] location-reports is not an array of tables")
        return findings
    if not reports:
        findings.append(f"unreported location: location-reports is empty; the "
                        f"last entry must name the record's path {path} "
                        f"(r24 section 3)")
        return findings
    last = reports[-1]
    if last.get("path") != path:
        findings.append(f"unreported location: the last location-reports entry "
                        f"names {last.get('path')!r}, not the record's path "
                        f"{path} (r24 section 3)")
    gaps = [key for key in ("channel", "ref") if not _text_ok(last.get(key))]
    if not (isinstance(last.get("utc"), str)
            and fleet_records.UTC_FORM.fullmatch(last["utc"])):
        gaps.insert(0, "utc")
    if gaps:
        findings.append(f"the last location-reports entry lacks a valid "
                        f"{', '.join(gaps)}")
    return findings


def duplicate_findings(pins: list[dict]) -> list[str]:
    """One finding per artefact named by more than one ``[[pin]]`` record,
    at least one of them checked as ordinary."""
    numbers: dict[str, list[int]] = {}
    for index, pin in enumerate(pins):
        artefact = pin.get("artefact")
        if isinstance(artefact, str):
            numbers.setdefault(artefact, []).append(index)
    findings: list[str] = []
    for artefact, indexes in numbers.items():
        if len(indexes) > 1 and any(pins[i].get("state") not in HELD_STATES
                                    for i in indexes):
            findings.append(
                f"duplicate pins: artefact {artefact!r} is named by "
                f"{len(indexes)} [[pin]] records "
                f"({', '.join(str(i + 1) for i in indexes)}); one artefact has "
                f"one pin record")
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet pin-record schema audit (gate 116): every "
                    "ordinary [[pin]] record carries the schema 10 fields in "
                    "their stated forms and complete review and rejection "
                    "entries, its location is reported and each artefact has "
                    "one pin record; held-install records are never failed."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the fleet records (default: this "
             "repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-pin-schema: {RESIDUAL}")
    try:
        if not root.is_dir():
            raise fleet_records.RecordError(
                f"--root {args.root!r} is not a directory")
        mapping = fleet_records.load_mapping(root)
        checked_rule = mapping["rule"]
        projects = set(mapping["mapping"].values())
        pins_present = fleet_records.classify(
            root, fleet_records.PINS_REL) != "missing"
        pins: list = []
        data: dict = {}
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
              f"absent until the first pin record; the checked-in rule is "
              f"{checked_rule}.")
        return 0
    findings: list[str] = []
    ordinary = [(index, pin) for index, pin in enumerate(pins)
                if pin.get("state") not in HELD_STATES]
    if ordinary:
        findings.extend(f"{fleet_records.PINS_REL}: {text}"
                        for text in top_findings(data, checked_rule))
        findings.extend(f"{fleet_records.PINS_REL}: {text}"
                        for text in location_findings(data))
    for index, pin in ordinary:
        label = pin.get("artefact", "?")
        findings.extend(f"{fleet_records.PINS_REL}: [[pin]] {index + 1} "
                        f"({label}): {text}"
                        for text in pin_findings(pin, projects)
                        + entry_findings(pin))
    findings.extend(f"{fleet_records.PINS_REL}: {text}"
                    for text in duplicate_findings(pins))
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} pin-schema finding(s).")
        return 1
    print(f"OK: {len(pins)} pin record(s) tracked in {fleet_records.PINS_REL}: "
          f"{len(ordinary)} checked as ordinary and "
          f"{len(pins) - len(ordinary)} held-install record(s) not failed; "
          f"the checked-in rule is {checked_rule}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
