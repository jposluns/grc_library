#!/usr/bin/env python3
"""Run the full serial audit roster in weighted parallel shards."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
import importlib.util
import json
import math
import os
from pathlib import Path
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[3]
TOOL_PATH = TOOLS.relative_to(ROOT)
FRESHNESS_COUNT = 2
REGRESSION_NUMBER = 36
EXTRA_SUITE_ENV = "GRC_EXTRA_SUITE_ROOT"
STOP_MESSAGE = "Stopping on first failure (freshness preflight or FAIL_FAST=1)."
ECHO_MARKER = ("runner-echo: .claude/skills/corpus-management/tools/run_all_audits.sh "
               "shows this gate's advisory lines on a pass")
GIT_REPO_ENV = frozenset({
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_PREFIX",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_QUARANTINE_PATH",
    "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
})
REGRESSION_SIBLINGS = ("private", "grc_library_private", "grc_library_ref", "grc_library_scratch")


@dataclass(frozen=True)
class Gate:
    number: int
    name: str
    command: tuple[str, ...]
    seconds: float
    timeout: int


@dataclass(frozen=True)
class Result:
    status: int | None
    seconds: float
    output: str
    problem: str = ""
    advisory: tuple[str, ...] = ()


def gate_timeout(seconds: float, concurrency: int) -> int:
    # A weight is a scheduling estimate. Allow for sharing a busy CPU with
    # the other shards even when several cores are visible to this process.
    return max(60, math.ceil(max(2, concurrency) * seconds + 30))


def load_gates(concurrency: int) -> list[Gate]:
    spec = importlib.util.spec_from_file_location("audit_parity", TOOLS / "lint-audit-gate-parity.py")
    parity = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parity)
    try:
        roster = parity.validated_roster(ROOT)
    except parity.ParseError as exc:
        raise ValueError(str(exc)) from exc
    numbers = {str(number) for number, _, _ in roster}
    weights = json.loads((TOOLS.parent / "data" / "audit-gate-weights.json").read_text(encoding="utf-8"))
    if not isinstance(weights, dict) or set(weights) != numbers:
        raise ValueError("audit weights must cover exactly the gate numbers in section 6")

    gates = []
    for number, name, argv in roster:
        seconds = weights[str(number)]
        if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0:
            raise ValueError(f"gate {number} needs a positive scheduling estimate")
        gates.append(Gate(number, name, argv, seconds, gate_timeout(seconds, concurrency)))
    return gates


def partition(gates: list[Gate], count: int, regression_parts: int) -> list[list[Gate]]:
    """Balance longest jobs first, then run each shard's gates in roster order."""
    loads = [0.0] * count
    shards = [[] for _ in loads]
    if regression_parts:
        regression = next(gate for gate in gates if gate.number == REGRESSION_NUMBER)
        for index in range(regression_parts):
            shards[index].append(regression)
            loads[index] = regression.seconds / regression_parts
    for gate in sorted(gates, key=lambda gate: -gate.seconds):
        if regression_parts and gate == regression:
            continue
        index = min(range(count), key=lambda index: loads[index])
        loads[index] += gate.seconds
        shards[index].append(gate)
    order = {gate.number: index for index, gate in enumerate(gates)}
    for index, shard in enumerate(shards):
        prefix = int(index < regression_parts)
        shard[prefix:] = sorted(shard[prefix:], key=lambda gate: order[gate.number])
    return shards


def execute(command, cwd, env, output, timeout, stop, token=None) -> Result:
    start = time.monotonic()
    status = None
    problem = "" if not stop.is_set() else "not run"
    with output.open("xb") as log:
        if not problem:
            try:
                with subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                      stdout=log, stderr=subprocess.STDOUT,
                                      start_new_session=True) as child:
                    try:
                        while True:
                            remaining = start + timeout - time.monotonic()
                            if stop.is_set() or remaining <= 0:
                                problem = "interrupted" if stop.is_set() else f"timeout after {timeout}s"
                                break
                            try:
                                status = child.wait(timeout=min(remaining, 0.5))
                                break
                            except subprocess.TimeoutExpired:
                                pass
                    finally:
                        if status is None:
                            try:
                                os.killpg(child.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                            status = child.wait()
            except OSError as exc:
                problem = f"could not start or wait for command: {exc}"
        if problem:
            log.write((problem + "\n").encode("utf-8", errors="backslashreplace"))
    if problem.startswith("timeout"):
        status = 124
    elif problem:
        status = None
    elif status is not None and status < 0:
        status = 128 - status
    advisory = gate_advisory(output, token, status == 0) if token is not None else ()
    return Result(status, time.monotonic() - start, str(output), problem, advisory)


def gate_advisory(output: Path, token: str, passed: bool) -> tuple[str, ...]:
    lines = output.read_bytes().split(b"\n")
    marker = f"{ECHO_MARKER} {token}".encode()
    opted_in = bool(token) and marker in lines
    if opted_in:
        lines = [line for line in lines if line != marker]
        output.write_bytes(b"\n".join(lines))
    if not passed:
        return ()
    prefixes = (b"DUE-SOON", b"WARN", b"NOTE") if opted_in else (b"DUE-SOON",)
    notes = [line.decode("utf-8", errors="replace") for line in lines if line.startswith(prefixes)]
    if not token:
        notes.insert(0, "NOTE: no random source for the advisory-echo token; "
                     "this gate's advisory WARN/NOTE lines are not shown")
    return tuple(notes)


def regression_environment() -> dict[str, str]:
    return {key: value for key, value in os.environ.items() if key not in GIT_REPO_ENV}


def git(cwd, *args, check=True):
    return subprocess.run(["git", "-C", cwd, *args], env=regression_environment(),
                          check=check, capture_output=True, timeout=60)


def copy_git_state(source: Path, checkout: Path) -> None:
    """Give the copy an independent Git directory, even for a linked worktree."""
    git(source, "clone", "--no-hardlinks", "--no-checkout", "--origin", "audit-source", "--", source, checkout)
    main = git(source, "rev-parse", "--verify", "refs/remotes/origin/main", check=False)
    if main.returncode == 0:
        git(checkout, "update-ref", "refs/remotes/origin/main", main.stdout.decode().strip())
    index_path = git(source, "rev-parse", "--path-format=absolute", "--git-path", "index").stdout
    index = Path(os.fsdecode(index_path).removesuffix("\n"))
    if index.exists():
        shutil.copy2(index, checkout / ".git" / "index")
        shared_path = git(source, "rev-parse", "--path-format=absolute", "--shared-index-path").stdout
        if shared_path:
            shared_index = Path(os.fsdecode(shared_path).removesuffix("\n"))
            shutil.copy2(shared_index, checkout / ".git" / shared_index.name)


def copy_regression_input(source: Path, target: Path) -> None:
    if (source / ".git").exists():
        copy_git_state(source, target)

    def ignore_git(directory, names):
        return {".git"} if Path(directory) == source and ".git" in names else set()

    shutil.copytree(source, target, ignore=ignore_git, dirs_exist_ok=True)


# The operational store's marker file and the GRC_STORE value that says there is no store: the
# texts of lint_common's STORE_MARKER and NO_STORE, which a regression test holds equal to these.
STORE_MARKER = ".grc-ops-store.json"
NO_STORE = "none"


def copies_store(folder: Path) -> bool:
    """Whether the by-name store ``private`` is copied beside a regression checkout: only a folder
    this account can list and enter that holds a readable marker file, and never when GRC_STORE
    says there is no store. Anything else counts as absent here, so an unrelated file, link or
    folder of that name cannot stop gate 36; the gates that read the store refuse an unreadable
    one in the same run."""
    marker = folder / STORE_MARKER
    return (os.environ.get("GRC_STORE") != NO_STORE and os.access(folder, os.R_OK | os.X_OK)
            and os.path.isfile(marker) and os.access(marker, os.R_OK))


def regression_checkout(directory: Path) -> Path:
    """Copy working files and Git state into a checkout private to the shard."""
    checkout = directory / "checkout"
    copy_git_state(ROOT, checkout)
    # Include unstaged changes and nonignored untracked files. Ignored caches
    # and previous test outputs are not inputs to a fresh regression run.
    paths = git(ROOT, "ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout
    for raw_path in dict.fromkeys(paths.split(b"\0")[:-1]):
        path = Path(os.fsdecode(raw_path))
        source = ROOT / path
        if source.is_symlink() or source.is_file():
            target = checkout / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_symlink():
                destination = source.resolve()
                if not destination.is_relative_to(ROOT):
                    raise ValueError(f"regression checkout link leaves repository: {path}")
                target.symlink_to(os.path.relpath(checkout / destination.relative_to(ROOT), target.parent))
            else:
                shutil.copy2(source, target)
    for name in REGRESSION_SIBLINGS:
        sibling = ROOT.parent / name
        if name == "private" and not copies_store(sibling):
            continue
        if sibling.exists() and not sibling.samefile(ROOT):
            copy_regression_input(sibling, directory / name)
    return checkout


def gate_log(log_dir: Path, gate: Gate) -> Path:
    return log_dir / f"gate-{gate.number:03}.log"


def run_gate(gate, log_dir, stop) -> Result:
    try:
        token = secrets.token_hex(16)
    except OSError:
        token = ""
    env = dict(os.environ, GRC_RUNNER_ECHO_TOKEN=token)
    return execute(gate.command, ROOT, env, gate_log(log_dir, gate), gate.timeout, stop, token)


def run_regression_part(gate, here, index, count, log_dir, stop) -> Result:
    output = log_dir / f"regression-{index}.log"
    if stop.is_set():
        output.write_text("regression part did not run\n", encoding="utf-8")
        return Result(None, 0, str(output), "regression part did not run")
    try:
        checkout = regression_checkout(here)
        env = regression_environment()
        env["GITHUB_OUTPUT"] = str(log_dir / f"regression-{index}.outputs")
        if env.get("GRC_STORE") and env["GRC_STORE"] != NO_STORE:
            source = (ROOT / env["GRC_STORE"]).resolve()
            if source.is_relative_to(ROOT):
                store = checkout / source.relative_to(ROOT)
            else:
                store = here / "configured-store"
                if source.exists():
                    copy_regression_input(source, store)
            env["GRC_STORE"] = str(store)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        output.write_text(f"could not prepare regression checkout: {exc}\n", encoding="utf-8")
        return Result(None, 0, str(output), "regression part did not run")
    return execute((*gate.command, "--shard", f"{index}/{count}"), checkout, env,
                   output, gate.timeout, stop)


def run_shard(shard, index, parts, log_dir, stop):
    results = {}
    part = None
    if index < parts:
        regression, *shard = shard
        with tempfile.TemporaryDirectory(prefix="grc-reg-") as workspace:
            part = run_regression_part(regression, Path(workspace), index + 1, parts, log_dir, stop)
    for gate in shard:
        if stop.is_set():
            break
        results[gate.number] = run_gate(gate, log_dir, stop)
    return results, part


def skip_report(parts) -> tuple[str, ...]:
    """Gate 36's skip total over its shards, then each shard's own skip lines, as ASCII."""
    start, total, reporting, lines = "NOTE: skipped tests: ", 0, 0, []
    for part in parts:
        text = Path(part.output).read_bytes().decode("ascii", errors="backslashreplace")
        shown = [line for line in text.split("\n") if line.startswith("NOTE: skipped test")]
        counts = [line.removeprefix(start).partition(" (shard ")[0]
                  for line in shown if line.startswith(start)]
        if counts and counts[-1].isdigit() and len(counts[-1]) < 10:
            total, reporting = total + int(counts[-1]), reporting + 1
        lines += shown
    return (f"{start}{total} (gate 36, {reporting} of {len(parts)} shards reporting)", *lines)


def reconcile_regression(gate, parts, log_dir, stop) -> Result:
    steps = [part for part in parts if part is not None]
    if len(steps) == len(parts) and all(p.status == 0 and not p.problem for p in steps):
        pairs = []
        for index in range(1, len(parts) + 1):
            pairs.extend(("0", str(log_dir / f"regression-{index}.outputs")))
        command = ("python3", "-I", str(TOOL_PATH / "reconcile-regression-shards.py"),
                   "--shard-outputs", str(len(parts)), *pairs)
        verified = execute(command, ROOT, os.environ, log_dir / "regression-reconcile.log",
                           gate.timeout, stop)
        if verified.status == 2 and not verified.problem:
            # The verifier could not read or validate the shard outputs.
            verified = Result(2, verified.seconds, verified.output, "invalid regression shard outputs")
        steps.append(verified)
    output = gate_log(log_dir, gate)
    with output.open("xb") as merged:
        for step in steps:
            merged.write(f"\n=== {step.output} (exit {step.status}) ===\n".encode())
            with Path(step.output).open("rb") as source:
                shutil.copyfileobj(source, merged)
    if any(part is None for part in parts):
        return Result(None, 0, str(output), "regression part did not run")
    problem = next((step.problem for step in steps if step.problem), "")
    statuses = [step.status for step in steps]
    if None in statuses:
        status = None
    else:
        status = 2 if 2 in statuses else next((rc for rc in statuses if rc != 0), 0)
    return Result(status, max(step.seconds for step in steps), str(output), problem,
                  skip_report(parts) if status == 0 else ())


def print_gate(gate: Gate, result: Result) -> None:
    label = f"[{gate.number:3}] {gate.name:<58} ..."
    if result.status == 0 and not result.problem:
        print(f"{label} OK")
        for line in result.advisory:
            print(f"      {line}")
    else:
        reason = result.problem or f"rc={result.status}"
        print(f"{label} FAIL ({reason}) {result.output}")


def report_results(gates, results, log_dir):
    report = {gate.number: {"name": gate.name, **asdict(results[gate.number])}
              for gate in gates if gate.number in results}
    (log_dir / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def summarize(gates: list[Gate], results: dict[int, Result], log_dir: Path) -> int:
    failures = []
    for gate in gates:
        if gate.number not in results:
            output = gate_log(log_dir, gate)
            if not output.exists():
                output.write_text("gate did not run\n", encoding="utf-8")
            results[gate.number] = Result(None, 0, str(output), "gate did not run")
        result = results[gate.number]
        print_gate(gate, result)
        if result.status != 0 or result.problem:
            runner_error = result.status is None or (result.status == 2 and bool(result.problem))
            failures.append((gate.name, runner_error))
    report_results(gates, results, log_dir)
    print()
    print("------------------------------------------------------------")
    if failures:
        print(f"{len(failures)} of {len(gates)} audit gate(s) failed:")
        for name, _ in failures:
            print(f"  - {name}")
        return 2 if any(runner_error for _, runner_error in failures) else 1
    print(f"All {len(gates)} audit gates passed.")
    return 0


def run(gates, count, log_dir, stop):
    results = {}
    fail_fast = os.environ.get("FAIL_FAST") == "1"
    # In FAIL_FAST mode, running in order avoids starting any later gate
    # before knowing whether the current gate passed.
    ordered = gates if fail_fast else gates[:FRESHNESS_COUNT]
    for gate in ordered:
        result = run_gate(gate, log_dir, stop)
        results[gate.number] = result
        if result.status != 0 or result.problem:
            for completed in ordered[:len(results)]:
                print_gate(completed, results[completed.number])
            report_results(ordered, results, log_dir)
            print()
            print(STOP_MESSAGE)
            return result.status or 2
    if fail_fast:
        return summarize(gates, results, log_dir)

    pending = gates[FRESHNESS_COUNT:]
    regression = next(gate for gate in pending if gate.number == REGRESSION_NUMBER)
    part_count = 0
    print(f"Running {len(gates)} audit gates in {count} shards. Logs: {log_dir}", flush=True)
    if count > 1:
        if EXTRA_SUITE_ENV in os.environ:
            # Gate 36 must run whole with an extra suite configured. Its fixtures
            # in tests/tmp must be gone before concurrent gates scan the root.
            results[regression.number] = run_gate(regression, log_dir, stop)
            pending = [gate for gate in pending if gate != regression]
        else:
            part_count = min(count, 6)
    shards = partition(pending, count, part_count)
    with ThreadPoolExecutor(max_workers=count) as pool:
        futures = [pool.submit(run_shard, shard, i, part_count, log_dir, stop)
                   for i, shard in enumerate(shards) if shard]
        parts = []
        for future in futures:
            shard_results, part = future.result()
            results.update(shard_results)
            parts.append(part)
    if part_count:
        results[regression.number] = reconcile_regression(regression, parts[:part_count], log_dir, stop)
    return summarize(gates, results, log_dir)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cpu_count = getattr(os, "process_cpu_count", os.cpu_count)
    parser.add_argument("--shards", type=int, default=min(cpu_count() or 1, 8))
    args = parser.parse_args()
    if args.shards < 1:
        parser.error("--shards must be positive")
    stop = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())
    try:
        gates = load_gates(args.shards)
        if args.shards > len(gates) - FRESHNESS_COUNT:
            parser.error("more shards than gates after freshness preflight")
        log_dir = Path(tempfile.mkdtemp(prefix="grc-audits-")).resolve()
        print(f"Audit logs: {log_dir}", flush=True)
        if os.environ.get("GRC_STORE") == NO_STORE:
            # Said here because a passing gate's own NO-STORE: line stays hidden.
            print(f"NO-STORE: GRC_STORE={NO_STORE}, so the gates of this run read no "
                  "operational store.", flush=True)
        return run(gates, args.shards, log_dir, stop)
    except (OSError, ValueError, StopIteration) as exc:
        print(f"Cannot run full audit programme: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
