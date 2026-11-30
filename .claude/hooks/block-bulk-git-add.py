#!/usr/bin/env python3
"""PreToolUse Bash hook: refuse a stage-the-tree git command; require enumerated paths.

Why: a tree-sweep stage can put a finished, unrelated change into a commit whose message
describes only a corpus-document edit, so the commit says one thing and ships another.
The sweep forms stage the TREE rather than the CHANGE, so the author's scope lives only
in the commit message while the artefact inherits whatever the tree happened to hold.

What this hook refuses, under what condition, and what it does not cover (commands
inside a script file, a heredoc fed to a shell or a subprocess among them) is stated
in one place: rows B1 to B11 and the hook-wide rows F1 to F15 of the table in
.claude/skills/corpus-management/docs/guide-command-text-hooks.md.
Each row cites the line of code it rests on.

Self-test: `python3 -I .claude/hooks/block-bulk-git-add.py --self-test`.
"""

from __future__ import annotations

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

_FC_HOOK, _FC_FILE = 'bulk-git-add', 'block-bulk-git-add.py'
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


# A missing or broken helper, or one without a name bound here, raises at load time:
# row F3 of the table in the command-text hooks guide; a containment violation in
# _load_sibling: row F4.
_hookutil = _load_sibling("_hookutil")
strip_heredocs = _hookutil.strip_heredocs
UnreadableCommand = _hookutil.UnreadableCommand

TREE_ROOTS = {".", "./", ":/", ":", "*", ":/.", "..", "../"}
ESCAPE = "GRC_ALLOW_BULK_ADD"


# The text test (owner ruling). _PIECE_BREAK cuts the raw text as written, once every backslash
# is dropped; _BARE_PIECE_BREAK cuts it once every backslash and every quote is dropped
# (_bare), and also cuts at the brace-expansion characters { } and , so that
# ``{git,add}`` shows its words. Each cuts at every occurrence of its characters, inside
# words as well as between them.
_PIECE_BREAK = re.compile(r"[\s;&|()<>`$'\"]+")
_BARE_PIECE_BREAK = re.compile(r"[\s;&|()<>`${},]+")
# The words that name a staging git command: stage is git's own name for add.
_VERBS = ("add", "stage", "commit")
# The long sweep options; a piece of three characters or more that begins one of them is
# read as it, as git reads an abbreviation.
_LONG_SWEEPS = ("--all", "--update", "--pathspec-from-file", "--no-ignore-removal")
_ROOTS = frozenset(root.rstrip("/") for root in TREE_ROOTS)
# The character rule (character_rule): the expansion, quoting and pattern characters, and
# the verbs that bring it into play. A word that holds one of _FILLS can become any word
# as the command runs; a word is a run of _bare's text between _WORD_BREAK characters.
_SHELL_CHARS = re.compile(r"[$`{}\\'\"*?\[\]]")
_FILLS = re.compile(r"[$`{}*?\[\]]")
_WORD_BREAK = re.compile(r"[\s;&|()<>]+")
_STAGE_VERBS = ("add", "stage")
# The interactive tokens (interactive_token), read beside add or stage only: a long option
# of three characters or more that begins one of these is read as it, and a short-flag
# bundle of letters only that holds p or i (git add's short options take no value).
_INTERACTIVE_LONGS = ("--patch", "--interactive")
_INTERACTIVE_BUNDLE = re.compile(r"-[A-Za-z]*[pi][A-Za-z]*")


def _bare(command: str) -> str:
    """The text the second cut reads: every backslash dropped (a backslash-newline
    joined) and every quote dropped."""
    bare = command.replace("\\\n", "").replace("\\", "")
    for ch in "'\"":
        bare = bare.replace(ch, "")
    return bare


def text_pieces(command: str) -> list[str]:
    """The pieces of the raw command text, cut at every occurrence of a split character,
    inside words as well as between them: first as written with every backslash dropped,
    then with every backslash dropped (a backslash-newline joined) and every quote
    dropped, so a quote or a backslash inside a word (``g'i't``, ``\\git``) hides neither
    a sweep token nor the git word. Nothing about the command's structure is read: not
    quotes, substitutions, subshells, heredocs or word positions."""
    plain = command.replace("\\", "")
    return ([piece for piece in _PIECE_BREAK.split(plain) if piece]
            + [piece for piece in _BARE_PIECE_BREAK.split(_bare(command)) if piece])


def _is_git(piece: str) -> bool:
    """True for a piece that is git in any case, or a path ending in /git."""
    piece = piece.lower()
    return piece == "git" or piece.endswith("/git")


def filled_words(command: str) -> list[str]:
    """The words of the text (_bare's text cut at whitespace and ; & | ( ) < >) that hold
    an expansion or pattern character ($ ` { } * ? [ ]): the shell can turn each into
    any word as the command runs, git, add and stage included."""
    return [word for word in _WORD_BREAK.split(_bare(command)) if _FILLS.search(word)]


def shell_char(command: str) -> str | None:
    """The first expansion, quoting or pattern character ($ ` { } \\ ' " * ? [ ]) in the
    raw text outside the leading opt-out assignment (the escape, guide row B8); else None."""
    lead = ESCAPE + "=1"
    found = _SHELL_CHARS.search(command[len(lead):] if command.startswith(lead) else command)
    return found.group() if found else None


def character_rule(command: str) -> str | None:
    """The WHY text of the character rule when its trigger holds (shell_char, text_pieces,
    filled_words), else None. The trigger, exactly as implemented, and what the rule
    refuses: row B4 of the table in the command-text hooks guide."""
    char = shell_char(command)
    if char is None:
        return None
    pieces = text_pieces(command)
    git = any(_is_git(piece) for piece in pieces)
    verb = any(piece in _STAGE_VERBS for piece in pieces)
    filled = bool(filled_words(command))
    if not ((git or verb) and (git or filled) and (verb or filled)):
        return None
    return ("The text holds git, add or stage and `" + char + "`, an expansion, quoting "
            "or pattern character. The shell can build a sweep flag, a pathspec, the git "
            "word or the verb from such a character as the command runs, which a text "
            "test cannot read, so any of $ ` { } \\ ' \" * ? [ ] refuses here. Name each "
            "path as plain text.")


def sweep_token(piece: str) -> bool:
    """True for a piece that is a sweep token (row B2 of the command-text hooks guide)."""
    if piece.startswith("--"):
        name = piece.split("=", 1)[0]
        return len(name) > 2 and any(long.startswith(name) for long in _LONG_SWEEPS)
    if piece.startswith("-"):
        return any(ch in "aAu" for ch in piece[1:])
    return (piece.startswith(":") or piece.endswith("/") or piece in _ROOTS
            or piece == "xargs")


def interactive_token(piece: str) -> bool:
    """True for a piece that asks git add or stage to stage interactively (the interactive
    tokens, guide row B3): -p, --patch, -i or --interactive, a long option of
    three characters or more that begins --patch or --interactive, or a short-flag bundle
    of letters only that starts with one - and holds p or i. sweep_text reads it only
    when the pieces include add or stage."""
    if piece.startswith("--"):
        name = piece.split("=", 1)[0]
        return len(name) > 2 and any(long.startswith(name) for long in _INTERACTIVE_LONGS)
    return _INTERACTIVE_BUNDLE.fullmatch(piece) is not None


def interactive_reason(piece: str) -> str:
    """The WHY text for an interactive token."""
    return ("`" + piece + "` stages interactively: git asks which changes to stage and "
            "reads the answers from standard input, which a pipe, a heredoc or a "
            "redirect can fill, and the answers can stage every change, so the command "
            "text does not state which files are staged.")


def sweep_reason(piece: str) -> str:
    """The WHY text for a sweep token; each kind has its own sentence."""
    if piece == "xargs" or piece.startswith("--pathspec-f"):
        return ("`" + piece + "` reads the pathspecs from a file or from standard input, "
                "so the command text does not state which files are staged.")
    if piece.startswith("-"):
        return ("`" + piece + "` is a sweep flag: git add -A, --all, -u or --update stages "
                "the tree, and git commit -a or --all commits every tracked modification, "
                "bypassing staging and its explicit file selection.")
    if piece.startswith(":"):
        return ("`" + piece + "` is pathspec magic: :/ names the repository root, and an "
                "exclusion (:! or :^) stages everything it does not exclude.")
    return ("`" + piece + "` names the tree, its parent or a directory, so every file "
            "under it is staged. The pathspec does not enumerate the intended files.")


def sweep_text(command: str) -> str | None:
    """The text test (owner ruling): the WHY text for the first sweep token (sweep_token), else
    for the first interactive token (interactive_token), else the WHY text of the
    character rule (character_rule), or None. When each applies, and what the test refuses
    and misses: rows B1 to B6 of the table in the command-text hooks guide."""
    pieces = text_pieces(command)
    if ((any(_is_git(piece) for piece in pieces) or filled_words(command))
            and any(piece in _VERBS for piece in pieces)):
        for piece in pieces:
            if sweep_token(piece):
                return sweep_reason(piece)
        if any(piece in _STAGE_VERBS for piece in pieces):
            for piece in pieces:
                if interactive_token(piece):
                    return interactive_reason(piece)
    return character_rule(command)


# The escape (row B8 of the command-text hooks guide). The raw text must begin with exactly
# _ESCAPE_LEAD, and the rest may hold no split character (_ESCAPE_SPLIT): no whitespace
# other than a single space (a tab, a newline or two spaces in a row), and none of
# ; & | ( ) < > ` $ ' " and backslash.
_ESCAPE_LEAD = ESCAPE + "=1 git"
_ESCAPE_SPLIT = re.compile(r"[;&|()<>`$'\"\\]|[^\S ]|  ")


def escaped(command: str) -> bool:
    """True only when the raw command text begins with exactly ``GRC_ALLOW_BULK_ADD=1 git``,
    then a space or the end of the text, and the rest of the text holds no split character
    (_ESCAPE_SPLIT); else False. Nothing but the raw text is read. What the escape then
    allows, and what it never covers: row B8 of the table in the command-text hooks guide."""
    if not command.startswith(_ESCAPE_LEAD):
        return False
    rest = command[len(_ESCAPE_LEAD):]
    return (not rest or rest[0] == " ") and _ESCAPE_SPLIT.search(rest) is None


_GIT_WORD_BREAKS = re.compile(r"[\s;&|()<>`$={},!#*?\[\]]+")


def could_reach_git(command: str) -> bool:
    """True when any word of the RAW command could be git; never reads heredocs.

    Used only for a command strip_heredocs cannot read, so it decides nothing from
    quoting or heredoc structure. A backslash-newline is joined, every quote and
    backslash is dropped (so g'i't, "git" and an ``sh -c`` body all show their words),
    and the text is cut at whitespace and at each character _GIT_WORD_BREAKS splits on,
    which are exactly these: ; & | ( ) < > ` $ = { } , ! # * ? [ ]
    No other character cuts a word (: - % and / do not). A word that is git in any case
    or ends in /git could be the tool. A piece the text test (text_pieces) takes as git
    counts as well, and so does a word that holds an expansion or pattern character
    (filled_words), which the shell could turn into git. What an unreadable command is
    then refused or allowed for, and the names this misses (an alias, a shell function):
    rows B6 and B7 of the table in the command-text hooks guide.
    """
    text = command.replace("\\\n", "")
    for ch in "'\"\\":
        text = text.replace(ch, "")
    return (any(_is_git(word) for word in _GIT_WORD_BREAKS.split(text))
            or any(_is_git(piece) for piece in text_pieces(command))
            or bool(filled_words(command)))


def refusal(command: str) -> str | None:
    """The block message for a command, or None when it may run.

    The checks, in order: a command strip_heredocs cannot read with certainty, when
    could_reach_git finds a word that could be git; then the escape (escaped), for which
    it returns None; then the text test (sweep_text). The heredocs are read for the first
    check only. What each check refuses or allows: rows B7, B8 and B1 to B6 of the table
    in the command-text hooks guide.
    """
    try:
        strip_heredocs(command)                     # raises for an unreadable command
    except UnreadableCommand as exc:
        if not could_reach_git(command):
            return None
        return ("BLOCKED (bulk-git-add): a command this hook cannot read with certainty.\nWHY: "
                + str(exc) + ". A heredoc introducer with no terminator may be real or may "
                "sit in quotes or a comment, and the two readings stage different things.\n"
                "CONSIDER INSTEAD: close every here-document with its terminator line, or "
                "run the parts as separate commands. The introducer is matched as text, even "
                "inside quotes or a comment, so quoting the text that holds it does not help: "
                "write that text to a file and pass the file instead (for a commit message, "
                "git commit -F <file>).")
    if escaped(command):
        return None
    problem = sweep_text(command)
    if not problem:
        return None
    return ("BLOCKED (bulk-git-add): a git stage/commit with tree-wide or unspecified scope.\nWHY: " + problem + "\n"
            "A tree-sweep stage makes the commit message the only record of\n"
            "scope, and that message is the half that is never verified.\n"
            "CONSIDER INSTEAD: stage the files you mean by naming each path, then commit. "
            "This hook is a text test: it refuses a command whose text holds git, "
            "add, stage or commit, and such a token anywhere, inside quotes, a commit message, "
            "a heredoc or another command too. Put a commit message that holds one in a "
            "file, written by a command of its own, and pass it with git commit -F <file>; "
            "run an unrelated command that holds one on its own. "
            "For a genuinely intended tree sweep, begin the command with " + ESCAPE + "=1 git "
            "and make it that one git command, with no quote, $, backquote, backslash, ;, &, "
            "|, parenthesis, <, >, tab, newline or two spaces in a row in it.")


def payload_command(stream) -> str | None:
    """The Bash command of a PreToolUse payload, or None for another tool. A malformed
    payload raises (json.load or _fc_command). What main() does with each: rows F5 and F14
    of the table in the command-text hooks guide.
    """
    payload = json.load(stream)
    if _fc_other_tool(payload):                 # a missing tool_name is read as Bash
        return None
    return _fc_command(payload)


def main() -> int:
    try:
        command = payload_command(sys.stdin)
        if command is None:
            return 0
        problem = refusal(command)
        if problem:
            print(problem, file=sys.stderr)
            return 2
    except BaseException as exc:            # rows F3 and F12 of the guide table
        if _fc_isolation_refusal(exc):
            raise
        return internal_error(exc)
    return 0


_G = "git"
_AND = "&& "
# The reviewed quoted-introducer escape, before its git word.
_QUOTED_ESCAPE = "echo \"<<NOEND\"\ncat > f <<'EOF'\n" + ESCAPE + "=1\nEOF\n"
SELF_TEST = [
    (_G + " add -A", True), (_G + " add --all", True), (_G + " add .", True),
    (_G + " add -u", True),
    (_G + " add", False),                # no sweep token; git stages nothing
    (_G + " add -- .", True),            # H1: tree root after the boundary
    (_G + " add -A -- .", True),         # H1
    (_G + " add :/", True),              # H3: repo-root magic pathspec
    (_G + " add ./", True),              # H3
    (_G + " add -Av", True),             # H4: bundled short flags
    (_G + " add -uf", True),             # H4
    (_G + " add -A a.md", True),         # a sweep flag beside a named path
    ("sudo " + _G + " add -A", True),    # H5: wrapper prefix
    ("env " + _G + " add -A", True),     # H5
    ("timeout 5 " + _G + " add -A", True),  # H5
    ("sh -c '" + _G + " add -A'", True),    # H6: inner program
    (_G + " add -A &", True),               # H6: backgrounded sweep
    ("echo hi " + _AND + _G + " add -A", True),
    (_G + " commit -am 'x'", True), (_G + " commit -a", True), (_G + " commit --all", True),
    (_G + " add a.md b.md", False),
    (_G + " -C /r add .claude/skills/corpus-management/tools/x.py", False),
    (_G + " add -A -- executive/", True),   # -A and a directory are sweep tokens
    (_G + " add -p", True),              # interactive staging is a sweep
    (_G + " commit -m 'a message that mentions " + ESCAPE + "=1 in passing'", False),
    (_G + " commit --amend --no-edit", False),
    (_G + " status --short", False),
    (ESCAPE + "=1 " + _G + " add -A", False),     # M2: a real leading assignment escapes
    ("echo '" + ESCAPE + "=1' " + _AND + _G + " add -A", True),   # M2: a mention does NOT
    ("cat > f <<'EOF'\n" + _G + " add -A\nEOF", True),           # a body is text
    ("bash <<'EOF'\n" + _G + " add -A\nEOF", True),               # an interpreter's heredoc body
    ("cat > f <<NOEND <<'EOF'\n$(" + _G + " add -A)\nEOF", True),  # unterminated tag
    # An introducer with no terminator (row B7).
    ("cat > f <<'NOEND' <<'EOF'\n" + _G + " add -A\nEOF", True),     # two tags, first unterminated
    ("echo \"<<NOEND\"\ncat > f <<'EOF'\n" + ESCAPE + "=1\nEOF\n" + _G + " add -A", True),   # in quotes
    ("# <<NOEND\ncat > f <<'EOF'\n" + ESCAPE + "=1\nEOF\n" + _G + " add -A", True),          # in a comment
    ("echo \"<<NOEND\"; cat > f <<'EOF'\n" + ESCAPE + "=1\nEOF\n" + _G + " add -A", True),  # joined by ;
    (ESCAPE + "=1 " + _G + " add -A <<NOEND", True),          # the escape itself is not read
    ("cat > f <<'EOF'\n" + ESCAPE + "=1\nEOF\n" + _G + " add -A", True),   # closed body is data
    ("cat > f <<EOF\nx\nEOF\n" + _G + " add a.md", False),             # closed heredoc still read
    ("cat > f <<'EOF'\nx\nEOF\n" + _G + " add a.md", True),            # a quote, git add
    # An unreadable command with and without a word that could be git (row B7).
    ("cat <<< x", False),                                       # herestring, not an introducer
    ("echo \"<<NOEND\"; ls", False),                             # unpaired, no git word
    ("printf %s x | wc -c", False),
    ("echo \"<<NOEND\"\n" + _G + " status", True),                # unpaired, a git word
    (_QUOTED_ESCAPE + "/usr/bin/" + _G + " add -A", True),           # a path to git
    (_QUOTED_ESCAPE + "g'i't add -A", True),                        # quotes split the word
    (_QUOTED_ESCAPE + "sh -c 'g\"i\"t add -A'", True),                # inside sh -c
    (_QUOTED_ESCAPE + "gi\\\nt add -A", True),                      # backslash-newline
    (_QUOTED_ESCAPE + "{" + _G + ",add} -A", True),                  # brace expansion
    ("cat <<< x\ncat > f <<'EOF'\n" + ESCAPE + "=1\nEOF\n" + _G + " add -A", True),
    ("cat <<< x\n" + _G + " add a.md", False),                     # herestring: still read
    # Wrapper forms reach git (the text test reads git anywhere).
    ("timeout -s KILL 5 " + _G + " add -A", True),
    ("sudo -u root " + _G + " add -A", True),
    ("sudo -Eu root " + _G + " commit -a", True),
    ("env -C /r " + _G + " add .", True),
    ("stdbuf -o L " + _G + " add -u", True),
    ("xargs -I {} " + _G + " add -A", True),
    ("timeout -s KILL 5 sh -c '" + _G + " add -A'", True),
    ("sudo -u " + _G + " add -A", True),
    ("timeout -s KILL 5 " + _G + " add a.md", False),  # named paths are still staged
    ("sudo " + _G + " add -- a.md b.md", False),
    ("sudo -u root " + _G + " add -- a.md b.md", True),  # sudo's -u is a token
    ("env -C /r " + _G + " status", False),
    ("env -- -x/" + _G + " add -A", True),
    (_G + " add -A  # stage it all, it's fine", True),
    ("sudo -u root " + _G + " add -A # don't", True),
    (_G + " add a.md # it's fine", True),             # a quote beside git add
    (_G + " commit -m \"fix (scope)\"", False),
    # A quoted commit message with and without a sweep token (rows B1 and B5).
    (_G + " commit -m \"stop using commit -a (it sweeps)\"", True),
    (_G + " commit -m \"docs: drop the -am shortcut; stage named paths\"", True),
    (_G + " add a.md && " + _G + " commit -m \"note: avoid -a | use paths\"", True),
    (_G + " commit -m \"mention --all; nothing else\"", True),
    (_G + " commit -F msg.txt", False),
    # A mention of the escape in quoted text (row B8).
    ("echo \"x; " + ESCAPE + "=1 y\"; " + _G + " add -A", True),
    ("echo \"x; " + ESCAPE + "=1 # y\"; " + _G + " add -A", True),
    # An escape after a separator, in a heredoc body or before a program other than git
    # covers nothing (guide row B8).
    ("echo \"x\"; " + ESCAPE + "=1 " + _G + " add -A", True),
    ("sudo -u root bash <<'EOF'\n" + ESCAPE + "=1 true\nEOF\n" + _G + " add -A", True),
    ("sudo -u root bash <<'EOF'\n" + ESCAPE + "=1 " + _G + " add -A\nEOF", True),
    ("sudo -u root bash <<'EOF'\n" + _G + " add -A\nEOF", True),
    (ESCAPE + "=1 sudo -u root bash <<'EOF'\n" + _G + " add -A\nEOF", True),
    ("bash <<'EOF'\n" + ESCAPE + "=1 true\nEOF\n" + _G + " add -A", True),
    # bash's time keyword runs a dash-led word as the program.
    ("time -x/" + _G + " add -A", True),
    ("time -p -- -x/" + _G + " add -A", True),
    ("time -x/bash <<'EOF'\n" + _G + " add -A\nEOF", True),
    ("time -p " + _G + " add -A", True),
    ("time -f %e " + _G + " add -A", True),
    ("time " + _G + " add a.md", False),
    # A sweep flag before or after quoted text that holds a separator (an earlier review
    # finding).
    (_G + " commit -a -m \"fix (scope)\"", True),
    (_G + " commit -m \"fix (scope)\" -a", True),
    (_G + " commit -am \"x; y\"", True),
    (_G + " commit -m \"x; y\" -a", True),
    (_G + " commit -a -m \"fix $(date) (scope)\"", True),
    ("echo \"$(" + _G + " add -A)\"", True),
    (_G + " commit -m \"use -a; not that\"", True),
    ("echo 'x; " + _G + " add -A'", True),
    ("echo '" + _G + " add .'", True),
    ("echo $(" + _G + " commit --all)", True),
    ("echo \"$( (:) ; " + _G + " add -u )\"", True),
    (_G + " commit -m \"fix $( (:) ; " + _G + " commit -a -m ' ; echo ' )\"", True),
    (_G + " add a.md .", True),
    (_G + " add -A -- . docs/", True),
    # Token-rule reviews: each finding's example, named in its comment.
    (_G + " commit -m \"x; " + _G + " log\" -a", True),          # a git word and a separator in quotes
    (_G + " -c core.editor=\"x; y\" add -A", True),             # a quoted config value
    (_G + " add -A >\"x;y\"; printf -- docs/", True),           # a quoted redirect target
    (_G + " commit -am1", True),                                 # a bundle that holds a
    (_G + " commit -am\"fix: typo\"", True),
    (_G + " commit -aF/tmp/msg", True),
    (_G + " commit >&" + _G + " -a", True),                      # a redirect onto a git word
    (_G + " add >|" + _G + " -A", True),
    (_G + " add -A -- ':!nothing'", True),                       # an exclude pathspec
    (_G + " add ':^nothing'", True),
    ("echo . | " + _G + " add --pathspec-from-file /dev/stdin", True),   # a pathspec from a file
    (_G + " add --pathspec-from-file list.txt", True),
    (_G + " --config-env x=HOME commit -a", True),               # a global option value
    (_G + " --attr-source HEAD add .", True),
    # More forms the text holds, and named-path staging.
    (_G + " add --al", True), (_G + " commit -va", True), ("ls | xargs " + _G + " add", True),
    ("\\" + _G + " add -A", True), (_G + " add ':(exclude)x'", True), (_G + " add *", True),
    (_G + " add a.md", False),
    (_G + " add docs/a.md b.md", False),
    (_G + " commit -m msg a.md", False),
    (_G + " add -- a.md b.md && " + _G + " commit -m \"fix (scope)\"", True),  # quoted
    (_G + " add -- a.md b.md && " + _G + " commit -m fix", False),
    (_G + " add a.md && " + _G + " commit -m x && " + _G + " push -u origin topic", True),
    # The escape is honoured only as the text's one leading form; a
    # $'...' or $"..." quote stuck in a word hides nothing; git stage is git
    # add.
    ("echo \"x; " + ESCAPE + "=1; y\"; " + _G + " add -A", True),            # between separators
    ("echo 'a; " + ESCAPE + "=1 'b'; c'; " + _G + " add -A", True),           # in quotes
    ("echo \"a; " + ESCAPE + "=1 \"b\"; c\"; " + _G + " commit -a -m x", True),
    ("true # ; " + ESCAPE + "=1\n" + _G + " add -A", True),
    (ESCAPE + "=1 " + _G + " commit -am \"x\"", True),
    (" " + ESCAPE + "=1 " + _G + " add -A", True),
    (ESCAPE + "=1 " + _G + " add -A", False),
    (ESCAPE + "=1 " + _G + " commit -a -F msg.txt", False),
    (_G + " add -$'A'", True), (_G + " add -$\"A\"", True),                  # a dollar quote in a word
    (_G + " add -$''A", True), (_G + " add -$'u'", True),
    (_G + " commit -$'a' -m x", True), ("g$'i't add -A", True),
    (_G + " stage -A", True), (_G + " stage :/", True),                       # git stage
    ("cd sub && " + _G + " stage .", True), (_G + " stage a.md", False),
    # An empty substitution or a parameter expansion inside a word.
    (_G + " add -``A", True), (_G + " add -$()A", True), (_G + " add -${x:-A}", True),
    (_G + " add -${x-A}", True), (_G + " add -${x}A", True), (_G + " add -$@A", True),
    ("gi``t add -A", True), (_G + " commit -``a -m x", True), (_G + " st``age -A", True),
    (_G + " add -$x", True), (_G + " add --${x}", True), ("g$x add -A", True),
    ("gi${x}t add -A", True),
    # The character rule (rows B4 and B5): a parameter expansion, a single-item brace
    # sequence and an empty substitution that hide a word, and named paths that are quoted
    # or built at run time.
    ("gi${x:+z}t add -A", True), ("g${x:-no}t add -A", True), ("g{i..i}t add -A", True),
    (_G + " {a..a}dd -A", True), (_G + " st{a..a}ge -A", True),
    (_G + " add -$(true)A", True), ("gi$(:)t add -A", True), ("GIT add -A", True),
    (_G + " add -v$x", True), ("$GIT add -A", True), (_G + " a$x -A", True),
    (_G + " add -$(printf A)", True), (_G + " commit -v``a -m x", True),
    (_G + " add \"$f\"", True), (_G + " add -- \"$f\"", True), (_G + " add $dir/a.md", True),
    (_G + " add 'my notes.md'", True), (_G + " add '*.md'", True),
    (_G + " commit -m \"$msg\" a.md", True), (_G + " commit -m \"costs $5 (a lot)\" a.md", True),
    (_G + " commit -m \"fix (scope)\" a.md", False), (_G + " stage docs/a.md b.md", False),
    (_G + " log --format='%h %s' -n 3", False), ("echo \"$HOME\" && ls", False),
    # Interactive staging, fed or not; the interactive tokens are read beside add or stage.
    ("yes | " + _G + " add -p", True), (_G + " add -i <<EOF\nu\n1-9\n\nq\nEOF", True),
    (_G + " add --patch < answers", True), (_G + " stage --interactive", True),
    (_G + " add -vp a.md", True), (_G + " stage -i", True), (_G + " add --inter", True),
    (_G + " add -- -pv", True), (_G + " add xargs", True), (_G + " add -- -a.md", True),
    ("time -p " + _G + " add a.md", True), (_G + " add -- -p.md", False),
    ("env -- -x/" + _G + " add a.md", False),
    (_G + " add -N a.md", False), (_G + " add --intent-to-add a.md", False),
    (_G + " commit -i -m x a.md", False), (_G + " commit -p -m x", False),
    # Branch (2) of the character rule: one literal word and a filled word anywhere.
    (_G + " status && echo $HOME", True), ("echo add *.md", True),
    ("grep -n stage src/*.py", True), ("ls -la *.md && echo commit", True),
    ("echo 'add'", False), ("ls *.md", False),
]


def self_test() -> int:
    bad = 0
    for command, should_block in SELF_TEST:
        got = refusal(command) is not None
        if got != should_block:
            bad += 1
            print("FAIL want=" + ("BLOCK" if should_block else "allow") + " got="
                  + ("BLOCK" if got else "allow") + ": " + repr(command))
    print(str(len(SELF_TEST) - bad) + "/" + str(len(SELF_TEST)) + " self-test cases pass")
    return 1 if bad else 0


if __name__ == "__main__":
    _fc_run(self_test if "--self-test" in sys.argv else main)
