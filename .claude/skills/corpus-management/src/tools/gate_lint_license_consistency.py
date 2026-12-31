#!/usr/bin/env python3
"""License-consistency audit (grc gate): pack-owned engine (source of record).

Two pure checks.

1. ``scan``: every ``**License:**`` metadata field carries exactly the canonical
   document licence. A ``**License:**`` line is read anywhere in the file (the
   check is NOT fence-aware: it scans raw physical lines), its value taken after
   the label with a trailing CommonMark hard-break backslash stripped; a value
   differing from the canonical string is a finding.
2. The licence map: ``parse_map`` reads the project's path-to-licence map (TOML)
   and refuses one that is not exactly in form (``LicenceMapError``);
   ``area_of`` gives the area that decides for a path, the last one that names
   it; ``map_findings`` reports a file that no area names, a document of the
   project under the tool licence, a tool file of the project under the document
   licence with no stated reason, and an exact map path that is not a tracked
   file (a folder pattern that names no file is no finding); ``decode_text``
   tells text that is not UTF-8 from a binary file; ``text_findings`` compares a
   file's own ``**License:**`` field and ``SPDX-License-Identifier`` line with the
   map, and reports a document with a title field and no License field.

Engine/wrapper split: this engine carries the licence names
(``CANONICAL_LICENSE``, ``TOOL_LICENSE``), the digests of their official texts
and the pure functions; the project wrapper
(``.claude/skills/corpus-management/tools/lint-license-consistency.py``) supplies
the grc scan scope (``iter_markdown_targets``), the grc-specific exempt-file
set, the map file, the tracked files and the grouped reporting in ``main``, and
keeps a thin module-global ``scan`` shim delegating here so the scan-scope
regression test (which patches ``mod.scan`` and runs ``main``) observes the
original signature and behaviour. Nothing here reads git or a fixed path.

Exit codes (the wrapper returns these): 0 clean; 1 one or more findings; 2 the
map or the list of tracked files cannot be read.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path, PurePosixPath

try:
    from aiqt_corpus import read_text_safe
except ImportError as exc:  # fail loud: broken setup, never silently worked around
    raise SystemExit(
        "gate_lint_license_consistency: cannot import the AIQT generic core (aiqt_corpus); "
        f"the pack tools/ dir must be on sys.path. Underlying error: {exc}"
    )

CANONICAL_LICENSE = "CC BY-SA 4.0"
TOOL_LICENSE = "Apache-2.0"
SPDX = {CANONICAL_LICENSE: "CC-BY-SA-4.0", TOOL_LICENSE: "Apache-2.0"}
# SHA-256 of the unmodified official text of each licence of the project's own work.
TEXT_SHA256 = {
    CANONICAL_LICENSE: "cde7883b9050a1104f4ac19a1572aafd6e5d7323b68351aaf51fbf4beba54966",
    TOOL_LICENSE: "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
}

# What a file name says about its kind. A file of another kind (no suffix, .txt,
# .cff) can be under either licence, so only the map decides for it.
DOCUMENT_SUFFIXES = frozenset(
    (".md", ".markdown", ".rst", ".html", ".htm", ".css", ".pdf", ".docx", ".odt",
     ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"))
TOOL_SUFFIXES = frozenset(
    (".py", ".sh", ".bash", ".js", ".mjs", ".cjs", ".ts", ".toml", ".json", ".yml", ".yaml"))
# A file with one of these endings must be text. A file with another ending can be
# binary: it then holds a NUL byte and no UTF-16 mark at its start, or opens as a PDF,
# gzip, bzip2 or Zstandard file.
TEXT_SUFFIXES = TOOL_SUFFIXES | frozenset(
    (".md", ".markdown", ".rst", ".html", ".htm", ".css", ".svg", ".txt", ".cff"))
BINARY_HEADERS = (b"%PDF-", b"\x1f\x8b\x08", b"BZh91AY&SY", b"\x28\xb5\x2f\xfd")
UTF16_MARKS = (b"\xff\xfe", b"\xfe\xff")

AREA_REQUIRED = {"name", "licence", "origin", "paths"}
AREA_OPTIONAL = {"reason", "terms"}
HEADER_LINES = 20
_LICENSE_LABEL = "**License:**"
_TITLE_LABEL = "**Document Title:**"
_SPDX_RE = re.compile(r"SPDX-License-Identifier:(?:\*\*)?[ \t]*([^\s\\]+)")


class LicenceMapError(ValueError):
    """The licence map is not in its exact form."""


def _field_value(line: str) -> str:
    value = line[len(_LICENSE_LABEL):].rstrip()
    # Strip CommonMark hard-break backslash
    if value.endswith("\\"):
        value = value[:-1]
    return value.strip()


def scan(path: Path) -> list[tuple[int, str]]:
    findings: list[tuple[int, str]] = []
    text = read_text_safe(path)
    if text is None:
        return findings
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.startswith(_LICENSE_LABEL):
            value = _field_value(line)
            if value != CANONICAL_LICENSE:
                findings.append(
                    (lineno, f"license value {value!r} differs from canonical {CANONICAL_LICENSE!r}")
                )
    return findings


def _check_pattern(pattern: object, where: str) -> str:
    if not isinstance(pattern, str) or not pattern:
        raise LicenceMapError(f"{where}: a path must be a non-empty string")
    stem = pattern
    if pattern.endswith("/**"):
        stem = pattern[:-3]
    elif "/*." in pattern:
        stem, _, suffix = pattern.rpartition("/*.")
        if not re.fullmatch(r"[A-Za-z0-9]+", suffix):
            raise LicenceMapError(f"{where}: {pattern!r} is not a path form this map allows")
    if "*" in stem or "?" in stem or "[" in stem or "\\" in stem or any(
            part in ("", ".", "..") for part in stem.split("/")):
        raise LicenceMapError(f"{where}: {pattern!r} is not a path form this map allows")
    return pattern


def is_exact(pattern: str) -> bool:
    return "*" not in pattern


def matches(pattern: str, rel: str) -> bool:
    """Whether a map path names ``rel``, a repository-relative POSIX path."""
    if pattern.endswith("/**"):
        return rel.startswith(pattern[:-2])
    if "/*." in pattern:
        parent, _, suffix = pattern.rpartition("/*.")
        path = PurePosixPath(rel)
        return path.parent.as_posix() == parent and path.name.endswith("." + suffix)
    return rel == pattern


def parse_map(text: str) -> dict:
    """The validated map: ``{"licences": {...}, "areas": [...]}``."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise LicenceMapError(f"not valid TOML: {exc}") from None
    if set(data) != {"schema_version", "licences", "area"} or data["schema_version"] != 1:
        raise LicenceMapError("the top level must hold schema_version = 1, [licences] and [[area]] only")
    licences, areas = data["licences"], data["area"]
    if not isinstance(licences, dict) or not isinstance(areas, list) or not areas:
        raise LicenceMapError("[licences] must be a table and [[area]] a non-empty array of tables")
    for name, entry in licences.items():
        if not isinstance(entry, dict) or not set(entry) <= {"spdx", "text"} or not all(
                isinstance(v, str) and v for v in entry.values()):
            raise LicenceMapError(f"licence {name!r}: only non-empty spdx and text are allowed")
    for name, spdx in SPDX.items():
        if licences.get(name, {}).get("spdx") != spdx or "text" not in licences[name]:
            raise LicenceMapError(f"licence {name!r} must be listed with spdx {spdx!r} and its text")
    names: set[str] = set()
    seen: set[str] = set()
    for number, area in enumerate(areas, start=1):
        where = f"area {number}"
        if not isinstance(area, dict) or not AREA_REQUIRED <= set(area) or not (
                set(area) <= AREA_REQUIRED | AREA_OPTIONAL):
            raise LicenceMapError(f"{where}: the fields must be {sorted(AREA_REQUIRED)}, "
                                  f"with {sorted(AREA_OPTIONAL)} allowed")
        for key in set(area) - {"paths"}:
            if not isinstance(area[key], str) or not area[key].strip():
                raise LicenceMapError(f"{where}: {key} must be a non-empty string")
        where = f"area {area['name']!r}"
        if area["name"] in names:
            raise LicenceMapError(f"{where}: the name is used twice")
        names.add(area["name"])
        if area["licence"] not in licences:
            raise LicenceMapError(f"{where}: licence {area['licence']!r} is not listed in [licences]")
        if area["origin"] not in ("own", "copied"):
            raise LicenceMapError(f"{where}: origin must be 'own' or 'copied'")
        if area["origin"] == "own" and area["licence"] not in SPDX:
            raise LicenceMapError(f"{where}: own work is under {CANONICAL_LICENSE} or {TOOL_LICENSE} only")
        if area["origin"] == "copied" and "terms" not in area:
            raise LicenceMapError(f"{where}: copied work must name the file with its terms")
        if not isinstance(area["paths"], list) or not area["paths"]:
            raise LicenceMapError(f"{where}: paths must be a non-empty array")
        for pattern in area["paths"]:
            _check_pattern(pattern, where)
            if pattern in seen:
                raise LicenceMapError(f"{where}: {pattern!r} is listed twice")
            seen.add(pattern)
    return {"licences": licences, "areas": areas}


def area_of(rel: str, licence_map: dict) -> dict | None:
    """The area that decides for ``rel``: the last one that names it, or None."""
    found = None
    for area in licence_map["areas"]:
        if any(matches(pattern, rel) for pattern in area["paths"]):
            found = area
    return found


def file_findings(rel: str, licence_map: dict) -> list[str]:
    """Findings for one tracked file, from its path and the map alone."""
    area = area_of(rel, licence_map)
    if area is None:
        return ["no area of the licence map names this file, so it has no stated licence"]
    if area["origin"] != "own":
        return []
    suffix = PurePosixPath(rel).suffix.lower()
    if area["licence"] == TOOL_LICENSE and suffix in DOCUMENT_SUFFIXES:
        return [f"the licence map puts a document or page under {TOOL_LICENSE}; "
                f"documents and pages are under {CANONICAL_LICENSE}"]
    if area["licence"] == CANONICAL_LICENSE and suffix in TOOL_SUFFIXES and "reason" not in area:
        return [f"the licence map puts a tool file under {CANONICAL_LICENSE} without a reason; "
                f"tool files are under {TOOL_LICENSE}"]
    return []


def map_findings(tracked: list[str], licence_map: dict) -> list[str]:
    """Findings about the map itself: exact paths that are not tracked files.

    A folder pattern that names no file is no finding: a folder may be empty for a time.
    """
    present = set(tracked)
    named = [(f"area {a['name']!r}", p) for a in licence_map["areas"] for p in a["paths"] if is_exact(p)]
    named += [(f"area {a['name']!r} terms", a["terms"]) for a in licence_map["areas"] if "terms" in a]
    named += [(f"licence {n!r} text", e["text"]) for n, e in licence_map["licences"].items() if "text" in e]
    return [f"{where} names {path!r}, which is not a tracked file"
            for where, path in named if path not in present]


def decode_text(rel: str, raw: bytes) -> str | None:
    """The text of a file, "" for a binary file, or None for text that is not UTF-8.

    A NUL byte in a text file counts as not UTF-8: UTF-16 without a byte order mark
    decodes as UTF-8 with a NUL between the letters, and no licence line would match.
    """
    if PurePosixPath(rel).suffix.lower() not in TEXT_SUFFIXES and (
            raw.startswith(BINARY_HEADERS) or (b"\0" in raw and not raw.startswith(UTF16_MARKS))):
        return ""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return None if "\0" in text else text


def text_findings(rel: str, text: str, licence_map: dict) -> list[tuple[int, str]]:
    """Findings where an own file's text states another licence than the map."""
    area = area_of(rel, licence_map)
    if area is None or area["origin"] != "own":
        return []
    licence = area["licence"]
    findings: list[tuple[int, str]] = []
    lines = text.splitlines()
    for lineno, line in enumerate(lines[:HEADER_LINES], start=1):
        for value in _SPDX_RE.findall(line):
            if value != SPDX[licence]:
                findings.append((lineno, f"SPDX identifier {value!r} differs from the licence map ({SPDX[licence]!r})"))
    if PurePosixPath(rel).suffix.lower() == ".md":
        fields = [(n, _field_value(ln)) for n, ln in enumerate(lines, start=1)
                  if ln.startswith(_LICENSE_LABEL)]
        findings.extend((n, f"license value {value!r} differs from the licence map ({licence!r})")
                        for n, value in fields if value != licence)
        titles = [n for n, ln in enumerate(lines, start=1) if ln.startswith(_TITLE_LABEL)]
        if titles and not fields:
            findings.append((titles[0], "the document has a metadata block and no License field"))
    return findings
