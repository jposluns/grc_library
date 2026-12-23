"""Exercise the audit runners using the shipped inventory and instrumented gates."""

from hashlib import sha256
import json
import re
import runpy
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest


SKILL = Path(__file__).resolve().parents[1]
TOOLS = Path(".claude/skills/corpus-management/tools")
PARITY = TOOLS / "lint-audit-gate-parity.py"
SERIAL = TOOLS / "run_all_audits.sh"
PARALLEL = TOOLS / "run_all_audits_parallel.py"
REGRESSION = str(TOOLS / "run-linter-regression.py")
METADATA = str(TOOLS / "lint-metadata.py")
FRESHNESS = str(TOOLS / "lint-document-date-staleness.py")
RECONCILE = TOOLS / "reconcile-regression-shards.py"
ROSTER = TOOLS.parent / "data/audit-gates.txt"
SPEC = TOOLS.parent / "specs/specification-audit-programme.md"
MARKER = f"runner-echo: {SERIAL} shows this gate's advisory lines on a pass"


class ParallelAuditTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="audit-runners-")
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name)
        # A valid checkout may itself have a conventional sibling name.
        self.root = self.base / "grc_library_scratch"
        for rel in (ROSTER, SPEC, SERIAL, PARALLEL, PARITY, RECONCILE):
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SKILL / rel.relative_to(TOOLS.parent), path)
        bindir = self.base / "bin"
        bindir.mkdir()
        stub = bindir / "python3"
        stub.write_text(
            "#!/bin/bash\n"
            'if [[ "${1:-}" == -c || ( "${1:-}" == -I && "${2:-}" == -c ) '
            f'|| "${{2:-}}" == "{RECONCILE}" || "${{3:-}}" == --roster-commands '
            f'|| "${{1:-}}" == "{REGRESSION}" && "${{2:-}}" == --shard ]]; then\n'
            f'    exec {shlex.quote(sys.executable)} "$@"\n'
            "fi\n"
            '[[ -z "${CALLS:-}" ]] || printf "%s\\n" "$*" >> "$CALLS"\n'
            'printf "%s\\n" "$*"\n'
            '[[ "${1:-}" != -I ]] || shift\n'
            f'if [[ "$1" == "{METADATA}" ]]; then\n'
            '    echo "DUE-SOON fixture due line"\n'
            f'    printf "%s %s\\n" {shlex.quote(MARKER)} "$GRC_RUNNER_ECHO_TOKEN"\n'
            '    echo "WARN fixture warning"\n'
            '    echo "NOTE fixture note"\n'
            f'elif [[ "$1" == "{TOOLS / "lint-language.py"}" ]]; then\n'
            f'    printf "%s %s\\n" {shlex.quote(MARKER)} forged-token\n'
            '    echo "WARN unopted warning"\n'
            'fi\n'
            'if [[ "$1" == "${HANG_GATE:-}" ]]; then\n'
            '    echo "started hanging gate"\n'
            '    [[ -z "${READY:-}" ]] || echo "$$" > "$READY"\n'
            '    exec sleep 20\n'
            'fi\n'
            'if [[ "$1" == "${KILL_GATE:-}" ]]; then\n'
            '    kill -KILL "$$"\n'
            'fi\n'
            'if [[ "$1" == "${FAIL_GATE:-}" ]]; then\n'
            '    echo "deliberate gate failure" >&2\n'
            '    exit "${FAIL_STATUS:-7}"\n'
            'fi\n',
            encoding="utf-8",
        )
        stub.chmod(0o700)
        self.env = {"PATH": os.pathsep.join((str(bindir), os.environ["PATH"])),
                    "LC_ALL": "C", "TMPDIR": str(self.base)}
        rows = self.invoke([sys.executable, "-I", str(PARITY), "--roster-commands", str(SERIAL)])
        self.assertEqual(rows.returncode, 0, rows.stderr)
        self.commands = [line.split("|", 2)[2].removeprefix("python3 ")
                         for line in rows.stdout.splitlines()]
        numbers = [line.split("|", 1)[0] for line in rows.stdout.splitlines()]
        (self.root / ROSTER.with_name("audit-gate-weights.json")).write_text(
            json.dumps(dict.fromkeys(numbers, 1)), encoding="utf-8")
        self.calls = self.base / "serial-calls"

    def invoke(self, command, **extra):
        return subprocess.run(command, cwd=self.root, env=dict(self.env, **extra),
                              capture_output=True, text=True, timeout=45)

    def serial(self, **extra):
        return self.invoke(["bash", str(SERIAL)], CALLS=str(self.calls), **extra)

    def parallel(self, shards=1, *, mutation="", **extra):
        command = [sys.executable, "-I"]
        if mutation:
            command += ["-c", """import runpy
import sys
sys.argv = sys.argv[1:]
main = runpy.run_path(sys.argv[0])["main"]
scope = main.__globals__
""" + mutation + "\nsys.exit(main())"]
        process = self.invoke(command + [str(PARALLEL), "--shards", str(shards)], **extra)
        if not process.stdout.startswith("Audit logs: "):
            return process, {}
        log_path = Path(process.stdout.splitlines()[0].removeprefix("Audit logs: "))
        return process, json.loads((log_path / "results.json").read_text(encoding="utf-8"))

    def git(self, *args, input=None, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.root, env=self.env, input=input,
                              text=True, capture_output=True, check=True, timeout=15).stdout.strip()

    def commit_fixture(self, checkout):
        self.git("init", "-q", cwd=checkout)
        self.git("add", ".", cwd=checkout)
        tree = self.git("write-tree", cwd=checkout)
        commit = self.git("hash-object", "-t", "commit", "-w", "--stdin", cwd=checkout, input=(
            f"tree {tree}\nauthor Fixture <fixture@example.invalid> 1 +0000\n"
            "committer Fixture <fixture@example.invalid> 1 +0000\n\nFixture\n"))
        self.git("update-ref", "HEAD", commit, cwd=checkout)

    def regression_fixture(self):
        tests = self.root / TOOLS.parent / "tests"
        tests.mkdir()
        (tests / "test_fixture.py").write_text("# fixture\n", encoding="utf-8")
        (self.root / REGRESSION).write_text("""
from pathlib import Path
import os
import subprocess
import sys

first = sys.argv[-1] == '1/2'
assert sys.argv[1] == '--shard'
for key in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_PREFIX'):
    assert key not in os.environ, key
assert subprocess.check_output(['git', 'show', ':tracked'], text=True).strip() == 'staged'
assert Path('tracked').read_text() == 'unstaged'
assert Path('untracked').read_text() == 'untracked'
assert not Path('../grc_library_scratch').exists()
for sibling in (Path('../private'), Path(os.environ['GRC_STORE'])):
    path = sibling / 'data'
    assert path.read_text() == 'source'
    assert subprocess.check_output(['git', 'show', 'HEAD:data'], cwd=sibling, text=True) == 'original'
    assert subprocess.check_output(['git', 'show', ':data'], cwd=sibling, text=True) == 'staged'
    path.write_text('modified')
    subprocess.run(['git', 'add', '--', 'data'], cwd=sibling, check=True)
print('regression part', sys.argv[-1])
if first and os.environ.get('PART_STATUS'):
    sys.exit(int(os.environ['PART_STATUS']))
if first and os.environ.get('OMIT_OUTPUT'):
    sys.exit(0)
with open(os.environ['GITHUB_OUTPUT'], 'w') as output:
    units = 'b' if first and os.environ.get('OTHER_UNITS') else 'a'
    output.write(f"units_sha256={units * 64}\\nselected_sha256={int(first):064x}\\n"
                 f"credited<<END\\ntests.test_fixture: {int(first)}\\nEND\\n")
""", encoding="utf-8")
        file = self.root / "tracked"
        file.write_text("original", encoding="utf-8")
        self.commit_fixture(self.root)
        file.write_text("staged", encoding="utf-8")
        self.git("add", "--", "tracked")
        file.write_text("unstaged", encoding="utf-8")
        (self.root / "untracked").write_text("untracked", encoding="utf-8")
        private = self.base / "private"
        private.mkdir()
        (private / "data").write_text("original", encoding="utf-8")
        self.mark(private)
        self.commit_fixture(private)
        store = self.base / "host-store"
        self.git("worktree", "add", "--detach", str(store), cwd=private)
        for folder in (private, store):
            (folder / "data").write_text("staged", encoding="utf-8")
            self.git("add", "--", "data", cwd=folder)
            (folder / "data").write_text("source", encoding="utf-8")

    @staticmethod
    def mark(folder):
        (folder / ".grc-ops-store.json").write_text('{"schema": 1, "store_id": "fixture"}\n',
                                                    encoding="utf-8")

    def store_fixture(self):
        """regression_fixture with nothing beside the repository but what the test puts there, and
        a regression stub that prints its GRC_STORE and what ../private holds (None when absent)."""
        self.regression_fixture()
        shutil.rmtree(self.base / "private")
        shutil.rmtree(self.base / "host-store")
        (self.root / REGRESSION).write_text("""
from pathlib import Path
import os
import sys

first = sys.argv[-1] == '1/2'
private = Path('../private')
store = os.environ.get('GRC_STORE')
held = sorted(path.name for path in private.iterdir()) if os.path.lexists(private) else None
named = sorted(path.name for path in Path(store).iterdir()) if store and Path(store).is_dir() else None
print('saw', store, held, named)
with open(os.environ['GITHUB_OUTPUT'], 'w') as output:
    output.write(f"units_sha256={'a' * 64}\\nselected_sha256={int(first):064x}\\n"
                 f"credited<<END\\ntests.test_fixture: {int(first)}\\nEND\\n")
""", encoding="utf-8")
        return self.base / "private"

    def assert_regression_saw(self, expected, **extra):
        process, results = self.parallel(2, **extra)
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertEqual(results["36"]["status"], 0)
        for part in (1, 2):
            log = Path(results["36"]["output"]).with_name(f"regression-{part}.log").read_text()
            self.assertRegex(log, r"(?m)^saw " + expected + r"$")

    def test_same_gate_set_and_arguments_as_serial(self):
        serial = self.serial()
        parallel, results = self.parallel()
        self.assertEqual(serial.returncode, 0, serial.stderr)
        self.assertEqual(parallel.returncode, 0, parallel.stderr)
        self.assertEqual(len(results), 105)
        self.assertEqual(self.calls.read_text().splitlines(), self.commands)
        actual = [Path(entry["output"]).read_text().splitlines()[0] for entry in results.values()]
        self.assertEqual(actual, self.commands)
        self.assertEqual(actual.count(REGRESSION), 1)

    def test_same_passing_lines_and_token_handling_as_serial(self):
        serial = self.serial()
        parallel, results = self.parallel()
        self.assertEqual((serial.returncode, parallel.returncode), (0, 0))
        passing = [line for line in serial.stdout.split("\n") if line.startswith(("[", "      "))]
        self.assertEqual(sum(line.endswith(" ... OK") for line in passing), 105)
        self.assertIn("      WARN fixture warning", passing)
        self.assertIn("      NOTE fixture note", passing)
        self.assertIn("      DUE-SOON fixture due line", passing)
        self.assertNotIn("      WARN unopted warning", passing)
        self.assertEqual([line for line in parallel.stdout.split("\n")
                          if line.startswith(("[", "      "))], passing)
        self.assertNotIn(MARKER, Path(results["1"]["output"]).read_text())

    def test_serial_runner_accepts_symlinked_checkout(self):
        alias = self.base / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        process = self.invoke(["bash", str(alias / SERIAL)], CALLS=str(self.calls))
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertEqual(self.calls.read_text().splitlines(), self.commands)

    def test_failure_keeps_status_gate_number_and_log(self):
        for status in ("7", "2"):
            with self.subTest(status=status):
                parallel, results = self.parallel(FAIL_GATE=METADATA, FAIL_STATUS=status)
                serial = self.serial(FAIL_GATE=METADATA, FAIL_STATUS=status)
                self.assertEqual((serial.returncode, parallel.returncode), (1, 1),
                                 parallel.stdout + parallel.stderr)
                failed = results["1"]
                self.assertEqual(failed["status"], int(status))
                output = Path(failed["output"])
                self.assertTrue(output.is_absolute())
                self.assertIn(f"Metadata audit{' ' * 44} ... FAIL (rc={status}) {output}", parallel.stdout)
                self.assertIn("deliberate gate failure", output.read_text())
                self.assertIn("1 of 105 audit gate(s) failed:", parallel.stdout)

    def test_signal_death_keeps_shell_status_and_fails_run(self):
        process, results = self.parallel(KILL_GATE=METADATA)
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        self.assertEqual(results["1"]["status"], 137)
        self.assertIn("FAIL (rc=137)", process.stdout)

    def test_interrupt_reports_failure_and_stops_the_gate(self):
        for sig in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=sig.name):
                ready = self.base / f"ready-{sig.name}"
                child_pid = None
                command = [sys.executable, "-I", str(PARALLEL), "--shards", "1"]
                env = dict(self.env, HANG_GATE=METADATA, READY=str(ready))
                with subprocess.Popen(command, cwd=self.root, env=env, text=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE) as runner:
                    try:
                        deadline = time.monotonic() + 10
                        while time.monotonic() < deadline and runner.poll() is None:
                            if ready.exists() and (pid := ready.read_text().strip()):
                                child_pid = int(pid)
                                break
                            time.sleep(0.01)
                        self.assertIsNotNone(child_pid, "gate never started")
                        runner.send_signal(sig)
                        stdout, stderr = runner.communicate(timeout=10)
                        self.assertEqual(runner.returncode, 2, stdout + stderr)
                        self.assertIn("FAIL (interrupted)", stdout)
                        with self.assertRaises(ProcessLookupError):
                            os.kill(child_pid, 0)
                    finally:
                        if runner.poll() is None:
                            runner.kill()
                        if child_pid is not None:
                            try:
                                os.killpg(child_pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass

    def test_whole_regression_finishes_before_concurrent_gates(self):
        for value in ("", str(self.base / "extra")):
            with self.subTest(extra=value):
                process, results = self.parallel(2, GRC_EXTRA_SUITE_ROOT=value, mutation="""
run_shard = scope["run_shard"]
def check_order(shard, index, parts, log_dir, stop):
    log = log_dir / "gate-036.log"
    assert log.exists() and log.read_text().strip().endswith("run-linter-regression.py")
    assert scope["REGRESSION_NUMBER"] not in {gate.number for gate in shard}
    return run_shard(shard, index, parts, log_dir, stop)
scope["run_shard"] = check_order
""")
                self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
                self.assertEqual(results["36"]["status"], 0)
                self.assertEqual(Path(results["36"]["output"]).read_text().strip(), REGRESSION)

    def test_unreached_gate_fails_the_run(self):
        parallel, results = self.parallel(mutation="""
partition = scope["partition"]
scope["partition"] = lambda gates, count, parts: partition(
    [gate for gate in gates if gate.number != 1], count, parts
)
""")
        self.assertEqual(parallel.returncode, 2, parallel.stdout)
        self.assertIsNone(results["1"]["status"])
        self.assertIn("FAIL (gate did not run)", parallel.stdout)

    def test_roster_drift_stops_before_any_gate(self):
        roster = self.root / ROSTER
        original = roster.read_text()
        rows = original.splitlines(keepends=True)
        for invalid in (
                "".join(rows[:40]),
                original.replace("Metadata audit", "Renamed audit", 1),
                original.replace("tools/lint-metadata.py", "tools/lint-language.py", 1),
                original.replace("tools/build-taxonomy.py --check", "tools/build-taxonomy.py", 1),
                original + "run_gate() {\n",
                None):
            with self.subTest(case="missing" if invalid is None else len(invalid)):
                if invalid is None:
                    roster.unlink()
                else:
                    roster.write_text(invalid)
                for run in (self.serial, lambda: self.parallel()[0]):
                    process = run()
                    self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
                    self.assertNotIn(" ... OK", process.stdout)
                    self.assertFalse(self.calls.exists())
        roster.write_text(original)
        (self.root / SPEC).unlink()
        for process in (self.serial(), self.parallel()[0]):
            self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
            self.assertNotIn(" ... OK", process.stdout)

    def skip_one_dispatch(self):
        runner = self.root / SERIAL
        text = runner.read_text()
        loop = 'for gate_row in "${GATE_ROWS[@]}"; do\n'
        runner.write_text(text.replace(loop, loop + '    [[ "$gate_row" == 36\\|* ]] && continue\n'))
        return sha256(runner.read_bytes()).hexdigest()

    def test_dispatcher_skip_is_refused(self):
        self.skip_one_dispatch()
        for process in (self.serial(), self.parallel()[0]):
            self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
            self.assertIn("dispatcher differs", process.stderr)

    def test_dispatch_count_detects_a_skipped_gate_even_with_updated_pin(self):
        digest = self.skip_one_dispatch()
        parity = self.root / PARITY
        source = parity.read_text()
        patched, count = re.subn(r'SERIAL_RUNNER_SHA256 = "[0-9a-f]{64}"',
                                 f'SERIAL_RUNNER_SHA256 = "{digest}"', source)
        self.assertEqual(count, 1)
        parity.write_text(patched)
        process = self.serial()
        self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
        self.assertIn("dispatch count differs", process.stderr)
        self.assertNotIn("audit gates passed", process.stdout)
        self.assertEqual(len(self.calls.read_text().splitlines()), 104)

    def test_external_fixture_diagnostics_use_the_absolute_path(self):
        roster = self.root / ROSTER
        roster.write_text("invalid gate\n")
        checker = runpy.run_path(str(SKILL / "tools" / PARITY.name))
        with self.assertRaisesRegex(checker["ParseError"], re.escape(f"{roster}:1:")):
            checker["validated_roster"](self.root)

    def test_two_shards_isolate_git_and_reconcile_outputs(self):
        self.regression_fixture()
        gitdir = self.root / ".git"
        index = gitdir / "index"
        before = index.read_bytes()
        process, results = self.parallel(2, GRC_STORE="../host-store", GIT_DIR=str(gitdir),
                                         GIT_INDEX_FILE=str(index), GIT_WORK_TREE=str(self.root),
                                         GIT_COMMON_DIR=str(gitdir), GIT_PREFIX="other/")
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertIn("in 2 shards", process.stdout)
        self.assertIn("All 105 audit gates passed.", process.stdout)
        log = Path(results["36"]["output"])
        for part in (1, 2):
            self.assertIn(f"regression part {part}/2", log.with_name(f"regression-{part}.log").read_text())
        self.assertIn("every module earned a credited start", log.read_text())
        self.assertEqual(index.read_bytes(), before)
        for sibling in ("private", "host-store"):
            folder = self.base / sibling
            self.assertEqual((folder / "data").read_text(), "source")
            self.assertEqual(self.git("show", ":data", cwd=folder), "staged")

    def test_regression_failure_and_missing_output_are_refused(self):
        self.regression_fixture()
        for extra, status, exit_code in (({"PART_STATUS": "7"}, 7, 1), ({"PART_STATUS": "2"}, 2, 1),
                                         ({"OMIT_OUTPUT": "1"}, 2, 2), ({"OTHER_UNITS": "1"}, 1, 1)):
            with self.subTest(extra=extra):
                process, results = self.parallel(2, GRC_STORE="../host-store", **extra)
                self.assertEqual(process.returncode, exit_code, process.stdout + process.stderr)
                self.assertEqual(results["36"]["status"], status)
                self.assertEqual(results["1"]["status"], 0)

    def test_timeout_ends_the_gate_and_keeps_status(self):
        process, results = self.parallel(mutation="""
scope["gate_timeout"] = lambda seconds, concurrency: 1
""", HANG_GATE=METADATA)
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        result = results["1"]
        self.assertEqual(result["status"], 124)
        self.assertEqual(result["problem"], "timeout after 1s")
        self.assertIn("started hanging gate", Path(result["output"]).read_text())
        self.assertLess(result["seconds"], 10)

    def test_timeout_scales_with_concurrency(self):
        result = self.invoke([sys.executable, "-I", "-c",
                              "import runpy, sys; timeout = runpy.run_path(sys.argv[1])['gate_timeout']; "
                              "print(timeout(1, 1), timeout(100, 2), timeout(100, 8))", str(PARALLEL)])
        self.assertEqual(result.stdout.strip(), "60 230 830", result.stderr)

    def test_preflight_and_fail_fast_report_only_attempted_gates(self):
        for script, last, fast in ((FRESHNESS, "31", "0"), (METADATA, "1", "1")):
            with self.subTest(script=script):
                process, results = self.parallel(2, FAIL_GATE=script, FAIL_FAST=fast)
                expected = ["31"] if last == "31" else ["31", "40", "1"]
                self.assertEqual(process.returncode, 7, process.stdout + process.stderr)
                self.assertEqual(list(results), expected)
                self.assertEqual(process.stdout.count(" ... FAIL "), 1)
                self.assertIn("Stopping on first failure (freshness preflight or FAIL_FAST=1).", process.stdout)
                self.assertNotIn("gate did not run", process.stdout)

    def test_marked_store_beside_the_repository_is_copied(self):
        private = self.store_fixture()
        private.mkdir()
        self.mark(private)
        for value in ({}, {"GRC_STORE": ""}):
            with self.subTest(extra=value):
                self.assert_regression_saw(rf"{value.get('GRC_STORE')} \['\.grc-ops-store\.json'\] None",
                                           **value)

    def test_no_store_value_is_passed_as_it_is_and_nothing_is_copied(self):
        private = self.store_fixture()
        private.mkdir()
        self.mark(private)
        self.assert_regression_saw("none None None", GRC_STORE="none")
        if os.geteuid() == 0:
            self.skipTest("root reads a folder whatever its mode")
        private.chmod(0)
        self.addCleanup(private.chmod, 0o700)
        self.assert_regression_saw("none None None", GRC_STORE="none")

    def test_unrelated_private_entry_counts_as_absent(self):
        private = self.store_fixture()
        shapes = ["a regular file", "a dangling link", "a plain folder", "a folder with a dangling link"]
        if os.geteuid() != 0:
            shapes.append("a folder with an unreadable file")
        for shape in shapes:
            with self.subTest(private=shape):
                if shape == "a regular file":
                    private.write_text("unrelated", encoding="utf-8")
                elif shape == "a dangling link":
                    private.symlink_to(self.base / "no-such-store")
                else:
                    private.mkdir()
                    (private / "notes").write_text("unrelated", encoding="utf-8")
                    if shape == "a folder with a dangling link":
                        (private / "link").symlink_to(self.base / "no-such-file")
                    elif shape == "a folder with an unreadable file":
                        (private / "notes").chmod(0)
                self.assert_regression_saw("None None None")
                if private.is_symlink() or private.is_file():
                    private.unlink()
                else:
                    shutil.rmtree(private)

    @unittest.skipIf(os.geteuid() == 0, "root reads a folder whatever its mode")
    def test_named_store_is_copied_beside_an_unreadable_private_folder(self):
        private = self.store_fixture()
        private.mkdir()
        self.mark(private)
        self.addCleanup(private.chmod, 0o700)
        named = self.base / "named-store"
        named.mkdir()
        (named / "data").write_text("named", encoding="utf-8")
        for mode in (0o000, 0o444, 0o311):
            with self.subTest(mode=oct(mode)):
                private.chmod(mode)
                self.assert_regression_saw(r"\S+/configured-store None \['data'\]",
                                           GRC_STORE="../named-store")

    def test_both_runners_say_once_at_the_start_that_there_is_no_store(self):
        # A passing gate's own NO-STORE: line stays hidden, so the run prints one itself.
        line = "NO-STORE: GRC_STORE=none, so the gates of this run read no operational store."
        for value, extra, status in (("none", {}, 0), ("none", {"FAIL_GATE": FRESHNESS}, 7),
                                     (None, {}, 0), ("", {}, 0), ("./none", {}, 0)):
            store = {} if value is None else {"GRC_STORE": value}
            for name, process in (("serial", self.serial(**store, **extra)),
                                  ("parallel", self.parallel(**store, **extra)[0])):
                with self.subTest(runner=name, grc_store=value, status=status):
                    self.assertEqual(process.returncode, status, process.stdout + process.stderr)
                    self.assertEqual("All 105 audit gates passed." in process.stdout, status == 0)
                    before, _, _ = process.stdout.partition("\n[")
                    expected = [line] if value == "none" else []
                    for text in (process.stdout, before):
                        self.assertEqual([found for found in text.split("\n") if "NO-STORE:" in found],
                                         expected)

    def test_sharded_gate_36_shows_every_skip(self):
        # Each part's skip lines are shown and kept in results.json under one total, as ASCII;
        # a failed gate 36 shows its log's path instead, as before.
        self.regression_fixture()
        stub = self.root / REGRESSION
        text = stub.read_text(encoding="utf-8")
        line = "print('regression part', sys.argv[-1])\n"
        self.assertEqual(text.count(line), 1)
        stub.write_text(text.replace(line, line + r"""
print('NOTE: skipped tests: %d (shard %s)' % (1 + first, sys.argv[-1]))
for number in range(1 + first):
    print('NOTE: skipped test tests.test_fixture.F.test_%d: part %s caf\u00e9' % (number, sys.argv[-1]))
"""), encoding="utf-8")
        process, results = self.parallel(2, GRC_STORE="../host-store")
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        named = "NOTE: skipped test tests.test_fixture.F.test_%d: part %d/2 caf\\xc3\\xa9"
        expected = ["NOTE: skipped tests: 3 (gate 36, 2 of 2 shards reporting)",
                    "NOTE: skipped tests: 2 (shard 1/2)", named % (0, 1), named % (1, 1),
                    "NOTE: skipped tests: 1 (shard 2/2)", named % (0, 2)]
        self.assertEqual(results["36"]["advisory"], expected)
        self.assertIn(" ... OK\n" + "".join(f"      {note}\n" for note in expected), process.stdout)
        process, results = self.parallel(2, GRC_STORE="../host-store", PART_STATUS="7")
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        self.assertEqual(results["36"]["status"], 7)
        self.assertEqual(results["36"]["advisory"], [])


if __name__ == "__main__":
    unittest.main()
