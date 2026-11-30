#!/usr/bin/env python3
"""PreToolUse Bash hook: reject pipe-masked verification commands.

Why: a pipeline's exit code reports its last stage, so a verification command piped into
a truncating filter reports the FILTER, not the gate, and a real failure reads as a pass.

What this hook refuses, under what condition, and what it does not cover (commands
inside a script file, a heredoc fed to a shell or a subprocess among them) is stated
in one place: rows V1 to V11 and the hook-wide rows F1 to F15 of the table in
.claude/skills/corpus-management/docs/guide-command-text-hooks.md.
Each row cites the line of code it rests on.

Self-test: `python3 .claude/hooks/block-verification-pipes.py --self-test`.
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

_FC_HOOK, _FC_FILE = 'verification-pipes', 'block-verification-pipes.py'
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
import re
import sys

# The colocated `_hook_state` recorder is loaded from its source bytes in main(), through
# _load_sibling below, before the decision (SECI-config-is-executable-trust-gate); no
# import statement names it in this file. What that load keeps out: row I1; which calls
# a missing or broken helper, or one without record_block, refuses: row V11 of the table
# in the command-text hooks guide.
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


VERIFICATION = (
    r'(?:pre-push-guard\.sh|run_all_audits\.sh|run-pr-time-checks\.sh'
    r'''|git\s+(?:(?:(?:-[Cc]|--git-dir|--work-tree|--namespace)\s+(?:"[^"\n]*"|'[^'\n]*'|[^\s|;&]+)|-[pP]|--[^\s|;&]+)\s+)*push\b|unittest\b|lint-[A-Za-z0-9_-]+\.py|preflight-changelog\.py'''
    r'|run-linter-regression\.py|build-[A-Za-z0-9_-]+\.py(?=[^|]*--check(?![\w-])))'
)
FILTERS = r'(?:tail|head|grep|sed|awk|tee|wc)\b'
# The verification command must sit at COMMAND POSITION in its pipeline
# segment: at segment start (or after && / || / ; / & / newline / an
# opening subshell or brace), optionally preceded by env assignments, a
# runner (timeout <duration> or env) and assignments after it, an
# interpreter (python or python3 [-m] / bash / sh), and a path prefix.
# This is what distinguishes EXECUTING a verification command from merely
# mentioning its filename as an argument (`grep -n X .claude/skills/corpus-management/tools/lint-foo.py |
# head` inspects a file and masks nothing; it must pass).
COMMAND_POS = (
    r'(?:^|[;&\n(]\s*|&&\s*|\|\|\s*|\{\s+)'
    r'(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)*'          # env assignments
    r'(?:timeout\s+[\w.]+\s+|env\s+)?'             # common runners
    r'(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)*'          # assignments after env
    r'(?:python3?\s+(?:-m\s+)?|bash\s+|sh\s+)?'    # interpreter
    r'(?:[\w.~-]*/)*'                              # path prefix (.claude/skills/corpus-management/tools/, ./)
)
# Then anything within the same pipeline segment (no |, ;, or newline; &
# only as part of an fd redirect like 2>&1), then a pipe straight into a
# truncating filter. The filter may sit on a following line: \s* spans the
# newline after a trailing | or |&, because bash continues the pipeline
# across that newline. PIPED matches BOTH the raw command text AND
# legacy_view(command), which only joins backslash-newline continuations
# (comment text is never removed, so a quoted # misread as a comment can
# never delete a real pipe; a pipe inside a comment on a verifier line may
# block, an accepted false block in the safe direction).
SEGMENT = r'(?:[^|;&\n]|\d?>&\d?)*'
PIPE_JOINT = r'\|[|&]?\s*(?:#[^\n]*\n\s*)*'
PIPED = re.compile(COMMAND_POS + VERIFICATION + SEGMENT + PIPE_JOINT + FILTERS,
                   re.MULTILINE)


MAX_SHELL_NESTING = 64
OPERATORS = re.compile(r"&&|\|\||\|&|&>>|&>|>>|<<-|<<<?|>&|<&|[;\n|&()<>{}]")
# $? and every parameter expansion of the ? status parameter: ${?}, ${?:-x},
# ${?#0}, ${?%x}, ${?:+x}, ${#?} (length), ${!?} and similar all read it.
STATUS_READ = re.compile(r"\$(?:\?|\{[#!]?\?)")


ARITHMETIC_CHAR = re.compile(r"[A-Za-z_0-9+*/%<>=!~&|^?:,\-]|[^\S\n]")
ARITHMETIC_VARIABLE = re.compile(r"\$(?:[A-Za-z_][A-Za-z_0-9]*|\{[A-Za-z_][A-Za-z_0-9]*\})")
# A $[ opener, also when backslash-newline continuations split it.
DOLLAR_BRACKET = re.compile(r"\$(?:\\\n)*\[")
# The references a $[ interior may hold: $name, ${name}, ${#name}
# and ${name[...]} with a plain subscript.
BRACKET_VARIABLE = re.compile(
    r"\$(?:[A-Za-z_][A-Za-z_0-9]*|\{#?[A-Za-z_][A-Za-z_0-9]*(?:\[[A-Za-z_0-9@*]+\])?\})")


def _arithmetic_end(command, i):
    """End index just past the )) closing the (( at command[i], or None.

    Accept only the strict lexical interior above, stopping at the first
    disallowed character. In particular, never count parentheses through
    quotes or shell substitutions to find a later closing delimiter.
    """
    j = i + 2
    while j < len(command):
        if command.startswith("))", j):
            return j + 2
        if ARITHMETIC_CHAR.fullmatch(command[j]):
            j += 1
            continue
        variable = ARITHMETIC_VARIABLE.match(command, j)
        if variable is None:
            return None
        j = variable.end()
    return None


def _bracket_end(command, i):
    """End index just past the ] closing the $[ opener at command[i], or None.

    Bash ends $[ ... ] only at its matching ], so besides the strict
    interior above this accepts nested [ ] subscripts, parentheses (but no
    <( or >( opener), BRACKET_VARIABLE references and nested $(( ... ))
    spans that are strict themselves. Nothing accepted can hide shell
    syntax or move the close; any other character rejects, as for ((.
    """
    j, depth = i + 2, 1
    while j < len(command):
        c = command[j]
        if c in "[]":
            depth += 1 if c == "[" else -1
            j += 1
            if not depth:
                return j
        elif ARITHMETIC_CHAR.fullmatch(c) or c == ")" or (
                c == "(" and command[j - 1] not in "<>"):
            j += 1
        elif command.startswith("$((", j):
            j = _arithmetic_end(command, j + 1)
            if j is None:
                return None
        else:
            variable = BRACKET_VARIABLE.match(command, j)
            if variable is None:
                return None
            j = variable.end()
    return None


def _bracket_close(command, i):
    """End index just past the ] bash pairs with the $[ at command[i], or None.

    Used only to let a wait after a rejected $[ drain the jobs launched
    before it. As bash does, count nested [ ] (parentheses do not count)
    and skip escapes, single quotes, double quotes and $( ... ) spans,
    counting the parentheses of those. Anything that could end a span
    elsewhere for bash than for this count returns None: a backquote
    anywhere in the command (inside backquotes bash first removes one
    backslash level, so backquotes around the whole $[ ... ] can move
    its ]), #, $', ${, a substitution inside double quotes, a case or any [ inside
    $( ... ) (any [ covers [[, $[ and an array subscript in an assignment
    word or a compound-assignment key, in which a ) does not end the
    $( ... ) for bash), and a backslash-newline outside single quotes,
    which bash removes before reading, so it can split a $( or any of
    those openers.
    A << never gets here: the fallback refuses it first.
    """
    if "`" in command:
        return None
    j, depth, parens = DOLLAR_BRACKET.match(command, i).end(), 1, 0
    while j < len(command):
        c = command[j]
        if c in "`#" or command.startswith(("$'", "${", "\\\n"), j):
            return None
        if c == "\\":
            j += 2
        elif c == "'":
            j = command.find("'", j + 1)
            if j < 0:
                return None
            j += 1
        elif c == '"':
            j += 1
            while j < len(command) and command[j] != '"':
                if command[j] == "`" or command.startswith(("$(", "${", "$[", "\\\n"), j):
                    return None
                j += 2 if command[j] == "\\" else 1
            j += 1  # past the closing quote; an unclosed one ends the loop
        elif command.startswith("$(", j):
            parens, j = parens + 1, j + 2
        elif parens:
            if c == "[" or command.startswith("case", j):
                return None
            parens += {"(": 1, ")": -1}.get(c, 0)
            j += 1
        else:
            depth += {"[": 1, "]": -1}.get(c, 0)
            j += 1
            if not depth:
                return j
    return None


def shell_tokens(command, cuts=None, backquoted=False):
    """Yield (kind, decoded word, start, end, expands_status), without execution.

    When ``cuts`` is a list, the (start, end) spans of backslash-newline
    line continuations (which the word loop below already consumes) are
    appended to it in source order. legacy_view splices them out. Comment
    spans are NOT recorded: comments are never cut out of the text,
    because a quoted # misread as a comment would delete real pipeline text.
    With ``backquoted``, an unquoted $[ whose $ directly follows a
    backslash-escaped backslash, $ or backquote is never one arithmetic
    word and never grouped: inside backquotes bash removes that backslash
    level first, so the $ there can be literal.
    """
    i = 0
    heredocs, delimiter = [], None
    arithmetic_fallback = None
    bracket_group = None  # the $ of a rejected, grouped $[
    while i < len(command):
        if i == bracket_group:
            # No trusted ] ends a rejected $[ interior, so its opener
            # starts a group that runs to the end of the enclosing items, as
            # a rejected $(( groups by its own parentheses.
            yield ("op", "$[", i, i + 1, False)
            i += 1
            continue
        if command[i] in " \t":
            # Only space and tab (not \r, \f, \v) separate words,
            # matching bash's blank metacharacters; a newline is an operator.
            i += 1
            continue
        if command[i] == "#":
            end = command.find("\n", i)
            end = len(command) if end < 0 else end
            i = end
            continue
        if arithmetic_fallback is None and command.startswith("((", i):
            # Only a strict interior can hide arithmetic & and | in a word.
            end = _arithmetic_end(command, i)
            if end is not None:
                yield ("word", command[i:end], i, end,
                       bool(STATUS_READ.search(command, i, end)))
                i = end
                continue
            arithmetic_fallback = 0
            # The adjacency close below cannot be trusted to bound
            # heredoc operators (a nested adjacent )) inside the span ends
            # the tracking early), so a command that enters the fallback and
            # contains << anywhere yields ambiguous-shift (row V6).
            if "<<" in command:
                shift = command.find("<<")
                yield ("ambiguous-shift", "<<", shift, shift + 2, False)
        op = OPERATORS.match(command, i)
        if op:
            # Once recognition fails, tokenize the entire parenthesized span
            # as ordinary shell; do not recognize an inner (( as arithmetic.
            if arithmetic_fallback is not None:
                if op[0] == "(":
                    arithmetic_fallback += 1
                elif op[0] == ")":
                    arithmetic_fallback -= 1
                    # A rejected arithmetic span closes only at the
                    # adjacent )) that always ends a (( ... )) or $(( ... )),
                    # i.e. a ) immediately preceded by another ). A lone )
                    # (a case pattern arm like `1)`) only decrements and does
                    # not end the span (row V6).
                    if (arithmetic_fallback <= 0 and i > 0
                            and command[i - 1] == ")"):
                        arithmetic_fallback = None
            if arithmetic_fallback is not None and op[0] in ("<<", "<<-"):
                # A shift here yields ambiguous-shift, not heredoc skipping (row V6).
                yield ("ambiguous-shift", op[0], i, op.end(), False)
                i = op.end()
                continue
            yield ("op", op[0], i, op.end(), False)
            i = op.end()
            if op[0] in ("<<", "<<-"):
                delimiter = op[0] == "<<-"
            elif op[0] == "\n":
                for terminator, strip_tabs in heredocs:
                    if not re.fullmatch(r"[A-Za-z0-9_-]+", terminator):
                        # Only one plain word, after quote removal,
                        # is matched exactly as bash matches it; any other
                        # delimiter (CR, $'...', empty, operators) can end
                        # the heredoc somewhere this guard does not look.
                        yield ("heredoc-divergence", terminator, op.start(),
                               i, False)
                    matched = False
                    while i < len(command):
                        end = command.find("\n", i)
                        end = len(command) if end < 0 else end
                        line = command[i:end]
                        i = min(end + 1, len(command))
                        if (line.lstrip("\t") if strip_tabs else line) == terminator:
                            matched = True
                            break
                        if line.endswith("\\") or "\r" in line:
                            # Bash joins a backslash-continued body
                            # line (unquoted delimiter) and treats a CR line
                            # differently from this physical-line reading, so
                            # it can terminate the heredoc EARLIER and run
                            # the skipped lines: row V6 (heredoc-divergence).
                            yield ("heredoc-divergence", line, op.start(), i,
                                   False)
                    if not matched:
                        # A terminator that is never matched before the
                        # end of the command (a CRLF or backslash-continued or
                        # otherwise divergent delimiter) would otherwise swallow
                        # every later command as body: row V9 (heredoc-unterminated).
                        yield ("heredoc-unterminated", terminator, op.start(), i,
                               False)
                heredocs.clear()
                delimiter = None
            continue
        start, word, status, quote = i, [], False, None
        parameter_depth = 0
        quoted = False
        # Bash reads an unquoted $$ as one token, so the $ at this
        # index (right after a lone $) pairs with it and opens no $[.
        dollar_pair = -1
        escaped = -1  # the index just past a \\, \$ or \` escape
        while i < len(command):
            c = command[i]
            if quote != "'" and c == "\\":
                if i + 1 < len(command):
                    nxt = command[i + 1]
                    if quote is None or nxt in '$`"\\\n':
                        if nxt != "\n":
                            word.append(nxt)
                            i += 2
                            if nxt in '$`\\':
                                escaped = i
                            continue
                        if cuts is not None:
                            cuts.append((i, i + 2))
                        if dollar_pair == i:
                            dollar_pair = i + 2  # bash pairs across the join
                        if escaped == i:
                            escaped = i + 2  # the escape still precedes the $
                        i += 2
                        if word or quoted:
                            continue
                        break  # bare continuation: no word yet; bash removes
                               # it, so re-dispatch (comment, operator, space)
            if c in "\"'" and (quote is None or quote == c):
                quote = c if quote is None else None
                quoted = True
                i += 1
                continue
            if quote != "'" and STATUS_READ.match(command, i):
                status = True
            bracket = (c == "$" and quote != "'" and i != dollar_pair
                       and DOLLAR_BRACKET.match(command, i))
            # Inside backquotes the $ right after this escape can be
            # literal, so that reading never recognizes or groups this $[.
            literal = backquoted and i == escaped
            if (bracket and quote == '"' and not parameter_depth
                    and (bracket.end() != i + 2
                         or _bracket_end(command, i) is None)):
                # Double-quoted text is never tokenized, so a command
                # substitution in this interior would stay hidden (row V7).
                yield ("quoted-arithmetic", "$[", i, bracket.end(), False)
            if (quote is None and arithmetic_fallback is None
                    and (bracket or command.startswith("$((", i))):
                # Apply the same strict interior to arithmetic expansions,
                # including $[ with its wider interior; a $[ split by
                # a line continuation is never recognized and takes the
                # fallback below.
                if not bracket:
                    end = _arithmetic_end(command, i + 1)
                elif bracket.end() == i + 2 and not literal:
                    end = _bracket_end(command, i)
                else:
                    end = None
                if end is not None:
                    if STATUS_READ.search(command, i, end):
                        status = True
                    word.append(command[i:end])
                    i = end
                    continue
                if not parameter_depth:
                    arithmetic_fallback = 0
                    # The same ambiguous-shift as the (( entry above (row V7).
                    if "<<" in command:
                        shift = command.find("<<")
                        yield ("ambiguous-shift", "<<", shift, shift + 2,
                               False)
                    if bracket and not literal:
                        bracket_group = i
                        break  # end the word here; the opener is yielded next
            # Keep parameter expansions in a word, but still notice nested $?.
            if quote != "'" and command.startswith("${", i):
                parameter_depth += 1
                word.append("${")
                i += 2
                continue
            if parameter_depth and c == "}":
                parameter_depth -= 1
                word.append(c)
                i += 1
                continue
            if (quote is None and not parameter_depth
                    and (c in " \t" or OPERATORS.match(command, i))):
                # A word ends at space, tab, or an operator (newline
                # included via OPERATORS); \r stays in the word, so a CRLF
                # heredoc delimiter keeps its \r and matches its \r body line.
                break
            if c == "$" and quote is None:
                dollar_pair = -1 if dollar_pair == i else i + 1
            word.append(c)
            i += 1
        decoded = "".join(word)
        if not decoded and not quoted:
            # Only bare backslash-newline continuations reach here: bash
            # removes them outright, so no word existed. An empty word would
            # otherwise split a pipeline continued across a blank line.
            continue
        if delimiter is not None:
            heredocs.append((decoded, delimiter))
            delimiter = None
            status = False  # heredoc delimiter words do not expand $?
        yield ("word", decoded, start, i, status)


def legacy_view(command):
    """The continuation-joined text the legacy PIPED regex ALSO judges.

    Only backslash-newline line continuations are spliced out, exactly
    where the tokenizer consumes them; everything else, including quotes,
    comment text and raw heredoc text, stays byte-for-byte, so the
    quote-blind and raw-heredoc residuals of guide row V3 are unchanged
    and no comment stripping can delete a real pipe (a quoted # inside
    $( ) misread as a comment would cut the | tail that follows it).
    PIPED judges the raw text too: rows V3 and V10 of the command-text hooks guide.
    """
    cuts = []
    for _token in shell_tokens(command, cuts):
        pass
    if not cuts:
        return command
    pieces, previous = [], 0
    for start, end in cuts:
        pieces.append(command[previous:start])
        previous = end
    pieces.append(command[previous:])
    return "".join(pieces)


def pipefail_changes(words):
    """Yield literal set option changes, stopping at positional arguments."""
    if not words or words[0] != "set":
        return
    i = 1
    while i < len(words):
        option = words[i]
        if not re.fullmatch(r"[-+][A-Za-z]+", option):
            break
        if "o" in option[1:]:
            # -o consumes the following option name; o must end its cluster.
            if option.count("o") != 1 or not option.endswith("o"):
                break
            i += 1
            if i >= len(words):
                break
            if words[i] == "pipefail":
                yield option[0] == "-"
        i += 1


def _strip_line_continuations(raw):
    """Remove backslash-newline continuations wherever bash removes them
    before tokenizing: in unquoted and double-quoted text, but NOT inside
    single quotes (there a backslash-newline is literal). This rejoins a
    substitution opener that a line continuation split apart, e.g. a "$"
    then backslash-newline then "(", so the plain-emitter check sees the
    real opener. Single-quote regions are only entered outside double
    quotes, so an apostrophe inside double quotes stays literal."""
    out, i, n, in_dquote = [], 0, len(raw), False
    while i < n:
        c = raw[i]
        if not in_dquote and c == "'":
            end = raw.find("'", i + 1)
            if end < 0:
                out.append(raw[i:])
                break
            out.append(raw[i:end + 1])
            i = end + 1
            continue
        if c == "\\" and i + 1 < n and raw[i + 1] == "\n":
            i += 2  # line continuation: removed in bash before tokenizing
            continue
        if c == "\\" and i + 1 < n:
            out.append(raw[i:i + 2])  # keep an escaped pair (e.g. \" \$ \\)
            i += 2
            continue
        if c == '"':
            in_dquote = not in_dquote
        out.append(c)
        i += 1
    return "".join(out)


def emitter_is_plain(raw):
    """True when an echo/printf stage text can only emit data, never run code.

    Judged after _strip_line_continuations, because bash removes a
    backslash-newline before it recognizes a substitution, so an opener a
    continuation split apart is a real opener. An ALLOW-LIST: only literal
    text, single- and double-quoted literals and simple $name / ${name}
    parameter references may appear. Anything that can run code or transform
    disqualifies the stage: a $( command or arithmetic substitution, a $[
    arithmetic substitution, a backquote substitution, a bash-5.3 ${ cmd; }
    or ${| cmd; } brace substitution, and every ${name OP ...} parameter
    operator (including the @P prompt transformation). Quote context matters:
    inside single quotes nothing expands (an apostrophe in a double-quoted
    word is literal, not a delimiter); inside double quotes $(, $[, backquote
    and ${...} still expand.
    An unbalanced single quote is not judged plain.
    """
    joined = _strip_line_continuations(raw)
    i, n, in_dquote = 0, len(joined), False

    def expansion_runs_code():
        # Called with joined[i] == "$"; return (disqualified, next_index).
        nxt = joined[i + 1:i + 2]
        if nxt in ("(", "["):
            return True, i + 1  # $( command, $(( or $[ arithmetic substitution
        if nxt == "{":
            m = re.match(r"\$\{[A-Za-z_][A-Za-z0-9_]*\}", joined[i:])
            if not m:
                return True, i + 1  # ${ cmd; }, ${| cmd; } or ${name OP ...}
            return False, i + m.end()  # a simple ${name} only emits data
        return False, i + 1  # a bare $name / $1 / $? only emits data

    while i < n:
        c = joined[i]
        if not in_dquote and c == "'":
            end = joined.find("'", i + 1)
            if end < 0:
                return False
            i = end + 1
            continue
        if c == "\\":
            i += 2  # the next character is an escaped literal
            continue
        if c == '"':
            in_dquote = not in_dquote
            i += 1
            continue
        if c == "`":
            return False  # backquote command substitution
        if c == "$":
            disqualified, i = expansion_runs_code()
            if disqualified:
                return False
            continue
        i += 1
    return True


def shell_violation(command):
    """Return (guard, offending source span), or None; never run shell text."""
    try:
        return _shell_violation(command)
    except RecursionError:
        return ("shell-complexity", "recursion limit")


def _shell_violation(command):
    # A command holding a backslash and a backquote is also judged in
    # the backquote reading of shell_tokens (row V7).
    # Without a backquote bash removes no backslash level, so that reading
    # could only add false blocks.
    found = _reading_violation(command, list(shell_tokens(command)))
    if found is None and "\\" in command and "`" in command:
        found = _reading_violation(
            command, list(shell_tokens(command, backquoted=True)))
    return found


def _reading_violation(command, tokens):
    for kind, text, start, end, _status in tokens:
        if kind in ("ambiguous-shift", "quoted-arithmetic"):
            line_start = command.rfind("\n", 0, start) + 1
            line_end = command.find("\n", end)
            line_end = len(command) if line_end < 0 else line_end
            guard = "arithmetic-shift" if kind == "ambiguous-shift" else kind
            return (guard, command[line_start:line_end])
        if kind == "heredoc-unterminated":
            return ("heredoc-unterminated", text)
        if kind == "heredoc-divergence":
            return ("heredoc-divergence", text)

    def inspect(items, pipefail=False, pending=None, nesting=0, waits=None):
        if nesting > MAX_SHELL_NESTING:
            return ("shell-complexity", "nesting limit")
        segment, jobs, conditional = [], [], None
        launched = 0

        def finish(separator):
            nonlocal pipefail, pending, segment, conditional, launched
            if not segment:
                return None
            stages = [[]]
            for token in segment:
                if token[0] == "op" and token[1] in ("|", "|&"):
                    stages.append([])
                else:
                    stages[-1].append(token)
            if pending and any(t[4] for t in segment):
                return ("pipeline-status", pending)

            def argv(stage, raw=False):
                words, skip = [], False
                for n, t in enumerate(stage):
                    if skip:
                        skip = False
                        continue
                    if t[0] == "op" and t[1] in (
                            ">", "<", ">>", "<<", "<<-", "<<<", ">&", "<&", "&>", "&>>"):
                        if (n and stage[n - 1][0] == "word"
                                and stage[n - 1][1].isdigit()
                                and stage[n - 1][3] == t[2] and words):
                            words.pop()  # adjacent IO number, not an argument
                        skip = True
                    elif t[0] == "word":
                        words.append(command[t[2]:t[3]] if raw else t[1])
                    else:
                        words.append("<compound>")
                return words

            words = argv(segment)
            span = command[segment[0][2]:segment[-1][3]]
            for stage in stages:
                stage_words = argv(stage)
                if stage_words and stage_words[0] == "coproc":
                    return ("coproc-background", span)

            def emits_data(stage):
                # A plain echo or printf first stage (row V6). "Plain" is an
                # allow-list (emitter_is_plain) judged on the stage text with
                # backslash-newline continuations removed first, so a
                # substitution opener split by a continuation cannot
                # slip through a raw-text search. Leading loop/branch words and
                # assignments sit before the emitter in command position.
                stage_words = argv(stage)
                while stage_words and (
                        stage_words[0] in ("do", "then", "else")
                        or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*",
                                        stage_words[0], re.DOTALL)):
                    stage_words.pop(0)
                if not stage_words or stage_words[0] not in ("echo", "printf"):
                    return False
                if any(t[0] != "word" and t[0] != "op" for t in stage):
                    return False  # a compound group is not a plain emitter
                raw = command[stage[0][2]:stage[-1][3]]
                return emitter_is_plain(raw)
            # Only a standalone builtin in this shell can change its options
            # or collect its children. Conditional waits cannot prove collection.
            standalone = len(stages) == 1 and separator != "&" and not conditional
            if len(stages) == 1 and separator != "&":
                for enabled in pipefail_changes(words):
                    if not enabled or standalone:
                        pipefail = enabled  # even a conditional disable may execute
            if standalone:
                last_pid = (words == ["wait", "$!"]
                            and argv(segment, raw=True)[1] in ("$!", '"$!"'))
                if (words == ["wait"] or (launched == 1 and len(jobs) == 1
                        and (words == ["wait", "-n"] or last_pid))):
                    jobs.clear()
                if words == ["wait"] and waits is not None:
                    waits.append(segment[0][2])  # read by a $[ group
            new_pending = (span if len(stages) > 1 and not pipefail
                           and not (len(stages) == 2 and emits_data(stages[0]))
                           else None)
            if new_pending and any(t[0] == "group" and t[4] for t in segment):
                # A $[ group runs past bash's ], so a status read in
                # it can also follow this very pipeline.
                return ("pipeline-status", new_pending)
            if conditional == "&&" and len(stages) == 1:
                # An executed && continuation replaces the
                # guarded pipeline's status; a skipped one leaves the
                # pipeline's own nonzero status. Either way $? no longer
                # reads the masking filter. A || continuation keeps the
                # warning: a skipped || branch leaves the filter's zero.
                pending = new_pending
            else:
                pending = new_pending or (pending if conditional else None)
            if separator == "&":
                jobs.append(span)
                launched += 1
                pending = None  # an asynchronous list itself returns zero
            conditional = separator if separator in ("&&", "||") else None
            segment = []
            return None

        i = 0
        while i < len(items):
            token = items[i]
            if token[0] == "op" and token[1] in ("(", "{", "$["):
                # A rejected $[ opener has no closing token, so its
                # group runs to the end of these items.
                closing = {"(": ")", "{": "}"}.get(token[1])
                depth, end = 1, i + 1
                while end < len(items):
                    if items[end][:2] == token[:2]:
                        depth += 1
                    elif items[end][:2] == ("op", closing):
                        depth -= 1
                        if depth == 0:
                            break
                    end += 1
                group_waits = []
                found = inspect(items[i + 1:end], pipefail, pending, nesting + 1,
                                group_waits)
                if found:
                    return found
                if token[1] == "$[":
                    # A wait in the group after bash's ] runs in this
                    # scope, so it also drains the jobs launched before the
                    # $[, as a wait after a rejected $(( group does, and this
                    # scope's record passes it on to an enclosing $[ group.
                    close = _bracket_close(command, token[2])
                    if close is not None and any(w >= close for w in group_waits):
                        jobs.clear()
                        if waits is not None:
                            waits.extend(w for w in group_waits if w >= close)
                stop = items[end][3] if end < len(items) else items[-1][3]
                # A status read inside a $[ group is read by the
                # command holding the $[, as a strict word's would be.
                reads = token[1] == "$[" and any(t[4] for t in items[i + 1:end])
                segment.append(("group", command[token[2]:stop], token[2], stop, reads))
                i = end + 1
                continue
            if token[0] == "op" and token[1] in (";", "\n", "&&", "||", "&"):
                # A newline directly after | or |& continues the pipeline, as
                # in bash (the tokenizer already drops the whitespace and any
                # comment between the pipe and the newline).
                if (token[1] == "\n" and segment and segment[-1][0] == "op"
                        and segment[-1][1] in ("|", "|&")):
                    i += 1
                    continue
                found = finish(token[1])
                if found:
                    return found
            else:
                segment.append(token)
            i += 1
        found = finish("")
        return found or (("untracked-background", jobs[0]) if jobs else None)

    return inspect(tokens)


def piped_verifier(command):
    """The legacy named-verifier rule, conservative: a PIPED match on the
    raw text OR on the continuation-joined view (legacy_view) blocks."""
    return PIPED.search(command) or PIPED.search(legacy_view(command))


def command_is_blocked(command: str) -> bool:
    # Keep the legacy command-position matcher and its existing exemptions,
    # judged on the raw text and on the continuation-joined view.
    return bool(shell_violation(command) or piped_verifier(command))


def main() -> int:
    try:
        # A malformed payload raises (json.load or _fc_command): row F5.
        command = _fc_command(json.load(sys.stdin))
        # The recorder loads before the decision; what a missing or broken helper, or one
        # without record_block, then refuses: row V11 of the command-text hooks guide.
        record_block = _load_sibling("_hook_state").record_block
        violation = shell_violation(command)
        if not violation and not piped_verifier(command):
            return 0
    except BaseException as exc:            # rows F3 and F12 of the guide table
        if _fc_isolation_refusal(exc):
            raise
        return internal_error(exc)
    try:
        record_block(command, "verification-pipes")   # row V11
    except Exception:
        pass
    if violation:
        guard, span = violation
        # repr keeps source newlines from impersonating message-contract sections.
        if guard == "pipeline-status":
            sys.stderr.write(
                "BLOCKED (pipeline-status): status read after pipeline " + repr(span) + ".\n"
                "WHY: $? is the last stage's status, so an earlier failure can read as rc=0.\n"
                "CONSIDER INSTEAD: redirect the command to a file, read $? immediately, "
                "then read the file (cmd > log 2>&1; rc=$?; tail log); or use "
                ".claude/skills/corpus-management/tools/tail-safe.sh, ${PIPESTATUS[0]}/${PIPESTATUS[@]}, or set -o pipefail.\n")
        elif guard == "untracked-background":
            sys.stderr.write(
                "BLOCKED (untracked-background): bare & detaches " + repr(span) + ".\n"
                "WHY: the child's completion is untracked.\n"
                "CONSIDER INSTEAD: use run_in_background for harness-tracked completion, "
                "or wait for every launched job in this command (a & b & wait).\n")
        elif guard == "coproc-background":
            sys.stderr.write(
                "BLOCKED (coproc-background): coproc launches a child in " + repr(span) + ".\n"
                "WHY: coprocess completion is not tracked by this guard.\n"
                "CONSIDER INSTEAD: use run_in_background for harness-tracked completion, "
                "or run the command in the foreground.\n")
        elif guard == "arithmetic-shift":
            sys.stderr.write(
                "BLOCKED (arithmetic-shift): << inside complex arithmetic in " + repr(span) + ".\n"
                "WHY: the guard cannot tell this shift from a heredoc, which would hide "
                "the commands after it.\n"
                "CONSIDER INSTEAD: compute the value in simple arithmetic, e.g. "
                "$((1 << n)) with n set first, or split the command.\n")
        elif guard == "quoted-arithmetic":
            sys.stderr.write(
                "BLOCKED (quoted-arithmetic): double-quoted $[ ... ] with a complex "
                "interior in " + repr(span) + ".\n"
                "WHY: the guard does not tokenize double-quoted text, so a command "
                "substitution in that interior could hide a background job or a "
                "masked pipeline status.\n"
                "CONSIDER INSTEAD: run the substitution first and keep the quoted "
                "arithmetic simple (v=$(cmd); echo \"$[v + 1]\"), or split the "
                "command.\n")
        elif guard == "heredoc-unterminated":
            sys.stderr.write(
                "BLOCKED (heredoc-unterminated): heredoc terminator " + repr(span)
                + " is never matched before the end of the command.\n"
                "WHY: the rest of the command would be read as heredoc body, hiding "
                "any commands after a terminator bash would have matched (a CRLF or "
                "backslash-continued delimiter diverges from the registered word).\n"
                "CONSIDER INSTEAD: close the heredoc with its exact terminator alone "
                "on a line with no trailing carriage return or line continuation, or "
                "split the command.\n")
        elif guard == "heredoc-divergence":
            sys.stderr.write(
                "BLOCKED (heredoc-divergence): heredoc delimiter or body line "
                + repr(span) + " diverges from plain line reading.\n"
                "WHY: bash can join, continue or terminate a backslash-continued or "
                "CR-bearing line, or a non-plain delimiter, differently from this "
                "guard, hiding the commands between bash's real terminator and a "
                "later matching line.\n"
                "CONSIDER INSTEAD: use one plain [A-Za-z0-9_-] delimiter word, keep "
                "skipped body lines free of trailing backslashes and carriage "
                "returns, or split the command.\n")
        else:
            sys.stderr.write(
                "BLOCKED (shell-complexity): shell nesting exceeds the inspection limit.\n"
                "WHY: the guard cannot safely inspect this command; refusing it.\n"
                "CONSIDER INSTEAD: run simpler commands with fewer nested groups.\n")
        return 2
    sys.stderr.write(
        "BLOCKED (verification-pipes): (RM-10) this command pipes a "
        "verification command into a truncating filter "
        "(tail/head/grep/sed/awk/tee/wc).\n"
        "WHY: the pipeline reports the filter's exit code, not the gate's, "
        "so a real failure is masked and reads as a pass.\n"
        "CONSIDER INSTEAD: run the verification command standalone, use a file-redirect capture "
        "(cmd > log; CODE=$?), or use the sanctioned wrapper "
        ".claude/skills/corpus-management/tools/tail-safe.sh [-n LINES] -- <command> (prints the last N "
        "lines plus EXIT=<code> and exits with the real code).\n")
    return 2


def self_test() -> int:
    blocked = [
        'cmd | tail | cat; echo $?',
        'cmd | cat; echo $?',
        'set -euo pipefail; set +o pipefail; cmd | cat; echo $?',
        'coproc cmd',
        '(' * 65 + 'true' + ')' * 65,
        'timeout 60 .claude/skills/corpus-management/tools/show-status.sh --sha X 2>&1 | tail -8; echo rc=$?',
        'python3 .claude/skills/corpus-management/tools/lint-version-bump-recency.py ... 2>&1 | tail -3; echo rc=$?',
        '... | cut -c1-160; echo "guard rc=$?"',
        '(long-check ... ) > /dev/null 2>&1 &',
        'git push -u origin br | tail -3',
        'git -C repo -c color.ui=false push origin br | tail -3',
        'git --git-dir=repo/.git push origin br | head -1',
        'git --git-dir repo/.git push origin br | tail -1',
        'git --work-tree "some tree" --git-dir g push origin br | tail -1',
        'git --namespace space -c "color.ui=false" push origin br | tail -1',
        'git -p push origin br | tail -1',
        'git -P push origin br | tail -1',
        'env GIT_DIR=x git push origin br | tail -1',
        './.claude/skills/corpus-management/tools/pre-push-guard.sh | tail -3',
        '.claude/skills/corpus-management/tools/run_all_audits.sh 2>&1 | tail -8',
        './.claude/skills/corpus-management/tools/run-pr-time-checks.sh | head -20',
        'python3 .claude/skills/corpus-management/tools/lint-language.py | grep FAIL',
        'python3 -m unittest | tail -2',
        'python3 .claude/skills/corpus-management/tools/preflight-changelog.py | sed -n 1p',
        'cd /x && ./.claude/skills/corpus-management/tools/run_all_audits.sh | awk "END{print}"',
        'bash .claude/skills/corpus-management/tools/run_all_audits.sh | tail -3',
        'FOO=1 ./.claude/skills/corpus-management/tools/pre-push-guard.sh 2>&1 | tail -1',
        './.claude/skills/corpus-management/tools/run_all_audits.sh |& tail -3',
        # the wider named sets: extra runners and the tee/wc sinks
        'python3 .claude/skills/corpus-management/tools/run-linter-regression.py | tail -5',
        'python3 .claude/skills/corpus-management/tools/build-taxonomy.py --check | head -2',
        './.claude/skills/corpus-management/tools/run_all_audits.sh | wc -l',
        './.claude/skills/corpus-management/tools/pre-push-guard.sh | tee /tmp/guard.log',
        # a pipeline continued after a trailing | or |& is ONE pipeline
        './.claude/skills/corpus-management/tools/run_all_audits.sh 2>&1 |\ncat; echo $?',
        'cmd |\ncat; echo $?',
        'cmd |&\ncat; echo $?',
        'cmd | # filtered below\ncat; echo $?',
        '.claude/skills/corpus-management/tools/run_all_audits.sh 2>&1 |\ntail -8',
        './.claude/skills/corpus-management/tools/run_all_audits.sh | # note\ntail -3',
        # every parameter expansion of ? is a status read
        'cmd | cat; echo ${?:-x}',
        'cmd | cat; rc=${?#0}',
        'cmd | cat; test ${#?} -eq 1',
        # a backslash-newline continuation is the same pipeline
        './.claude/skills/corpus-management/tools/run_all_audits.sh 2>&1 | \\\ntail -8',
        './.claude/skills/corpus-management/tools/run_all_audits.sh 2>&1 |\\\ntail -8',
        './.claude/skills/corpus-management/tools/run_all_audits.sh 2>&1 \\\n| tail -8',
        'git push -u origin br 2>&1 | \\\ntail -3',
        # the raw text is judged too, so a quoted # misread as a
        # comment cannot delete the real pipe
        'echo "$(./.claude/skills/corpus-management/tools/run_all_audits.sh "a # b" | tail -8)"',
        'x="$(git push "a # b" | tail -8)"',
        # accepted residual: a pipe inside a comment on a verifier
        # line may block (accepted false block, safe direction)
        './.claude/skills/corpus-management/tools/run_all_audits.sh # | tail',
        './.claude/skills/corpus-management/tools/run_all_audits.sh # keep |\ntail -f log',
        # blank and comment lines after a continued pipe are still
        # the same pipeline
        'cmd | \\\n\ncat; echo $?',
        'cmd | \\\n\n\ncat; echo $?',
        'cmd | \\\n# note\ncat; echo $?',
        # a real background launch next to arithmetic still blocks
        'echo $((1 & 2)) &',
        '(( flags & 1 )) &',
        'cmd | cat; echo $(( $? + 1 ))',
        # rejected arithmetic spans retain shell syntax
        'echo $(( $(cmd | tail; echo $?) ))',
        'echo $(( $(cmd &) ))',
        '(( $(cmd &) ))',
        '((printf background) & (true))',
        '((false |\ncat; echo $?) | (cat))',
        'declare -A a; a[\'((\']=1; (( a["(("] )); '
        "printf 'launched\\n' & # ))",
        'declare -A a; a[\'((\']=1; (( a["(("] )); '
        'false | cat; echo $? # ))',
        'echo $(( (1 & 2) | 4 ))',
        'echo $(( $((1 & 2)) ))',
        # a divergent heredoc terminator refuses rather than
        # swallowing the commands after it (CRLF and backslash-continued)
        'cat <<EOF\r\nbody\r\nEOF\r\n: &\r\n',
        'cat <<EOF\r\nbody\r\nEOF\r\nfalse | cat; echo $?\r\n',
        'cat <<EOF\nE\\\nOF\n: &',
        # a case pattern arm's ) does not drop arithmetic tracking
        # early, so a later << inside the span still refuses (arithmetic-shift)
        'echo $(( $(case 1 in 1) echo 1;; 2) echo 2;; esac) + (1 << (2)) ))\n: &',
        'echo $(( $(case 1 in 1) echo 1;; 2) echo 2;; esac) + (1 << (2)) ))\n'
        'false | cat; echo $?',
        # later-delimiter case: a later physically matching delimiter
        # does not rescue a divergent heredoc; bash terminates these
        # earlier and runs the hidden launch or status read
        'cat <<EOF\nE\\\nOF\n: &\n: <<EOF\nEOF',
        'cat <<EOF\nE\\\nOF\nfalse |\ncat; echo $?\n: <<EOF\nEOF',
        'cat <<-EOF\n\tE\\\nOF\n: &\n: <<EOF\nEOF',
        "cat <<$'EOF'\nEOF\n: &\n: <<'X'\n$EOF\nX",
        # nested-pair case: a nested adjacent )) ends fallback tracking
        # early; any << in a command entering the fallback refuses
        '(( $(case 1 in 1) echo 0;; 2) echo 0;; esac) + ((1)) + (1 << EOF) ))'
        '\n: &\nEOF',
        '(( 1 + $(case x in x) printf 1;; y) :;; z) :;; esac) + ((2)) << (2) ))'
        '\n: &\n((\n2\n))',
        '(( 1 + $(case x in x) printf 1;; y) :;; z) :;; esac) + ((2)) << (2) ))'
        '\nfalse |\ncat; echo $?\n((\n2\n))',
        # accepted false block (safe direction): completed complex
        # arithmetic does not certify a later heredoc in the same command
        '(( (1) )); cat <<E\nz &\nE',
        # emitter and && boundaries that must keep refusing: a third stage,
        # a substituting emitter, and a || continuation
        "echo '{\"x\":1}' | python3 -I .claude/hooks/block-bulk-git-add.py"
        ' | cut -c1-160; echo "guard rc=$?"',
        'echo "$(cmd)" | python3 .claude/skills/corpus-management/tools/append-row.py; echo rc=$?',
        'git -C w status --short | wc -l || true; echo rc=$?',
    ]
    allowed = [
        # heredocs whose terminator IS matched keep allowing
        'cat <<EOF\nx & y\nEOF',
        'cat <<-EOF\n\tx & y\n\tEOF',
        "cat <<'EOF'\nx & y\nEOF",
        '(( 1 + 2 )); cat <<E\nz &\nE',
        'set -euo pipefail; cmd | cat; echo $?',
        "python3 <<'PY'\nprint(1 & 2)\nPY\n",
        'a & wait $!',
        'a & wait -n',
        'cmd | tail & wait; echo $?',
        'grep -q pat file; echo $?',
        'cmd > f 2>&1; echo rc=$?',
        'set -o pipefail; cmd | tail; echo $?',
        'cmd | tail; echo ${PIPESTATUS[0]}',
        "cmd | tail; echo '$?'",
        'cmd | tail',
        'a & b & wait',
        'a && b',
        'x 2>&1',
        "echo '&'",
        'git push -u origin br',
        './.claude/skills/corpus-management/tools/run_all_audits.sh',
        './.claude/skills/corpus-management/tools/pre-push-guard.sh && git push -u origin br',
        './.claude/skills/corpus-management/tools/run_all_audits.sh > /tmp/a.log; echo $?',
        '.claude/skills/corpus-management/tools/tail-safe.sh -n 8 -- ./.claude/skills/corpus-management/tools/run_all_audits.sh',
        'echo run_all_audits.sh is green',  # no pipe at all
        'git log --oneline | head -5',      # not a verification command
        './.claude/skills/corpus-management/tools/run_all_audits.sh; grep -c OK /tmp/a.log',  # ; ends the segment
        # mention-not-execution: the name is an ARGUMENT, not the command
        "grep -n 'P7' .claude/skills/corpus-management/tools/lint-gate-count-consistency.py | head -5",
        'wc -l .claude/skills/corpus-management/tools/lint-citations.py | tail -1',
        'cat .claude/skills/corpus-management/tools/lint-language.py | head -40',
        'git log --oneline -- .claude/skills/corpus-management/tools/lint-language.py | head -3',
        'grep -rn unittest .claude/skills/corpus-management/tests/ | head -5',
        'echo "run_all_audits.sh | tail is forbidden"',
        'git commit -m "block the run_all_audits.sh | tail shape"',
        # named-set boundaries: a generator WITHOUT --check is not a verification
        'python3 .claude/skills/corpus-management/tools/build-taxonomy.py | head -3',
        # regen-then-pipe of a non-check build is display truncation, allowed
        'python3 .claude/skills/corpus-management/tools/build-portal.py | tail -2',
        # flag boundary: --checkout is not --check (the lookahead requires a
        # non-word, non-hyphen character after the flag)
        'python3 .claude/skills/corpus-management/tools/build-taxonomy.py --checkout main | head -2',
        # a split pipeline with no status read stays allowed
        'a |\nb',
        # heredoc body text ending a line with | is data, not shell
        "cat <<'EOF'\nfoo |\necho $?\nEOF\n",
        # a single-command status read via a modified expansion
        'grep -q pat file; echo ${?:-x}',
        'set -o pipefail; cmd |\ncat; echo $?',
        # a comment line BEFORE an unpiped verifier still allows
        # (the accepted comment-pipe false block needs the verifier's line)
        '# | tail\n./.claude/skills/corpus-management/tools/run_all_audits.sh',
        "echo 'a | \\\ntail'",
        # simple arithmetic AND/OR in either form stays allowed
        'echo $(( 1 & 2 ))',
        '(( flags & 1 ))',
        'echo $(( 1 | 2 ))',
        '(( flags | 1 ))',
        'echo $(( $flags & ${mask} ))',
        '(( $flags | ${mask} ))',
        'x=$((a & b)); echo $x',
        # a plain data emitter feeding one consumer does not
        # mask a status; $? reads the consumer (a writer or a hook under test)
        'echo \'{"tool_name":"Bash"}\' | python3 -I '
        '.claude/hooks/block-bulk-git-add.py; echo rc=$?',
        'printf \'%s\\n\' "$line" | python3 .claude/skills/corpus-management/tools/append-row.py; echo $?',
        'for f in a b; do printf \'%s\\n\' "$f" | python3 -I "$H"; done; rc=$?',
        # an executed && continuation replaces the pipeline's
        # status, so the later read is the continuation's, not the filter's
        'git -C w status --short | wc -l && python3 '
        '.claude/skills/corpus-management/tools/lint-version-bump-recency.py >/dev/null 2>&1; echo recency=$?',
    ]
    ok = True
    for c in blocked:
        if not command_is_blocked(c):
            print(f"self-test FAIL: should block: {c}")
            ok = False
    for c in allowed:
        if command_is_blocked(c):
            print(f"self-test FAIL: should allow: {c}")
            ok = False
    print("hook self-test OK (%d blocked, %d allowed)"
          % (len(blocked), len(allowed)) if ok else "hook self-test FAILED")
    return 0 if ok else 1


if __name__ == '__main__':
    _fc_run(self_test if len(sys.argv) > 1 and sys.argv[1] == '--self-test' else main)
