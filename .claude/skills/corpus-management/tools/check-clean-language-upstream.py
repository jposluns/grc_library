#!/usr/bin/env python3
"""Clean-Language skill upstream-drift check: report when the vendored
`.claude/skills/cleanlanguage/` skill has diverged from its upstream at
github.com/jposluns/cleanlanguage, so a maintainer-invisible upstream update is surfaced.

The skill is Jeff Posluns's, vendored into this repo (see the skill's PROVENANCE.md). Upstream
advances without a heads-up, so a monthly time-bounded follow-up in the maintainer's private
backlog runs this check in the maintainer's own workflow. It compares each vendored file's git
blob SHA (``git hash-object``) against the upstream blob SHA (``gh api ... contents ... --jq
.sha``); a mismatch is DRIFT, which this check REPORTS ONLY.

REPORT-ONLY. Re-vendoring is suspended. The copy is a pre-rule install held under fleet rule
FR-PIN-1 (r24 §8c). That status is inferred from the vendoring date; posluns's §8c record for the
copy has not yet been received. The copy changes only by an owner-reviewed, verified advance to a
formal release, with its change-management review recorded before the advance merges (the skill's
PROVENANCE.md, under Staying current). DRIFT is never a direction to re-fetch or re-vendor, and the
report says so; ``drift_report`` builds it and the self-test checks that it gives no re-vendoring
command.

The tracked set is EVERY vendored file, keyed by its LOCAL path with its correct UPSTREAM path.
They differ: from release v1.0.15 upstream ships the skill in a plugin, with ``SKILL.md`` and
``references/`` under ``cleanlanguage/skills/cleanlanguage/``, the agent file and icon assets as
plugin-level files under ``cleanlanguage/``, and ``LICENSE`` and ``NOTICE.md`` as upstream REPO-ROOT
files.
The two binary icon assets and the legal files (LICENSE / NOTICE) are tracked too, so an upstream
attribution or licence change does not go silent (defence in depth).

ADVISORY (not a gate): it REPORTS drift for the maintainer to record, and exits 0 on both in-sync
and drift so it never blocks; exit 2 only if the local skill dir or ``gh`` is unavailable (so a
network / auth problem is loud, not silently read as in-sync). GitHub has no egress issue here.

Usage:
    python3 .claude/skills/corpus-management/tools/check-clean-language-upstream.py            # check drift, report only
    python3 .claude/skills/corpus-management/tools/check-clean-language-upstream.py --self-test

Exit codes: 0 checked (in-sync OR drift, both reported); 2 the local skill dir is missing or ``gh``
failed (an unverifiable state, surfaced loud rather than assumed in-sync).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
SKILL_DIR = REPO_ROOT / ".claude" / "skills" / "cleanlanguage"
UPSTREAM_BASE = "repos/jposluns/cleanlanguage/contents"
# Every vendored file: LOCAL path (relative to the skill dir) -> UPSTREAM contents path.
# The upstream paths differ by file: skill content is under ``cleanlanguage/skills/cleanlanguage/``,
# the agent file and icon assets are plugin-level files under ``cleanlanguage/``, and LICENSE and
# NOTICE.md are upstream REPO-ROOT files.
FILES = {
    "SKILL.md": "cleanlanguage/skills/cleanlanguage/SKILL.md",
    "references/examples.md": "cleanlanguage/skills/cleanlanguage/references/examples.md",
    "references/context-modes.md": "cleanlanguage/skills/cleanlanguage/references/context-modes.md",
    "references/qa-checklist.md": "cleanlanguage/skills/cleanlanguage/references/qa-checklist.md",
    "references/anti-patterns.md": "cleanlanguage/skills/cleanlanguage/references/anti-patterns.md",
    "agents/openai.yaml": "cleanlanguage/agents/openai.yaml",
    "assets/CL_icon.svg": "cleanlanguage/assets/CL_icon.svg",
    "assets/CL_icon.png": "cleanlanguage/assets/CL_icon.png",
    "LICENSE": "LICENSE",
    "NOTICE.md": "NOTICE.md",
}
# Printed with every DRIFT report: the report never directs re-vendoring (FR-PIN-1 r24 §8c).
SUSPENDED_NOTE = ("REPORT ONLY: re-vendoring is suspended. The vendored copy changes only by an "
                  "owner-reviewed, verified advance with its change-management review recorded "
                  "before merge; see .claude/skills/cleanlanguage/PROVENANCE.md (Staying current). "
                  "Record this report; do not re-fetch or re-vendor.")
# Phrases of the former re-vendoring direction; drift_report must print none of them.
REVENDOR_DIRECTIONS = ("re-fetch and re-vendor them", "Re-vendor each", "base64 -d")


def classify(local_shas: dict[str, str | None], upstream_shas: dict[str, str | None]) -> list[str]:
    """PURE: return the sorted list of files that DRIFT (local != upstream, or either side
    missing). A file missing on EITHER side is drift, whether it is present-with-value-None or
    ABSENT as a key: the union of both key sets is iterated so an upstream-only or local-only file
    is never silently treated as in-sync (in the earlier repository, a version iterated only local
    keys and so missed a file present upstream but absent locally)."""
    drift = []
    for f in set(local_shas) | set(upstream_shas):
        loc, up = local_shas.get(f), upstream_shas.get(f)
        if loc is None or up is None or loc != up:
            drift.append(f)
    return sorted(drift)


def drift_report(drift: list[str], local_shas: dict[str, str | None],
                 upstream_shas: dict[str, str | None]) -> list[str]:
    """PURE: the lines printed for a non-empty DRIFT list. Report only: they name each drifted
    file and its two short SHAs and end with SUSPENDED_NOTE; they give no re-vendoring command."""
    lines = [f"DRIFT: {len(drift)} vendored clean-language file(s) differ from upstream "
             f"jposluns/cleanlanguage (report only; nothing is re-fetched or re-vendored):"]
    for f in drift:
        lines.append(f"  {f} (upstream {FILES.get(f, '?')}): "
                     f"local={(local_shas.get(f) or 'MISSING')[:8]} "
                     f"upstream={(upstream_shas.get(f) or 'MISSING')[:8]}")
    lines.append(SUSPENDED_NOTE)
    return lines


def _local_sha(rel: str) -> str | None:
    p = SKILL_DIR / rel
    if not p.is_file():
        return None
    try:
        return subprocess.check_output(["git", "hash-object", str(p)], text=True).strip()
    except (subprocess.CalledProcessError, OSError):
        return None


def _upstream_sha(upstream_path: str) -> str | None:
    try:
        out = subprocess.check_output(
            ["gh", "api", f"{UPSTREAM_BASE}/{upstream_path}", "--jq", ".sha"], text=True).strip()
        return out or None
    except (subprocess.CalledProcessError, OSError):
        return None


def _self_test() -> int:
    checks = []
    # in-sync: identical shas -> no drift
    checks.append(("in-sync-no-drift", classify({"a": "x", "b": "y"}, {"a": "x", "b": "y"}) == []))
    # changed sha -> drift
    checks.append(("changed-sha-drift", classify({"a": "x"}, {"a": "z"}) == ["a"]))
    # missing upstream (present-None) -> drift (not silently in-sync)
    checks.append(("missing-upstream-none-drift", classify({"a": "x"}, {"a": None}) == ["a"]))
    # missing local (present-None) -> drift
    checks.append(("missing-local-none-drift", classify({"a": None}, {"a": "x"}) == ["a"]))
    # ABSENT KEY upstream-only (local key entirely missing) -> drift
    checks.append(("absent-local-key-drift", classify({}, {"a": "x"}) == ["a"]))
    # ABSENT KEY local-only (upstream key entirely missing) -> drift
    checks.append(("absent-upstream-key-drift", classify({"a": "x"}, {}) == ["a"]))
    # mixed, one changed one same -> only the changed one, sorted
    checks.append(("mixed", classify({"a": "x", "b": "y"}, {"a": "x", "b": "z"}) == ["b"]))
    # union with disjoint keys -> both drift, sorted
    checks.append(("disjoint-union", classify({"a": "x"}, {"b": "y"}) == ["a", "b"]))
    # report only: a drift report ends with the suspension note and gives no re-vendoring command
    report = drift_report(["SKILL.md"], {"SKILL.md": "1" * 40}, {"SKILL.md": "2" * 40})
    checks.append(("report-ends-with-suspension-note", report[-1] == SUSPENDED_NOTE))
    checks.append(("report-gives-no-revendor-command",
                   not any(p in line for p in REVENDOR_DIRECTIONS for line in report)))
    checks.append(("report-names-the-drifted-file",
                   any(line.startswith("  SKILL.md (upstream ") for line in report)))
    bad = [n for n, ok in checks if not ok]
    if bad:
        print(f"check-clean-language-upstream self-test: FAIL {bad}")
        return 1
    print(f"check-clean-language-upstream self-test: OK ({len(checks)} checks)")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv[1:])
    if args.self_test:
        return _self_test()
    if not SKILL_DIR.is_dir():
        print(f"ERROR: vendored skill dir not found at {SKILL_DIR} (nothing to check).", file=sys.stderr)
        return 2
    local = {rel: _local_sha(rel) for rel in FILES}
    upstream = {rel: _upstream_sha(FILES[rel]) for rel in FILES}
    if all(v is None for v in upstream.values()):
        print("ERROR: could not read ANY upstream blob SHA via `gh api` (auth / network / repo "
              "moved?). Cannot verify drift; not assuming in-sync.", file=sys.stderr)
        return 2
    drift = classify(local, upstream)
    if not drift:
        print(f"OK: all {len(FILES)} vendored clean-language file(s) are IN SYNC with upstream "
              f"jposluns/cleanlanguage.")
        return 0
    for line in drift_report(drift, local, upstream):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
