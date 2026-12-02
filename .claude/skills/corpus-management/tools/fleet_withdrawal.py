#!/usr/bin/env python3
"""The FR-PIN-1 §5c withdrawal parser for posluns ``hashes.txt`` (pin plan step
H4, build step 8; the pin plan's section 7.2 parser).

This module is a library, not a gate: no audit runner, pre-commit hook or
workflow runs it, no section 6 row names it, and it has no command line. The
later gates that wire it are the near-miss report G9, the dual withdrawal
reading G10 and the owner-report step G11, which are gates 118, 119 and
120.

It reads text and writes nothing. The caller passes the text of a hashes.txt
and the register project whose group it wants; the parser reads no file, makes
no network request and never writes the register. It uses the standard library
and the shared fleet reader ``fleet_records.py`` (for the 64-hex digest form).

What it implements, step by step (pin plan section 7.2, steps 1 to 11):

1. Rows. Until need N2 lands, a row's fields are split on runs of spaces. The
   digest is the 64-hex value after ``sha256:``. A row with no such value, or a
   line inside the selected group that is neither blank, a comment nor a
   readable row, makes the group unparseable: ``UnparseableGroup`` is raised,
   which is F32: the group fails closed and no reading is returned [inferred in
   the plan].
2. Comparison. A prefixed line is valid only when it equals, byte for byte, its
   exact form built from the row's project, version and digest fields.
3. Blocks. A row's block is every comment line between the previous row, or the
   section header where none, and the row. A line starting ``# withdrawn`` or
   ``# restored`` is a prefixed line; the prefix test is exact-case [inferred in
   the plan: the any-case wording of r24 §5c belongs to the near-miss report].
4. to 8. One pass over each block in file order, with a list of standing lines:
   a valid withdrawal line joins the list, also after a restore line; a
   malformed line joins the list, cancels nothing and is reported; a valid
   restore line with a line standing cancels every standing line; a restore
   line with nothing standing is unmatched and is read as a malformed line.
9. Result. A row is withdrawn by its comment lines exactly when the list is
   nonempty after the block's last line. A cancelled line counts as absent.
10. N6. The mode is a parameter. With ``n6_mode=True`` a row is withdrawn
    when its status field is ``withdrawn`` or step 9 reads it so: both
    readings are always made, never the status alone. With ``n6_mode=False``
    (before need N6 lands) the status field withdraws nothing.
11. Near-miss lines, F5b: any comment line in the group, from the line after
    the section header to the next section header or the end of the text,
    that contains "withdrawn" or "restored" in any letter case and that was
    read neither as a valid line nor as a malformed line of a row's block.
    Each such line is reported once, by line number. A near-miss line changes
    no decision [inferred in the plan: report only].

Step 6a, the owner-report event for each malformed line, and the drain belong
to build step 11. This module exposes what that step needs: every malformed
line read, standing or cancelled, with its cancelled flag.

The latest release follows the r24 §5b last-row reading: the last row of the
group whose status is ``release`` and that is not withdrawn. The section header
is never a source of the latest.

Readings this module fixes because neither r24 nor the pin plan gives them
[inferred, not given by either text]:

- Lines are split on LF only. A carriage return stays part of its line, so a
  CRLF prefixed line is malformed and a CRLF row is unparseable (fail closed).
- A section header is a line that starts with ``header_prefix`` (default
  ``"## "``); the selected group's header is ``header_prefix`` followed by the
  project, byte for byte. Two headers naming the selected project make the
  group unparseable. Until need N8 lands, headers name only the project.
- A row's first three fields are its project, version and status, in that
  order; exactly one field starts with ``sha256:``.
- A comment line is a line whose first character is ``#``. A line that is
  empty, or holds only spaces, is blank and is skipped.
- The section header line itself is not scanned for near-miss words.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import NamedTuple

sys.path.append(str(Path(__file__).resolve().parent))
import fleet_records  # noqa: E402  (this file's own tools directory)

WITHDRAWN_PREFIX = "# withdrawn"
RESTORED_PREFIX = "# restored"
DIGEST_PREFIX = "sha256:"
DEFAULT_HEADER_PREFIX = "## "
RELEASE_STATUS = "release"
WITHDRAWN_STATUS = "withdrawn"
NEAR_MISS_WORDS = ("withdrawn", "restored")

WITHDRAWAL = "withdrawal"
RESTORE = "restore"
MALFORMED = "malformed"


class UnparseableGroup(Exception):
    """F32: an unreadable line inside the selected group. The group fails
    closed: no reading of any of its rows is returned."""

    def __init__(self, line_no: int, line: str, reason: str) -> None:
        super().__init__(f"line {line_no}: {reason}: {line!r}")
        self.finding = "F32"
        self.line_no = line_no
        self.line = line
        self.reason = reason


class PrefixedLine(NamedTuple):
    """A line of a row's block that starts with an exact-case prefix."""

    line_no: int
    text: str
    kind: str  # WITHDRAWAL, RESTORE or MALFORMED
    reason: str  # why a MALFORMED line is malformed; "" otherwise
    cancelled: bool


class RowReading(NamedTuple):
    """One register row and the reading of its block."""

    line_no: int
    project: str
    version: str
    status: str
    digest: str
    prefixed: tuple[PrefixedLine, ...]
    comment_withdrawn: bool
    status_withdrawn: bool

    @property
    def withdrawn(self) -> bool:
        return self.comment_withdrawn or self.status_withdrawn

    @property
    def malformed(self) -> tuple[PrefixedLine, ...]:
        return tuple(line for line in self.prefixed if line.kind == MALFORMED)


class NearMiss(NamedTuple):
    """F5b: a comment line naming a withdrawal or restore in any letter case
    that the parser read neither as valid nor as malformed."""

    line_no: int
    text: str


class GroupReading(NamedTuple):
    """The reading of one project's group."""

    project: str
    header_line_no: int
    n6_mode: bool
    rows: tuple[RowReading, ...]
    near_misses: tuple[NearMiss, ...]

    def rows_at(self, version: str) -> tuple[RowReading, ...]:
        return tuple(row for row in self.rows if row.version == version)

    @property
    def malformed(self) -> tuple[PrefixedLine, ...]:
        """Every malformed line read, standing or cancelled, in file order."""
        return tuple(line for row in self.rows for line in row.malformed)

    @property
    def latest(self) -> RowReading | None:
        """The r24 §5b latest: the last release row not withdrawn."""
        for row in reversed(self.rows):
            if row.status == RELEASE_STATUS and not row.withdrawn:
                return row
        return None


def split_row(line: str, line_no: int) -> tuple[str, str, str, str]:
    """Return (project, version, status, digest) of a row, or raise F32."""
    fields = [field for field in line.split(" ") if field]
    if len(fields) < 3:
        raise UnparseableGroup(line_no, line, "a row needs project, version "
                               "and status fields")
    digests = [field for field in fields if field.startswith(DIGEST_PREFIX)]
    if len(digests) != 1:
        raise UnparseableGroup(line_no, line, "a row needs exactly one "
                               "sha256: field")
    digest = digests[0][len(DIGEST_PREFIX):]
    if not fleet_records.SHA256_FORM.fullmatch(digest):
        raise UnparseableGroup(line_no, line, "the sha256: field does not "
                               "hold a 64-hex digest")
    return fields[0], fields[1], fields[2], digest


def read_block(block: list[tuple[int, str]], project: str, version: str,
               digest: str) -> tuple[tuple[PrefixedLine, ...], bool, set[int]]:
    """Read one row's block in file order (pin plan section 7.2, steps 3-9).

    Return the prefixed lines, whether a line stands after the last one, and
    the line numbers read as valid or malformed (excluded from near misses).
    """
    tail = f" {project} {version} {DIGEST_PREFIX}{digest}"
    exact_withdrawal = WITHDRAWN_PREFIX + tail
    exact_restore = RESTORED_PREFIX + tail
    read: list[dict] = []
    standing: list[int] = []
    for line_no, text in block:
        if text.startswith(WITHDRAWN_PREFIX):
            if text == exact_withdrawal:
                kind, reason = WITHDRAWAL, ""
            else:
                kind, reason = MALFORMED, "withdrawal line not in its exact form"
        elif text.startswith(RESTORED_PREFIX):
            if text != exact_restore:
                kind, reason = MALFORMED, "restore line not in its exact form"
            elif standing:
                for index in standing:
                    read[index]["cancelled"] = True
                standing = []
                read.append(dict(line_no=line_no, text=text, kind=RESTORE,
                                 reason="", cancelled=False))
                continue
            else:
                kind, reason = MALFORMED, "restore line with nothing standing"
        else:
            continue
        standing.append(len(read))
        read.append(dict(line_no=line_no, text=text, kind=kind, reason=reason,
                         cancelled=False))
    lines = tuple(PrefixedLine(**entry) for entry in read)
    return lines, bool(standing), {line.line_no for line in lines}


def _is_near_miss(text: str) -> bool:
    folded = text.casefold()
    return any(word in folded for word in NEAR_MISS_WORDS)


def read_group(text: str, project: str, *, n6_mode: bool,
               header_prefix: str = DEFAULT_HEADER_PREFIX) -> GroupReading | None:
    """Read the group of ``project`` in the hashes.txt ``text``.

    Return None when no section header names the project. Raise
    UnparseableGroup, which is F32, on an unreadable line inside the selected
    group.
    Lines outside the selected group are never parsed.
    """
    if not isinstance(n6_mode, bool):
        raise TypeError("n6_mode must be True or False")
    lines = text.split("\n")
    header = header_prefix + project
    starts = [index for index, line in enumerate(lines) if line == header]
    if not starts:
        return None
    if len(starts) > 1:
        raise UnparseableGroup(starts[1] + 1, lines[starts[1]],
                               "a second section header names the project")
    start = starts[0]
    rows: list[RowReading] = []
    comments: list[tuple[int, str]] = []
    block: list[tuple[int, str]] = []
    in_blocks: set[int] = set()
    for index in range(start + 1, len(lines)):
        line, line_no = lines[index], index + 1
        if line.startswith(header_prefix):
            break
        if not line.strip(" "):
            continue
        if line.startswith("#"):
            comments.append((line_no, line))
            block.append((line_no, line))
            continue
        row_project, version, status, digest = split_row(line, line_no)
        prefixed, standing, read = read_block(block, row_project, version, digest)
        in_blocks |= read
        rows.append(RowReading(
            line_no=line_no, project=row_project, version=version,
            status=status, digest=digest, prefixed=prefixed,
            comment_withdrawn=standing,
            status_withdrawn=n6_mode and status == WITHDRAWN_STATUS,
        ))
        block = []
    near_misses = tuple(NearMiss(line_no, line) for line_no, line in comments
                        if line_no not in in_blocks and _is_near_miss(line))
    return GroupReading(project=project, header_line_no=start + 1,
                        n6_mode=n6_mode, rows=tuple(rows),
                        near_misses=near_misses)
