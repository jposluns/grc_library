#!/usr/bin/env python3
"""Secret-content audit (grc gate): pack-owned engine (source of record).

Scan content for high-confidence secret patterns (cloud keys, provider tokens,
PEM private-key blocks, realistic JWTs). Each pattern requires enough structural
detail to avoid catching documentation prose; the finding shows at most the first
twelve characters of the match and never more than half of it, so the linter output
never echoes a full value. Every line is read, inside a fenced code block or not: a
configuration sample is where a pasted key is most likely to stand. At most one
finding is reported per line. A file that is not UTF-8 text is never passed in
silence: ``scan`` raises ``UnicodeError``, or reads the raw bytes of a binary file
when the caller allows one. A file larger than ``MAX_BYTES`` raises ``OSError``.

Engine/wrapper split: this engine carries the detection vocabulary
(``SECRET_PATTERNS``) and the pure ``scan``; the project wrapper
(``.claude/skills/corpus-management/tools/lint-secrets-in-content.py``)
supplies the grc scan scope (the scanned-suffix set and the exempt-file
set, which includes THIS engine because it documents the secret formats by
design) and the grouped reporting in ``main``, and keeps a thin module-global
``scan`` shim delegating here so the scan-scope regression test (which
patches ``mod.scan`` and runs ``main``) observes the original signature
and behaviour. The engine's ``scan`` is scope-free and repository-root-free;
``scan_bytes`` is the same check for content that is not in a file.

Exit codes (the wrapper returns these): 0 clean; 1 one or more findings; 2 a file
could not be read.
"""

from __future__ import annotations

import errno
import re
from bisect import bisect_right
from collections.abc import Iterator
from itertools import accumulate
from pathlib import Path

# The most ``scan`` reads of one file, which bounds its time and memory. A larger file
# is refused, never passed.
MAX_BYTES = 100 * 1024 * 1024

# The first bytes of the binary formats that can lack a NUL byte: PDF, gzip, bzip2 and
# Zstandard. Any other binary file is known by its NUL bytes.
BINARY_HEADERS = (b"%PDF-", b"\x1f\x8b\x08", b"BZh91AY&SY", b"\x28\xb5\x2f\xfd")

# The end of a value: no ASCII letter, digit or underscore follows. A letter of another
# script ends it too, which ``\b`` alone does not allow.
_END = r"(?:\b|(?![A-Za-z0-9_]))"

# High-confidence secret patterns. Each regex requires enough structural
# detail to avoid catching documentation prose. Patterns are
# case-sensitive unless noted. None opens with ``\b``: a key joined to the text
# before it is still a key, and a pattern that opens with plain characters is
# searched about 40 times faster. No pattern may match across a line end.
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "AWS Access Key ID",
        # Real AWS keys are exactly 20 chars: prefix + 16 base32.
        # The prefix is one of: AKIA, AGPA, AIDA, AROA, AIPA, ANPA, ANVA, ASIA, A3T (followed by another letter).
        # We require the FULL 20-char structure to avoid catching the word "AIDA" alone.
        re.compile(r"(?:AKIA|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ASIA)[A-Z0-9]{16}" + _END),
    ),
    (
        "GitHub personal access token",
        # ghp_ followed by 36+ alphanumeric chars.
        re.compile(r"ghp_[A-Za-z0-9]{36,}" + _END),
    ),
    (
        "GitHub OAuth token",
        re.compile(r"gho_[A-Za-z0-9]{36,}" + _END),
    ),
    (
        "GitHub user-to-server token",
        re.compile(r"ghu_[A-Za-z0-9]{36,}" + _END),
    ),
    (
        "GitHub server-to-server token",
        re.compile(r"ghs_[A-Za-z0-9]{36,}" + _END),
    ),
    (
        "GitHub refresh token",
        re.compile(r"ghr_[A-Za-z0-9]{36,}" + _END),
    ),
    (
        "GitLab personal access token",
        re.compile(r"glpat-[A-Za-z0-9_\-]{20,}" + _END),
    ),
    (
        "Slack token",
        re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}-[A-Za-z0-9\-]{10,}-[A-Za-z0-9\-]{20,}" + _END),
    ),
    (
        "Stripe live secret key",
        re.compile(r"sk_live_[A-Za-z0-9]{24,}" + _END),
    ),
    (
        "Stripe restricted live key",
        re.compile(r"rk_live_[A-Za-z0-9]{24,}" + _END),
    ),
    (
        "SendGrid API key",
        re.compile(r"SG\.[A-Za-z0-9_\-]{22}\.[A-Za-z0-9_\-]{43}" + _END),
    ),
    (
        "Google API key",
        re.compile(r"AIza[A-Za-z0-9_\-]{35}" + _END),
    ),
    (
        # Matches any PEM private-key header regardless of algorithm:
        # the algorithm prefix (RSA / DSA / EC / OPENSSH / ENCRYPTED /
        # PGP / future types) varies, but the invariant "PRIVATE KEY"
        # token is what makes the block a secret. Anchoring on that
        # token (with an open-ended uppercase prefix and the optional
        # PGP " BLOCK" suffix) future-proofs against new key types
        # without matching the non-secret PEM blocks that share the
        # same envelope (CERTIFICATE, PUBLIC KEY, DH PARAMETERS).
        # Per RFC 7468, PEM labels are uppercase.
        "Private key block (PEM, any algorithm)",
        re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"),
    ),
    (
        "JWT (3-part Base64URL with realistic payload)",
        # Header.Payload.Signature: each Base64URL segment at least 16 chars,
        # payload at least 60 chars to filter prose mentions of "JWT".
        # No ASCII word character may stand before it: a long base64 line would
        # otherwise be read again from every "eyJ" in it.
        re.compile(r"eyJ(?<![A-Za-z0-9_]eyJ)[A-Za-z0-9_\-]{16,}\.eyJ[A-Za-z0-9_\-]{60,}\.[A-Za-z0-9_\-]{16,}" + _END),
    ),
]


def _texts(raw: bytes, binary_ok: bool) -> Iterator[str]:
    """The text of ``raw``, or each reading of it when it is binary.

    A NUL byte counts as not text: UTF-16 without a byte order mark decodes as UTF-8
    with a NUL between the letters, and no pattern would match it. A binary file is read
    as single bytes and as UTF-16 of either byte order, each with its NUL characters
    kept (they separate words) and dropped (they pad UTF-16 and UTF-32 letters).
    """
    try:
        text = raw.decode("utf-8")
        if "\0" not in text:
            yield text
            return
    except UnicodeDecodeError:
        pass
    if not binary_ok or not (b"\0" in raw or raw.startswith(BINARY_HEADERS)):
        raise UnicodeError("not UTF-8 text")
    for encoding in ("latin-1", "utf-16-le", "utf-16-be"):
        text = raw.decode(encoding, errors="replace")
        yield text
        yield text.replace("\0", "")


def scan(path: Path, *, binary_ok: bool = False) -> list[tuple[int, str, str]]:
    """Findings in ``path`` as ``(line number, pattern label, shortened match)``.

    Raises as :func:`scan_bytes` does, and OSError when the file cannot be read.
    """
    with path.open("rb") as stream:
        return scan_bytes(stream.read(MAX_BYTES + 1), binary_ok=binary_ok)


def scan_bytes(raw: bytes, *, binary_ok: bool = False) -> list[tuple[int, str, str]]:
    """Findings in ``raw``, the content of one file, as :func:`scan` returns them.

    Raises OSError when ``raw`` is larger than ``MAX_BYTES``, and UnicodeError when it is
    not UTF-8 text. With ``binary_ok``, content that holds a NUL byte (an image, a font,
    UTF-16 text) or opens with one of ``BINARY_HEADERS`` is read as bytes instead, so a
    key standing in plain characters is still found. A key in compressed data is not.
    """
    if len(raw) > MAX_BYTES:
        raise OSError(errno.EFBIG, f"larger than {MAX_BYTES} bytes, the most this check reads")
    for text in _texts(raw, binary_ok):
        matches = [(m.start(), label, m.group(0))
                   for label, pattern in SECRET_PATTERNS for m in pattern.finditer(text)]
        if matches:
            line_ends = list(accumulate(map(len, text.splitlines(keepends=True))))
            by_line: dict[int, tuple[str, str]] = {}  # one finding per line
            for start, label, value in matches:
                by_line.setdefault(bisect_right(line_ends, start) + 1, (label, value))
            # Show at most 12 characters, and at most half, of the match, so no value is
            # echoed in full in linter output.
            return [(lineno, label, value[:min(12, len(value) // 2)] + "...")
                    for lineno, (label, value) in sorted(by_line.items())]
    return []
