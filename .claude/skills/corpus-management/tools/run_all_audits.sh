#!/usr/bin/env bash
#
# run_all_audits.sh
#
# Single-command audit runner. Executes every section 6 linter and
# generator-check in section 6 order; .github/workflows/quality.yml runs
# only the section 4 CI subset of them. Exits non-zero on the first failure (FAIL_FAST
# mode) or aggregates later failures (default). The first two freshness gates
# always stop the sweep immediately on failure.
#
# Usage:
#   .claude/skills/corpus-management/tools/run_all_audits.sh            # run all gates, aggregate failures
#   FAIL_FAST=1 .claude/skills/corpus-management/tools/run_all_audits.sh  # stop on first failure
#
# Rationale: this script is the single deterministic invocation of the FULL
# sweep, every gate included. Since the gate 36 fast track (maintainer
# directives 2026-11-04 and 2026-11-05), a push no longer runs this script
# itself: the pre-push guard runs every gate here except the linter
# regression test suite (gate 36) one by one, then, on its full path, gate 36
# whole as six parallel local shards with the private store present (its
# site-only fast path leaves gate 36 to the local server run behind the
# local-quality commit status that merge requires). The nightly sweep and
# manual full runs still invoke this script whole, gate 36 included.
# The current sweep covers the full corpus inventory; see
# .claude/skills/corpus-management/specs/specification-audit-programme.md section 6 for the
# canonical inventory and current gate count.
#
# The roster must hold every section 6 gate, as .pre-commit-config.yaml
# does; .github/workflows/quality.yml holds only the CI subset. The
# specification-audit-programme.md document defines the authoritative
# audit-programme architecture.

set -u

# Resolve repository root from the script's own location.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../../../.." && pwd)"
cd "${REPO_ROOT}" || exit 2

FAIL_FAST="${FAIL_FAST:-0}"
TOTAL=0
FAILED=0
FAILED_LIST=()

# A single audit step. Args: <human-name> <command...>
run_gate() {
    local name="$1"
    shift
    TOTAL=$((TOTAL + 1))
    printf '[%3s] %-58s ... ' "${gate_number:-?}" "${name}"
    local output
    # A new random token for this gate run, passed to the gate alone in
    # GRC_RUNNER_ECHO_TOKEN; see the marker below. Drawn from a CSPRNG (Python's
    # secrets module, which every gate already needs, else /dev/urandom). If both
    # fail the token stays empty, no gate opts in, and the run says so rather than
    # hiding advisory lines silently.
    local token
    token="$(python3 -c 'import secrets; print(secrets.token_hex(16))' 2>/dev/null)"
    [[ "${token}" =~ ^[0-9a-f]{32}$ ]] || token="$(od -An -N16 -tx1 /dev/urandom 2>/dev/null | tr -d ' \n')"
    [[ "${token}" =~ ^[0-9a-f]{32}$ ]] || token=""
    output="$(GRC_RUNNER_ECHO_TOKEN="${token}" "$@" 2>&1)"
    local rc=$?
    if [ ${rc} -eq 0 ]; then
        echo "OK"
        [ -n "${token}" ] || echo "      NOTE: no random source for the advisory-echo token; this gate's advisory WARN/NOTE lines are not shown"
        # A passing gate's output stays hidden, except advisory lines. Every gate
        # shows lines that start with DUE-SOON (gate 72's due-soon band), so a
        # lapse shows at resume. A gate whose output has the exact marker line
        # below, followed by a space and this run's token, also shows lines that
        # start with WARN or NOTE; only gates 6, 36, 72, 106 and 113 print it
        # (RUNNER_ECHO_MARKER in their scripts, printed only when
        # GRC_RUNNER_ECHO_TOKEN is set), gate 6 for its UNPINNED and
        # UNREGISTERED count line, gate 36 for its skipped-test lines, gate 72
        # for its stale, future-dated and untiered lines, gate 106 for its
        # low-headroom line and gate 113 for its OPEN classifications and
        # adopter-area paths. The key is a line the gate
        # declares in its own output, not its script path, so a rename, move or
        # other invocation path of the script cannot switch the echo off. The
        # token is the part data cannot forge: the marker text is public, and gate
        # 93 puts record IDs into its WARN lines unescaped, so a record ID holding
        # the marker alone would switch the echo on. With no token, no gate opts
        # in. It is opt-in per gate, not a generic WARN echo: gate 93 (relationship
        # model) passes while it prints hundreds of advisory WARN lines (382 on
        # 2026-09-30), which would bury gate 72's.
        local marker="runner-echo: .claude/skills/corpus-management/tools/run_all_audits.sh shows this gate's advisory lines on a pass"
        local advisory='^DUE-SOON'
        if [ -n "${token}" ] \
            && printf '%s\n' "${output}" | grep -xF -- "${marker} ${token}" >/dev/null; then
            advisory='^(DUE-SOON|WARN|NOTE)'
        fi
        printf '%s\n' "${output}" | grep -E "${advisory}" | sed 's/^/      /' || true
    else
        echo "FAIL (rc=${rc})"
        echo "${output}" | sed 's/^/      /'
        FAILED=$((FAILED + 1))
        FAILED_LIST+=("${name}")
        if [ "${FRESHNESS_PREFLIGHT:-0}" = "1" ] || [ "${FAIL_FAST}" = "1" ]; then
            echo ""
            echo "Stopping on first failure (freshness preflight or FAIL_FAST=1)."
            exit ${rc}
        fi
    fi
}

echo "Running full audit programme (${REPO_ROOT})"
# Said here because a passing gate's own NO-STORE: line stays hidden.
if [ "${GRC_STORE:-}" = none ]; then
    echo "NO-STORE: GRC_STORE=none, so the gates of this run read no operational store."
fi
echo ""

# Read and validate every command before either freshness gate runs.
GATE_COMMANDS="$(python3 -I "${SCRIPT_DIR}/lint-audit-gate-parity.py" --roster-commands "${SCRIPT_DIR}/run_all_audits.sh")" || exit 2
[ -n "${GATE_COMMANDS}" ] || exit 2
mapfile -t GATE_ROWS <<< "${GATE_COMMANDS}"
for gate_row in "${GATE_ROWS[@]}"; do
    IFS='|' read -r gate_number gate_name gate_command <<< "${gate_row}"
    IFS=' ' read -r -a gate_argv <<< "${gate_command}"
    FRESHNESS_PREFLIGHT=0
    [ "${TOTAL}" -ge 2 ] || FRESHNESS_PREFLIGHT=1
    run_gate "${gate_name}" "${gate_argv[@]}"
done
if [ "${TOTAL}" -ne "${#GATE_ROWS[@]}" ]; then
    echo "Audit dispatch count differs from the validated roster." >&2
    exit 2
fi

# ----------------------------------------------------------------------
# Summary
# ----------------------------------------------------------------------
echo ""
echo "------------------------------------------------------------"
if [ ${FAILED} -eq 0 ]; then
    echo "All ${TOTAL} audit gates passed."
    exit 0
else
    echo "${FAILED} of ${TOTAL} audit gate(s) failed:"
    for n in "${FAILED_LIST[@]}"; do
        echo "  - ${n}"
    done
    exit 1
fi
