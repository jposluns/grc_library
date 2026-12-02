#!/usr/bin/env python3
"""Fleet install-route audit (gate 114; FR-PIN-1 gate G6, offline).

grc installs only vendored copies. This gate fails the install routes the pin
plan does not admit, the F34: cases:

- an ``enabledPlugins`` or ``extraKnownMarketplaces`` key, at any depth, in
  the tracked ``.claude/settings.json``;
- a ``cli-fetched`` key, with any value, anywhere in the pin records file
  ``.claude/skills/corpus-management/registers/fleet-pins.toml``;
- a ``[[pin]]`` record whose ``acquisition`` is any value other than
  ``vendored``, which covers ``catalogue-4f`` and ``producer-marketplace``.

Input set: the tracked ``.claude/settings.json``, which must exist, and the pin
records file when it exists. The pin records file is created with the first
pin record; while it is absent, no pin record is checked and the run says so.
The gitignored ``.claude/settings.local.json`` and every other settings file
are out of scope and never read, so a plugin key there is not seen. A
``[[pin]]`` record with no ``acquisition`` field is not a finding here. For a
record checked as ordinary, gate 116 (the pin-record schema check) fails the
missing field; a held-install record (``held-reference`` or
``held-release``) is never failed by gate 116, so a held record with no
``acquisition`` field is checked by no gate, and the stated residual says so.

Every file is reached through real directories and classified by ``lstat``
before it is opened, through the shared reader ``fleet_records.py`` in this
directory, which also parses the pin records. JSON object keys are read in
full, duplicates included. The gate is offline and deterministic: it reads
only the repository's own files, makes no network request, and uses the
standard library and ``fleet_records.py`` alone. ``--root`` overrides the
repository root it reads from; it exists for the gate-36 regression tests,
which point it at a synthetic tree.

Exit codes:

    0   no install-route finding.
    1   one or more findings, one ``ERROR:`` line each on stdout, then a
        count line.
    2   prerequisite failure: the settings file is missing, a symbolic link,
        not a regular file, reached through a symbolic link, unreadable, not
        UTF-8 or not a JSON object; the pin records file, when present, is a
        symbolic link, not a regular file, unreadable or not valid TOML, or
        its ``pin`` value is not an array of tables; or the named root is not
        a directory; or an input file cannot be classified or read.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)

REPO_ROOT = Path(__file__).resolve().parents[4]

SETTINGS_REL = ".claude/settings.json"
PLUGIN_KEYS = ("enabledPlugins", "extraKnownMarketplaces")
CLI_FETCHED_KEY = "cli-fetched"
RESIDUAL = (
    "residual: only the tracked .claude/settings.json and the pin records "
    "file are read; the gitignored .claude/settings.local.json, user and "
    "managed settings, and a plugin installed outside the repository are not "
    "seen; a [[pin]] record with no acquisition field is not a finding here: "
    "gate 116 fails it as a missing field only on a record checked as "
    "ordinary, so a held-install record with no acquisition field is checked "
    "by no gate"
)


def read_settings(root: Path) -> tuple[list[tuple[str, str]], str]:
    """Every object key of the settings file, with its location, and the
    file's SHA-256. RecordError on a missing or malformed file."""
    kind = fleet_records.classify(root, SETTINGS_REL)
    if kind == "missing":
        raise fleet_records.RecordError(f"{SETTINGS_REL}: missing")
    if kind == "symlink":
        raise fleet_records.RecordError(f"{SETTINGS_REL}: symbolic link "
                                        f"refused (never followed)")
    if kind == "other":
        raise fleet_records.RecordError(f"{SETTINGS_REL}: not a regular file "
                                        f"(refused by lstat, never opened)")
    if kind.startswith("parent:"):
        raise fleet_records.RecordError(
            f"{kind[len('parent:'):]}: symbolic link or not a real directory "
            f"on the way to {SETTINGS_REL}")
    try:
        raw = (root / SETTINGS_REL).read_bytes()
    except OSError as exc:
        raise fleet_records.RecordError(
            f"{SETTINGS_REL}: cannot be read ({exc})") from None
    keys: list[tuple[str, str]] = []

    def pairs(items: list[tuple[str, object]]) -> dict:
        # Keep every key, duplicates included; the locations are filled in
        # by walk() below, so record the raw pairs on the object.
        return {"__pairs__": items}

    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
    except (UnicodeDecodeError, ValueError) as exc:
        raise fleet_records.RecordError(
            f"{SETTINGS_REL}: malformed ({exc})") from None
    if not isinstance(data, dict):
        raise fleet_records.RecordError(f"{SETTINGS_REL}: must be a JSON "
                                        f"object")

    def walk(value: object, where: str) -> None:
        if isinstance(value, dict):
            for key, item in value["__pairs__"]:
                keys.append((key, where))
                walk(item, f"{where}.{key}")
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, f"{where}[{index}]")

    walk(data, "top level")
    return keys, hashlib.sha256(raw).hexdigest()


def settings_findings(keys: list[tuple[str, str]]) -> list[str]:
    return [f"{SETTINGS_REL}: {key} key at {where}; F34: grc admits no plugin "
            f"or marketplace install route"
            for key, where in keys if key in PLUGIN_KEYS]


def pin_findings(data: dict) -> list[str]:
    """Findings for the parsed pin records file."""
    findings: list[str] = []
    rel = fleet_records.PINS_REL

    def walk(value: object, where: str) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if key == CLI_FETCHED_KEY:
                    findings.append(f"{rel}: {CLI_FETCHED_KEY} key at {where}; "
                                    f"F34: grc admits no CLI-fetched record")
                walk(item, f"{where}.{key}")
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, f"{where}[{index}]")

    walk(data, "top level")
    pins = data.get("pin", [])
    if not isinstance(pins, list) or not all(isinstance(p, dict) for p in pins):
        raise fleet_records.RecordError(f"{rel} [[pin]]: must be an array of "
                                        f"tables")
    for index, pin in enumerate(pins):
        if "acquisition" not in pin:
            continue
        value = pin["acquisition"]
        if value != fleet_records.ADMITTED_ACQUISITION:
            findings.append(f"{rel}: [[pin]] {index + 1} acquisition {value!r} "
                            f"is not {fleet_records.ADMITTED_ACQUISITION!r}; "
                            f"F34: grc installs only vendored copies")
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Fleet install-route audit (gate 114): no plugin or "
                    "marketplace key in the tracked settings, no CLI-fetched "
                    "record and no acquisition other than vendored."
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="repository root holding the settings and fleet records "
             "(default: this repository; used by the regression tests)",
    )
    args = parser.parse_args(argv[1:])
    root = Path(args.root)
    print(f"lint-fleet-install-route: {RESIDUAL}")
    try:
        if not root.is_dir():
            raise fleet_records.RecordError(
                f"--root {args.root!r} is not a directory")
        keys, settings_sha = read_settings(root)
        findings = settings_findings(keys)
        pins_present = fleet_records.classify(
            root, fleet_records.PINS_REL) != "missing"
        pin_count = 0
        if pins_present:
            pins = fleet_records.read_record(root, fleet_records.PINS_REL)
            findings.extend(pin_findings(pins))
            pin_count = len(pins.get("pin", []))
    except fleet_records.RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"ERROR: an input file cannot be classified or read ({exc})",
              file=sys.stderr)
        return 2
    if findings:
        for finding in findings:
            print(f"ERROR: {finding}")
        print(f"{len(findings)} install-route finding(s).")
        return 1
    pins_text = (f"{fleet_records.PINS_REL} holds {pin_count} [[pin]] "
                 f"record(s), none CLI-fetched and none with an acquisition "
                 f"other than vendored" if pins_present else
                 f"{fleet_records.PINS_REL} is absent, so no pin record was "
                 f"checked")
    print(f"OK: {SETTINGS_REL} (SHA-256 {settings_sha}, {len(keys)} key(s)) "
          f"has no {' or '.join(PLUGIN_KEYS)} key; {pins_text}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
