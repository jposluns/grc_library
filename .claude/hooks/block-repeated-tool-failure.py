#!/usr/bin/env python3
"""PreToolUse hook (Bash AND AskUserQuestion): break the resubmit-the-blocked-command loop.

Why: a command that a sibling guard has just blocked can be re-submitted repeatedly
without the structural change the block asked for, for example when each retry edits the
command DESCRIPTION, not the command STRING. The sibling guards each block one mistake
shape but cannot see that the SAME command is being resubmitted unchanged, nor that the
session is stuck in a retry loop.

What this hook refuses, under what condition, and what it does not cover (commands
inside a script file, a heredoc fed to a shell or a subprocess among them) is stated
in one place: rows R1 to R7 and the hook-wide rows F1 to F15 of the table in
.claude/skills/corpus-management/docs/guide-command-text-hooks.md.
Each row cites the line of code it rests on.

Self-test: `python3 .claude/hooks/block-repeated-tool-failure.py --self-test`.
"""

# FAIL-CLOSED GUARD (owner ruling). The same block opens each Bash guard hook; only the line
# that names the hook differs, and test_bash_hook_gaps.py checks that the copies match.
# Run as a program for a payload (python3 -I <hook>.py), this file is a supervisor: it
# runs the hook's decision in a child process (this file again, with _FC_DECIDE) and
# reads the verdict record the child writes to a pipe the two share (_fc_run). What the
# guard refuses, under what condition, and what it does not cover: rows F1 to F15 of the
# table in .claude/skills/corpus-management/docs/guide-command-text-hooks.md.
import _signal as _fc_signal
import os as _fc_os
import sys as _fc_sys

_FC_HOOK, _FC_FILE = 'repeated-tool-failure', 'block-repeated-tool-failure.py'
_FC_DEADLINE_SECONDS = 30
_FC_DECIDE = "--fail-closed-decide"
_FC_ARMED = __name__ == "__main__"
_FC_SUPERVISOR = _FC_ARMED and _fc_sys.argv[1:2] not in (["--self-test"], [_FC_DECIDE])
_FC_MASK_ERRORS = []    # an error while blocking the signals (row F15)
if _FC_SUPERVISOR:
    try:
        _fc_signal.pthread_sigmask(_fc_signal.SIG_BLOCK, _fc_signal.valid_signals())
    except BaseException as _fc_exc:
        _FC_MASK_ERRORS.append(_fc_exc)
_FC_VERDICT = []        # in the decision process: the verdict pipe's descriptor and nonce
_FC_ERRORS = []         # the one line of each internal error main() reported
_FC_STDERR_TAIL = [b"\n"]   # the last byte the supervisor wrote to stderr
# Signals whose default action ignores them or continues the process (SIGCHLD comes from
# the decision process ending): row F7 of the table in the command-text hooks guide.
_FC_HARMLESS = frozenset(("SIGCHLD", "SIGCONT", "SIGURG", "SIGWINCH"))


def _fc_text(text) -> str:
    """text as one line: each character that is neither printable nor a space separator
    is replaced by its ascii() escape, and the text is cut to 300 characters."""
    try:
        import unicodedata
        text = "".join(char if char.isprintable() or unicodedata.category(char) == "Zs"
                       else ascii(char)[1:-1] for char in text)
    except BaseException:
        text = ascii(str(text))[1:-1]
    if len(text) > 300:
        text = text[:297] + "..."
    return text


def _fc_line(exc) -> str:
    """The one refusal line for exc, without its newline: the hook, its file and the error.

    exc is an exception, or a str that is already the error text (_fc_supervise)."""
    if isinstance(exc, str):
        text = exc
    else:
        try:
            detail = str(exc)
        except BaseException:
            detail = "(its message could not be read)"
        text = type(exc).__name__ + (": " + detail if detail else "")
    return ("BLOCKED (" + _FC_HOOK + "): internal error in " + _FC_FILE
            + ", so the tool call is refused (fail closed): " + _fc_text(text))


def internal_error(exc) -> int:
    """Record and print the one line for an internal error inside main(), and return 2. In
    the decision process the record makes the verdict ERROR (_fc_run). What the supervisor
    then writes, and when that line is missing: rows F3 and F12 of the table in the
    command-text hooks guide."""
    line = _fc_line(exc)
    _FC_ERRORS.append(line)
    try:
        print(line, file=_fc_sys.stderr)
    except BaseException:
        pass
    return 2


def _fc_other_tool(payload) -> bool:
    """True for a call to a tool other than Bash: a payload object whose tool_name is a
    string other than "Bash". False for a missing or null tool_name; a tool_name of any
    other type raises TypeError. Which hooks call this, and what each does with the
    result: rows F5 and F14 of the table in the command-text hooks guide."""
    if not isinstance(payload, dict):
        return False                                # _fc_command raises (row F5)
    name = payload.get("tool_name")
    if name is None:
        return False
    if not isinstance(name, str):
        raise TypeError("tool_name is not a string")
    return name != "Bash"


def _fc_command(payload) -> str:
    """tool_input.command of a PreToolUse payload; "" when it is absent or null.

    Raises TypeError for a payload that is not a JSON object, a tool_input that is not an
    object, or a command that is not a string. A payload that is not JSON raises from
    json.load before this is reached. What the hook then does: row F5 of the table in the
    command-text hooks guide.
    """
    if not isinstance(payload, dict):
        raise TypeError("the payload is not a JSON object")
    tool_input = payload.get("tool_input")
    if tool_input is None:
        tool_input = {}
    if not isinstance(tool_input, dict):
        raise TypeError("tool_input is not a JSON object")
    command = tool_input.get("command")
    if command is None:
        command = ""
    if not isinstance(command, str):
        raise TypeError("tool_input.command is not a string")
    return command


def _fc_isolation_refusal(exc) -> bool:
    """True for _load_sibling's own refusal, in a hook that has that loader: SystemExit(2)
    raised by its _refuse in this file. Its callers raise such an exception again instead
    of passing it to internal_error. In a hook without _load_sibling it is never True. What
    the hook then writes: row F4 of the table in the command-text hooks guide."""
    tb = getattr(exc, "__traceback__", None)
    while tb is not None and tb.tb_next is not None:
        tb = tb.tb_next
    return (isinstance(exc, SystemExit) and exc.code == 2 and tb is not None
            and tb.tb_frame.f_code.co_name == "_refuse"
            and _fc_os.path.abspath(tb.tb_frame.f_code.co_filename)
            == _fc_os.path.abspath(__file__))


def _fc_signal_name(signum) -> str:
    try:
        import signal
        return signal.Signals(signum).name
    except ValueError:
        return "signal number " + str(signum)


def _fc_refusing(signum) -> bool:
    """True for a signal that is not in _FC_HARMLESS and whose handler here is not SIG_IGN
    (Python ignores SIGPIPE and SIGXFSZ). What a pending signal of each kind does: rows F6
    and F7 of the table in the command-text hooks guide."""
    return not (_fc_signal_name(signum) in _FC_HARMLESS
                or _fc_signal.getsignal(signum) == _fc_signal.SIG_IGN)


def _fc_no_signal():
    """Raise InterruptedError when a signal for which _fc_refusing is True is pending for
    the supervisor, blocked since its first act (row F6)."""
    for signum in sorted(_fc_signal.sigpending()):
        if _fc_refusing(signum):
            raise InterruptedError("signal " + _fc_signal_name(signum) + " before the verdict")


def _fc_write(descriptor, data):
    while data:
        written = _fc_os.write(descriptor, data)
        if descriptor == 2 and written:
            _FC_STDERR_TAIL[0] = data[written - 1:written]
        data = data[written:]


def _fc_accept():
    """The acceptance point, called for the exact ALLOW record once the child's output is
    copied. Never returns.

    While every signal is still blocked, the default action of each signal _fc_refusing
    names is restored (SIGKILL and SIGSTOP are skipped), and _fc_no_signal checks that
    none is pending; an error there raises to _fc_supervise. Then every signal is
    unblocked and the process calls os._exit(0), with no Python shutdown. What it allows:
    row F1. What a signal that arrives after the check does: rows F7 and F8 of the
    table in the command-text hooks guide."""
    for signum in sorted(_fc_signal.valid_signals()):
        if signum in (_fc_signal.SIGKILL, _fc_signal.SIGSTOP) or not _fc_refusing(signum):
            continue
        _fc_signal.signal(signum, _fc_signal.SIG_DFL)
    _fc_no_signal()
    _fc_signal.pthread_sigmask(_fc_signal.SIG_SETMASK, ())
    _fc_os._exit(0)


def _fc_ending(code, err) -> str:
    """The error text for a decision process that wrote no usable verdict: the last line of
    its traceback when it printed one, and how it ended."""
    if code < 0:
        how = "ended by signal " + _fc_signal_name(-code)
    else:
        how = "exited with status " + str(code)
    text = err.decode("utf-8", "backslashreplace")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if "Traceback (most recent call last):" in text and lines:
        return lines[-1] + " (the decision process " + how + " without a verdict)"
    return "NoVerdict: the decision process " + how + " without a verdict"


def _fc_supervise():
    """Run the decision in a child process, then exit. Never returns.

    It calls _fc_accept for the exact ALLOW record, and otherwise reaches its finally
    clause, which raises SystemExit(2). The supervisor writes only with os.write. What it
    refuses and what it does not cover (a signal that ends it and a failed write of the
    one line among them): rows F1 to F15 of the table in the command-text hooks guide."""
    try:
        if _FC_MASK_ERRORS:
            raise _FC_MASK_ERRORS[0]
        import subprocess
        import sys
        read_end, write_end = _fc_os.pipe()
        nonce = _fc_os.urandom(16).hex().encode("ascii")
        child = subprocess.Popen(
            [sys.executable, "-I", _fc_os.path.abspath(__file__), _FC_DECIDE,
             str(write_end), nonce.decode("ascii"), *sys.argv[1:]],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(write_end,))
        _fc_os.close(write_end)
        try:
            out, err = child.communicate(timeout=_FC_DEADLINE_SECONDS)
        except subprocess.TimeoutExpired:
            child.kill()
            raise TimeoutError("no verdict within the hook's deadline of "
                               + str(_FC_DEADLINE_SECONDS) + " s") from None
        _fc_os.set_blocking(read_end, False)
        try:
            record = _fc_os.read(read_end, 65536)
        except BlockingIOError:
            record = b""
        _fc_no_signal()
        status = child.returncode
        if status == 0 and record == b"ALLOW " + nonce + b"\n":
            _fc_write(1, out)
            _fc_write(2, err)
            _fc_accept()                                # never returns (row F1)
        elif status == 2 and record == b"REFUSE " + nonce + b"\n":
            _fc_write(1, out)
            _fc_write(2, err)
        else:
            error = b"ERROR " + nonce + b" "
            if (status == 2 and record.startswith(error) and record.endswith(b"\n")
                    and record.count(b"\n") == 1):
                line = record[len(error):]
            elif (status == 2 and not record and err.endswith(b"\n")
                  and err.count(b"\n") == 1
                  and err.startswith(b"BLOCKED (hook-helper-isolation): ")):
                line = err                              # _load_sibling's own refusal
            else:
                line = (_fc_line(_fc_ending(status, err)) + "\n").encode(
                    "utf-8", "backslashreplace")
            _fc_write(2, line)
    except BaseException as exc:
        try:
            line = (_fc_line(exc) + "\n").encode("utf-8", "backslashreplace")
            if _FC_STDERR_TAIL[0] != b"\n":
                line = b"\n" + line                     # copied output ended mid-line
            _fc_write(2, line)
        except BaseException:
            pass
    finally:
        raise SystemExit(2)


def _fc_run(entry, *args):
    """Run entry(*args), the hook's main() or self-test, and end with its result. In the
    decision process the last act writes the verdict record: ERROR when main() reported
    an internal error, else ALLOW for 0 and REFUSE for 2; any other result writes none.
    An exception of any class from entry goes to internal_error, except _load_sibling's
    own refusal, which is raised again. What each ending does: rows F2 to F4 and F12 of
    the table in the command-text hooks guide."""
    try:
        code = entry(*args)
    except BaseException as exc:
        if _fc_isolation_refusal(exc):
            raise
        code = internal_error(exc)
    if not _FC_VERDICT:
        _fc_sys.exit(code)
    descriptor, nonce = _FC_VERDICT
    if _FC_ERRORS:
        record, code = "ERROR " + nonce + " " + _FC_ERRORS[0], 2
    elif code == 0:
        record = "ALLOW " + nonce
    elif code == 2:
        record = "REFUSE " + nonce
    else:
        record = ""
    _fc_sys.stdout.flush()
    _fc_sys.stderr.flush()
    if record:
        _fc_write(descriptor, (record + "\n").encode("utf-8", "backslashreplace"))
    _fc_os._exit(code)


if _FC_SUPERVISOR:
    _fc_supervise()
if _FC_ARMED and _fc_sys.argv[1:2] == [_FC_DECIDE]:
    _FC_VERDICT.extend((int(_fc_sys.argv[2]), _fc_sys.argv[3]))
    del _fc_sys.argv[1:4]
    _fc_signal.pthread_sigmask(_fc_signal.SIG_SETMASK, ())
# END FAIL-CLOSED GUARD

import json
import os
import sys

# `_hook_state` is colocated in .claude/hooks/ and loaded from its source bytes by
# _load_sibling below (SECI-config-is-executable-trust-gate); no import statement names
# it. What that load keeps out: row I1; which calls a missing, broken or partial helper
# refuses: row R5 of the table in
# .claude/skills/corpus-management/docs/guide-command-text-hooks.md.
def _load_sibling(name, _cache={}):
    """Execute a reviewed repository helper's .py SOURCE BYTES and return the module.

    SECI-config-is-executable-trust-gate: it reads the helper's source bytes and runs them
    with exec(compile(...)); it does not change sys.path and loads the helper through no
    import statement. What that keeps out, and what it does not: row I1 of the table in
    the command-text hooks guide.
    Containment is decided on the path AS LAUNCHED, before any symlink resolution:
    os.path.abspath(__file__) (unresolved) must sit at <root>/.claude/hooks/<hook>.py,
    and the root itself, .claude, .claude/hooks, the hook, the helper folder and the
    helper file must not be symlinks. The folders between .claude and a helper folder
    under .claude/skills are not checked one by one; a symlink there that leads anywhere
    else fails the real-path comparison. Only then are real paths compared, requiring
    the hook's and the helper's real locations to sit at exactly their expected places
    under the real repository root (ancestors ABOVE the root may be symlinks: both sides
    of each comparison resolve them identically). Any violation calls _refuse, which
    prints one line and raises SystemExit(2); what the hook then writes: row F4 of the
    table in the command-text hooks guide. A MISSING helper is different: the plain
    OSError propagates to the caller, never a sys.modules fallback; what the hook then
    does: rows F3, R5 and V11 of that table.

    TEST-ONLY SEAM: when this hook is loaded AS A MODULE by the in-repo test harness
    (__name__ != "__main__"), a helper already present in sys.modules is reused, which
    preserves the patch-the-helper-then-load-the-hook test contract. Run as a program
    (__name__ == "__main__"), it executes the reviewed source again and overwrites the
    entry (dependencies included: todo_index_rows reads lint_common from the entry this
    loader has just written); row I1 of that table.
    """
    import os.path
    import sys
    if name in _cache:
        return _cache[name]
    if __name__ != "__main__" and name in sys.modules:
        _cache[name] = sys.modules[name]
        return _cache[name]

    def _refuse(why):
        # A launch path holding a newline or a terminal escape is shown escaped, so the refusal
        # stays one line (each character that is neither printable nor a space separator
        # becomes its ascii() escape).
        import unicodedata
        why = "".join(char if char.isprintable() or unicodedata.category(char) == "Zs"
                      else ascii(char)[1:-1] for char in why)
        print("BLOCKED (hook-helper-isolation): " + why + "; refusing to execute "
              "anything but the reviewed helper sources.", file=sys.stderr)
        sys.exit(2)

    hook_path = os.path.abspath(__file__)  # the path AS LAUNCHED, symlinks unresolved
    hooks_dir = os.path.dirname(hook_path)
    claude_dir = os.path.dirname(hooks_dir)
    root = os.path.dirname(claude_dir)
    if os.path.basename(hooks_dir) != "hooks" or os.path.basename(claude_dir) != ".claude":
        _refuse("this hook's launch path " + hook_path + " is not under "
                "<repo-root>/.claude/hooks, so no repository root can anchor helper "
                "containment")
    parts = ((".claude", "hooks") if name.startswith("_")
             else (".claude", "skills", "corpus-management", "tools"))
    helper_dir = os.path.join(root, *parts)
    helper_path = os.path.join(helper_dir, name + ".py")
    for p in (root, claude_dir, hooks_dir, hook_path, helper_dir, helper_path):
        if os.path.islink(p):
            _refuse(p + " is a symlink on the path as launched (containment is "
                    "decided before any symlink resolution)")
    real_root = os.path.realpath(root)
    if os.path.realpath(hook_path) != os.path.join(real_root, ".claude", "hooks",
                                                   os.path.basename(hook_path)):
        _refuse("this hook's real location " + os.path.realpath(hook_path)
                + " does not sit at its launch-path place under the real repository "
                "root " + real_root)
    if os.path.realpath(helper_path) != os.path.join(real_root, *parts, name + ".py"):
        _refuse("helper " + helper_path + " does not resolve to its expected place "
                "under the real repository root " + real_root)
    for dep in {"todo_index_rows": ("lint_common",)}.get(name, ()):
        _load_sibling(dep)
    with open(helper_path, "rb") as fh:
        source = fh.read()
    module = type(sys)(name)
    module.__file__ = helper_path
    exec(compile(source, helper_path, "exec", dont_inherit=True), module.__dict__)
    sys.modules[name] = module
    _cache[name] = module
    return module


_hook_state = _load_sibling("_hook_state")

HOOK_NAME = "repeated-tool-failure"


def _printable(text) -> str:
    """Escape every character that is neither printable nor a space separator (its ascii() escape replaces it)."""
    import unicodedata
    return "".join(char if char.isprintable() or unicodedata.category(char) == "Zs"
                   else ascii(char)[1:-1] for char in str(text))


def decide(subject: str):
    """Return (block, reason). Pure w.r.t. side effects: it READS the shared block state but
    does not write it (the caller records). `subject` is the canonical block subject from
    `_hook_state.subject_from_payload`. The readers run strict; what they raise for, and
    what main() then does: row R3 of the table in the command-text hooks guide."""
    if _hook_state is None or not isinstance(subject, str) or not subject.strip():
        return False, ""
    prior = _hook_state.find_recent_block(subject, strict=True)  # row R3
    if not prior:
        return False, ""  # GUARD 1 gate: only engage on a genuine repeat of a blocked subject

    blocking_hook = prior.get("hook", "a prior guard")
    # The concrete remediation depends on WHICH sibling guard blocked: a class-mismatched
    # example would misdirect the fix, so branch the steer on the recorded hook name and
    # fall back to a class-agnostic clause for any other recorder (and for this hook's own
    # re-fires).
    steer = {
        "verification-pipes": "drop the truncating pipe (`| tail`, `| head`, `| grep`); run the "
                              "verification unpiped, or via "
                              "`.claude/skills/corpus-management/tools/tail-safe.sh`, which "
                              "preserves the exit code",
    }.get(blocking_hook, "change its STRUCTURE (not just its wording or description) so it no "
                         "longer trips the same block")
    # The recorded hook name comes from the state file, which accepts any JSON value: it is shown
    # escaped, so a decoded newline or terminal escape in it cannot reach the refusal raw.
    lines = [
        f"BLOCKED (repeated-tool-failure): REPEAT-BLOCK: an UNCHANGED resubmission of a command that "
        f"`{_printable(blocking_hook)}` just blocked.\n"
        f"WHY: the literal command string does not reflect the fix the block asked for (a common "
        f"cause is editing the command DESCRIPTION, not the command STRING); resubmitting the "
        f"same shape is the intent-vs-artefact loop this guard breaks.\n"
        f"CONSIDER INSTEAD: {steer}."
    ]

    # GUARD 2: diagnosis circuit-breaker on a run of consecutive same-class blocks.
    run = _hook_state.consecutive_block_count(strict=True)
    if run >= 2:
        lines.append(
            "CIRCUIT-BREAKER: >= 2 consecutive same-class blocks. Before ANY retry, WRITE a "
            "concrete diagnosis: what literally failed, the exact fix, and how THIS attempt "
            "differs byte-for-byte from the blocked one. Do NOT attribute this to session "
            "length or degradation as a first move; DIAGNOSE THE MECHANISM."
        )

    return True, "\n".join(lines)


def _state_readable() -> None:
    """Raise when the state file exists but cannot be read, for an empty subject too, which
    reads no record; return when it is missing. What main() then does:
    row R3 of the table in the command-text hooks guide."""
    _, state_file = _hook_state._state_paths()
    try:
        state_file.read_bytes()
    except FileNotFoundError:
        pass


def main(argv: list) -> int:
    if len(argv) > 1 and argv[1] == "--self-test":
        return _self_test()
    try:
        payload = json.load(sys.stdin)
        _fc_command(payload)                # a malformed payload raises (row F5)
        if _hook_state is None:
            raise RuntimeError("the _hook_state helper is not loaded")
        _state_readable()
        subject = _hook_state.subject_from_payload(payload, strict=True)  # row R4
        block, reason = decide(subject)
    except BaseException as exc:            # rows F3 and F12 of the guide table
        if _fc_isolation_refusal(exc):
            raise
        return internal_error(exc)
    if block:
        # Record this hook's own block so the circuit-breaker run accumulates even under a
        # short-circuiting matcher (guide row R6). Fail-tolerant inside record_block.
        try:
            _hook_state.record_block(subject, HOOK_NAME)
        except Exception:
            pass
        print(reason, file=sys.stderr)
        return 2
    return 0


def _self_test() -> int:
    # Every scratch path the self-test makes (including a child git's) lands under one root that is
    # removed on exit, so a run leaves nothing behind in the temp directory.
    import atexit as _atx, os as _os, shutil as _shu, tempfile as _tpf
    _tpf.tempdir = _tpf.mkdtemp(prefix="grc-selftest-"); _os.environ["TMPDIR"] = _tpf.tempdir
    _atx.register(_shu.rmtree, _tpf.tempdir, True)
    import tempfile
    import time
    import unittest

    if _hook_state is None:
        print("self-test FAILED: _hook_state not importable")
        return 1

    def _payload_bash(cmd):
        return {"tool_input": {"command": cmd}}

    def _payload_ask(question, header="h"):
        return {"tool_input": {"questions": [{"question": question, "header": header}]}}

    class T(unittest.TestCase):
        def setUp(self):
            # Redirect the shared state file to an isolated temp path for each test.
            self.tmp = tempfile.mkdtemp()
            os.environ["HOOK_STATE_FILE"] = os.path.join(self.tmp, "recent-blocks.jsonl")

        def tearDown(self):
            os.environ.pop("HOOK_STATE_FILE", None)

        def test_fresh_command_allows(self):
            block, _ = decide("python3 .claude/skills/corpus-management/tools/example-tool.py --list")
            self.assertFalse(block)

        def test_resubmitted_blocked_command_blocks(self):
            cmd = "python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            _hook_state.record_block(cmd, "example-guard")  # a sibling blocked it last turn
            block, reason = decide(cmd)
            self.assertTrue(block)
            self.assertIn("repeated-tool-failure", reason)
            self.assertIn("example-guard", reason)

        def test_structural_change_allows(self):
            blocked = "python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            _hook_state.record_block(blocked, "example-guard")
            fixed = "cd /path/to/repo && python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            block, _ = decide(fixed)
            self.assertFalse(block)  # the command STRING changed, so it is not a repeat

        def test_trailing_whitespace_still_matches(self):
            cmd = "python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            _hook_state.record_block(cmd, "example-guard")
            block, _ = decide(cmd + "   ")  # only trailing whitespace differs
            self.assertTrue(block)

        def test_non_matching_command_allows(self):
            _hook_state.record_block("python3 .claude/skills/corpus-management/tools/a.py", "example-guard")
            block, _ = decide("python3 .claude/skills/corpus-management/tools/b.py")
            self.assertFalse(block)

        def test_circuit_breaker_escalates_at_two(self):
            cmd = "python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            # two consecutive same-class blocks already on record
            _hook_state.record_block(cmd, "repeated-tool-failure")
            _hook_state.record_block(cmd, "repeated-tool-failure")
            block, reason = decide(cmd)
            self.assertTrue(block)
            self.assertIn("CIRCUIT-BREAKER", reason)
            self.assertIn("WRITE a concrete diagnosis", reason)
            self.assertIn("DIAGNOSE THE MECHANISM", reason)

        def test_single_prior_block_no_circuit_breaker(self):
            cmd = "python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            _hook_state.record_block(cmd, "example-guard")  # only one prior block
            block, reason = decide(cmd)
            self.assertTrue(block)
            self.assertNotIn("CIRCUIT-BREAKER", reason)

        def test_stale_block_outside_window_allows(self):
            cmd = "python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            # write a record with an old timestamp directly (outside the 180s GUARD-1 window)
            state = os.environ["HOOK_STATE_FILE"]
            old = {"cmd": cmd, "hook": "example-guard", "ts": int(time.time()) - 10000}
            with open(state, "w", encoding="utf-8") as fh:
                fh.write(json.dumps(old) + "\n")
            block, _ = decide(cmd)
            self.assertFalse(block)

        def test_askuserquestion_subject_matches(self):
            payload = _payload_ask("Decide the section 3.69 MFA scope")
            subject = _hook_state.subject_from_payload(payload)
            _hook_state.record_block(subject, "example-guard")
            block, reason = decide(subject)
            self.assertTrue(block)
            self.assertIn("example-guard", reason)

        def test_steer_is_class_specific(self):
            # A pipe-guard block must advise dropping the pipe and name the sanctioned
            # wrapper; any other recorder falls back to the class-agnostic clause.
            cmd = "python3 .claude/skills/corpus-management/tools/run_all_audits.sh | tail"
            _hook_state.record_block(cmd, "verification-pipes")
            _, reason = decide(cmd)
            self.assertIn("pipe", reason)
            self.assertIn("tail-safe.sh", reason)
            cmd2 = "python3 .claude/skills/corpus-management/tools/example-tool.py --list"
            _hook_state.record_block(cmd2, "example-guard")
            _, reason2 = decide(cmd2)
            self.assertIn("STRUCTURE", reason2)

        def test_malformed_state_fails_open(self):
            state = os.environ["HOOK_STATE_FILE"]
            with open(state, "w", encoding="utf-8") as fh:
                fh.write("this is not json\n{also not\n")
            block, _ = decide("python3 .claude/skills/corpus-management/tools/example-tool.py --list")
            self.assertFalse(block)  # unreadable records -> no match -> allow

        def test_empty_subject_allows(self):
            self.assertFalse(decide("")[0])

    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.TestLoader().loadTestsFromTestCase(T)
    )
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    _fc_run(main, sys.argv)
